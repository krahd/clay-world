from pathlib import Path
from scipy.io.wavfile import read
from score import EVENTS,DURATION
import numpy as np, subprocess, json, base64, re, sys
p=Path(sys.argv[1]); s,x=read(p/'after-the-bell.wav'); assert s==44100 and x.shape==(DURATION*s,2) and x.dtype==np.int16
assert np.max(np.abs(x.astype(float)))<=.83*32767
assert np.all(x[:3*s]==0) and np.all(x[-1]==0)
assert len(EVENTS)==len(set(EVENTS)); assert all(0<=e[0]<DURATION for e in EVENTS)
assert np.sqrt(np.mean(x[3*s:4*s,0].astype(float)**2))>1.5*np.sqrt(np.mean(x[3*s:4*s,1].astype(float)**2))
assert np.sqrt(np.mean(x[22*s:23*s,1].astype(float)**2))>np.sqrt(np.mean(x[22*s:23*s,0].astype(float)**2))
a=(p/'after-the-bell.html').read_text(); b=re.search(r'data:audio/mpeg;base64,([^\"]+)',a).group(1); assert base64.b64decode(b)==(p/'after-the-bell.mp3').read_bytes()
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_name,sample_rate,channels','-of','json',str(p/'after-the-bell.mp3')]))
assert info['streams'][0]['channels']==2 and abs(float(info['format']['duration'])-DURATION)<.1
print('PASS',len(EVENTS),'contacts, PCM length, stereo placement, peak, ending, embedded MP3, encoded duration')
