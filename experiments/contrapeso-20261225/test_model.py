import base64, hashlib, pathlib, re, subprocess, sys
import numpy as np
from score import DURATION, EVENTS, RESONANCES
from build import render, SR
html,mp3=map(pathlib.Path,sys.argv[1:]); raw=mp3.read_bytes()
assert base64.b64decode(re.search(r'data:audio/mpeg;base64,([A-Za-z0-9+/=]+)',html.read_text()).group(1))==raw
assert len(EVENTS)==66 and len(RESONANCES)==6
assert all(0<=t<DURATION and 0<a<=1 and b in (0,1) for t,p,a,b in EVENTS)
a=render(); assert a.shape==(int(SR*DURATION),2) and a.dtype==np.int16
assert 25550 <= int(np.max(np.abs(a))) <= 25565
assert np.max(np.abs(a[:int(SR*2)]))==0
assert np.max(np.abs(a[-int(SR*.3):]))<70
assert not np.array_equal(a[:,0],a[:,1])
# Measure actual rendered PCM (not a claim about perceptual quality).
for lo,hi in [(0,43),(43,81),(81,108),(108,156)]:
    z=a[int(lo*SR):int(hi*SR)].astype(float)/32768
    rms=np.sqrt(np.mean(z*z,axis=0))
    print(f'{lo:3}-{hi:3}s RMS L/R: {20*np.log10(rms)} dBFS')
print('PCM SHA256',hashlib.sha256(a.tobytes()).hexdigest())
print('MP3 SHA256',hashlib.sha256(raw).hexdigest())
# Validate that the encoded rendition decodes, including the end of the piece.
subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(mp3),'-f','null','-'],check=True)
print('Exact embedded audio, score bounds, PCM shape/headroom/silence, stereo difference and full MP3 decode passed.')
