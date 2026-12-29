from pathlib import Path
import base64,re,subprocess,sys,json
import numpy as np
from build import SCORE,SR,render
html,mp3=map(Path,sys.argv[1:3])
assert base64.b64decode(re.search(r'data:audio/mpeg;base64,([^\"]+)',html.read_text())[1])==mp3.read_bytes()
meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(mp3)]))['streams'][0]
assert meta['codec_name']=='mp3' and meta['channels']==2 and int(meta['sample_rate'])==SR
pcm=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(mp3),'-f','s16le','-acodec','pcm_s16le','-']),dtype='<i2').reshape(-1,2)
assert len(pcm)==SCORE['duration']*SR
assert np.max(np.abs(pcm.astype('int32')))<32767
assert np.max(np.abs(pcm[:SR]))==0 and np.max(np.abs(pcm[-SR:]))==0
for voice in SCORE['voices']:
    assert all(a[0]+a[1]<=b[0]+1e-8 for a,b in zip(voice['notes'],voice['notes'][1:]))
    assert all(0<=n[0]<n[0]+n[1]<=SCORE['duration'] for n in voice['notes'])
print(f'{len(pcm)/SR:.3f} s; peak {np.max(np.abs(pcm.astype("int32")))/32768:.4f}; RMS {np.sqrt(np.mean((pcm.astype(float)/32768)**2)):.4f}; exact embedded audio, stereo decode, silent margins, non-overlapping parts verified')
