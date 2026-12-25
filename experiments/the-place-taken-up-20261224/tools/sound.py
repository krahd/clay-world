"""The place taken up. Deterministic imaginary reflection field, not measured acoustics."""
from pathlib import Path
import io, wave
import numpy as np

SR=32000
DURATION=48
PERIOD=12
# start, fundamental, amplitude, decay, brightness; a single performed phrase
SCORE=[(.48,146.83,.72,1.15,.65), (1.36,220.25,.41,.75,.8),
       (2.12,294.12,.32,.95,.55), (3.75,311.13,.46,1.2,.48),
       (4.11,293.66,.33,1.4,.62), (5.56,146.83,.58,.8,.35),
       (7.43,220.25,.40,1.4,.42), (7.78,220.0,.35,1.55,.38),
       (9.55,146.83,.48,1.0,.52)]
# delay seconds, arrival pan, interception coordinate, gain
PATHS=[(.022,-.76,-.90,.38),(.041,.52,-.66,-.30),(.063,-.21,-.44,.26),
       (.087,.83,-.19,.29),(.118,-.92,.02,-.21),(.154,.30,.23,.24),
       (.205,-.43,.47,.21),(.277,.74,.69,-.19),(.342,.08,.91,.17)]

def phrase():
    a=np.zeros(PERIOD*SR); rng=np.random.default_rng(241205)
    for start,f,amp,decay,bright in SCORE:
        n=min(round(3.1*SR),len(a)-round(start*SR)); t=np.arange(n)/SR
        y=np.zeros(n)
        # Modal string: slightly stretched upper partials, nonuniform decay.
        for k in range(1,10):
            freq=f*k*np.sqrt(1+.00055*k*k)
            y += (bright**(k-1)/k**.78)*np.sin(2*np.pi*freq*t+rng.uniform(-np.pi,np.pi))*np.exp(-t/(decay/(1+.16*k)))
        y += .12*(rng.standard_normal(n))*np.exp(-t/.016)
        y *= np.minimum(t/.009,1)*np.minimum((n/SR-t)/.07,1)*amp
        i=round(start*SR);a[i:i+n]+=y
    return a

def field(t):
    # Three different paths through a room, followed by an identical but inaudible phrase.
    # Piecewise-linear trajectory with continuous transitions. No tracking or microphone.
    x=np.interp(t,[0,10,12,23,24,30,33,48],[-.68,-.68,-.68,.73,.73,.16,.92,.92])
    occupancy=np.interp(t,[0, .25, 29,32,33.4,48],[0,1,1,.65,0,0])
    return x,occupancy

def delayed_add(out, signal, lag, gain, pan):
    i=round(lag*SR); gains=np.sqrt(np.array([1-pan,1+pan])*.5)*gain
    if i<len(signal): out[i:]+=signal[:len(signal)-i,None]*gains

def renders():
    dry=np.tile(phrase(),DURATION//PERIOD)
    t=np.arange(len(dry))/SR; pos,present=field(t)
    base=np.column_stack([dry,dry])*.65
    removed=np.zeros_like(base)
    rng=np.random.default_rng(9421)
    for delay,pan,coord,gain in PATHS:
        # Fraction of each virtual reflection removed by occupancy. All paths share the same source.
        w=.88*present*np.exp(-.5*((coord-pos)/.30)**2)
        affected=dry*w
        delayed_add(base,dry,delay,gain,pan)
        delayed_add(removed,affected,delay,gain,pan)
        # Each early reflection carries a small unique cluster of late, attenuated arrivals.
        for k in range(8):
            dt=delay+.045+(k+1)*.043+rng.uniform(0,.030)
            gp=gain*.30*np.exp(-k*.24)*rng.choice([-1,1]); pp=np.clip(pan+rng.uniform(-.65,.65),-.98,.98)
            delayed_add(base,dry,dt,gp,pp)
            delayed_add(removed,affected,dt,gp,pp)
    occupied=base-removed
    # A single master scale; only the difference is the artwork. No compression or independent section gain.
    scale=.68/max(np.max(np.abs(removed)),1e-12)
    return dry,base,occupied,removed,scale

def wav_bytes(a):
    assert np.max(np.abs(a))<=1
    pcm=np.rint(a*32767).astype('<i2')
    out=io.BytesIO()
    with wave.open(out,'wb') as f:
        f.setnchannels(2);f.setsampwidth(2);f.setframerate(SR);f.writeframes(pcm.tobytes())
    return out.getvalue()

def render():
    _,_,_,removed,scale=renders();return wav_bytes(removed*scale)

if __name__=='__main__':
    import sys
    Path(sys.argv[1]).write_bytes(render())
