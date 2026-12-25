"""Original rail sound, procedural; no recordings or external assets.
An imagined interior, not an acoustic measurement. Two rolling sources share
approximately the same joint cadence during the visually stationary interval.
"""
import numpy as np
from scipy.signal import butter, sosfilt
from pathlib import Path
import wave, sys
SR=24000
D=52

def smooth(x):
    x=np.clip(x,0,1); return x*x*(3-2*x)

def offset(t):
    return np.where(t<18,-1000+988*smooth(t/18),np.where(t<32,-12+24*smooth((t-18)/14),12+1348*smooth((t-32)/20)))

def sound():
    t=np.arange(SR*D,dtype=np.float64)/SR
    rng=np.random.default_rng(142913)
    def band(lo,hi):
        x=sosfilt(butter(2,[lo,hi],btype='bandpass',fs=SR,output='sos'),rng.standard_normal(len(t)))
        return x/(np.std(x)+1e-12)
    def joints(phase):
        frac=np.mod(phase,1)
        # bogie pairs, with shorter separation than the main cadence
        return np.exp(-frac*42)+.62*np.exp(-np.mod(frac-.16,1)*55)
    pos=offset(t)
    # A consistent own-train rhythm, subject to very small speed fluctuations.
    own_phase=1.16*t+.018*np.sin(t*.46)
    other_phase=own_phase+pos/260+.37
    # Audible presence is wider than the window, and its centroid slides sideways.
    near=np.exp(-.5*(pos/740)**2)
    pan=np.tanh(pos/500)*.67
    j1,j2=joints(own_phase),joints(other_phase)
    motor=.026*np.sin(2*np.pi*(44*t+.10*np.sin(t*.37)))+.011*np.sin(2*np.pi*(91*t+.19*np.sin(t*.19)))
    floor=(.040*band(25,145)+.012*band(130,570))*(.85+.15*np.sin(2*np.pi*.23*t)**2)
    own=floor+motor+j1*(.072*band(40,285)+.021*band(500,2900))
    far=near*(.028*band(32,180)+.009*band(220,820)+j2*(.058*band(48,420)+.017*band(850,3700)))
    # A persistent faint interior rattle: not tied to the newspaper gesture.
    rattle=.005*band(1000,4300)*(.2+.8*smooth(np.sin(t*1.31)*.8))
    left=own+.7*rattle+far*np.sqrt((1-pan)/2)
    right=.95*own+1.1*rattle+far*np.sqrt((1+pan)/2)
    # Sound starts before the picture appears and remains as it goes black.
    fade=smooth(t/.30)*smooth((D-t)/.45)
    stereo=np.stack([left*fade,right*fade],axis=1)
    # Smooth peak control; maintain dynamic contrast without sharp clipping.
    return np.rint(np.tanh(stereo*1.75)*.76*32767).astype('<i2')

def write(path):
    pcm=sound()
    with wave.open(str(path),'wb') as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes(pcm.tobytes())
if __name__=='__main__':write(Path(sys.argv[1]))
