import sys, pathlib, wave, io
import numpy as np
from scipy.signal import sosfilt,butter,lfilter
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from score import SR,DURATION,CONTACTS,MODES

def render():
    n=SR*DURATION
    rng=np.random.default_rng(8216301)
    near=np.zeros((n,2)); force=np.zeros(n)
    def pan(p):return np.array([np.sqrt((1-p)/2),np.sqrt((1+p)/2)])
    # A single source: frictional contact and occasional stick-slip impulses.
    for start,dur,amp,p,grain in CONTACTS:
        N=int(dur*SR); t=np.arange(N)/SR; u=t/dur
        noise=rng.normal(0,1,N)
        low=sosfilt(butter(2,[95,1150+2100*grain],btype='bandpass',fs=SR,output='sos'),noise)
        high=sosfilt(butter(2,[1900,6500],btype='bandpass',fs=SR,output='sos'),noise)
        # Slow pressure changes, uneven, aperiodic microcontacts.
        pulse=np.zeros(N); j=0
        while j<N:
            length=min(N-j,int(SR*rng.uniform(.0015,.008)))
            z=np.arange(length)/SR
            pulse[j:j+length]+=rng.uniform(.2,1)*np.exp(-z/.0013)*np.sin(2*np.pi*rng.uniform(650,2100)*z)
            j+=max(1,int(SR*rng.uniform(.008,.065)/(0.6+grain)))
        env=np.minimum(1,u/(.09+.07*(1-grain)))*np.minimum(1,(1-u)/.20)
        env*=.65+.35*np.sin(np.pi*u)**2
        dry=amp*env*(.55*low+.13*grain*high+.36*pulse)
        # Broad-band excitation as well as slowly changing pressure, projected into the same body.
        excitation=amp*env*(.46*low+.56*pulse)
        i=int(start*SR);near[i:i+N]+=dry[:,None]*pan(p);force[i:i+N]+=excitation
    # Far body: two slightly mismatched banks of resonators, never separately triggered.
    body=np.zeros_like(near)
    for k,(ratio,gain,tau,pos) in enumerate(MODES):
        f=55*ratio
        for pair in (0,1):
            freq=f*(1+(pair*2-1)*(0.0007+0.00011*k))
            r=np.exp(-1/(SR*tau*(1-.08*pair)))
            theta=2*np.pi*freq/SR
            # Pole pair for a damped sinusoidal impulse response. Normalise excitation gain by band.
            signal=lfilter([gain*np.sin(theta)*.034],[1,-2*r*np.cos(theta),r*r],force)
            delay=int(SR*(.019+.008*pair+.003*(k%4)))
            body[delay:]+=signal[:-delay,None]*pan(pos*(1 if pair==0 else -.72))
    # Gentle low-frequency cleanup; retain two contrasting acoustic perspectives.
    near=sosfilt(butter(2,65,'highpass',fs=SR,output='sos'),near,axis=0)
    body=sosfilt(butter(2,35,'highpass',fs=SR,output='sos'),body,axis=0)
    # Set relative levels using the realised signal, not by normalising individual gestures.
    near*=.40/max(np.max(np.abs(near)),1e-12)
    body*=.60/max(np.max(np.abs(body)),1e-12)
    # Listening perspective opens gradually: near contacts first, the room later.
    u=np.clip((np.arange(n)/SR-8)/27,0,1); u=u*u*(3-2*u)
    near*=(1.80-.80*u)[:,None]
    body*=(.48+.52*u)[:,None]
    mix=near+body
    # A short closing fade at the end of the recorded listening interval, not a hard gate.
    tail=int(SR*3); mix[-tail:]*=(.5+.5*np.cos(np.linspace(0,np.pi,tail)))[:,None]
    mix*=.87/max(np.max(np.abs(mix)),1e-12)
    pcm=np.rint(np.clip(mix,-1,1)*32767).astype('<i2')
    buf=io.BytesIO()
    with wave.open(buf,'wb') as w:w.setparams((2,2,SR,n,'NONE','not compressed'));w.writeframes(pcm.tobytes())
    return buf.getvalue(), mix, near, body
if __name__=='__main__':
    out=pathlib.Path(sys.argv[1]);out.write_bytes(render()[0])
