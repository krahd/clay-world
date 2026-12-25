import base64, hashlib, json, pathlib, re, subprocess, sys
import numpy as np
import cv2
from build import W,H,S,FPS,SECONDS,RELEASE,DISK,Flow
html=pathlib.Path(sys.argv[1]).read_text(); mp4=pathlib.Path(sys.argv[2])
embedded=re.search(r'src="data:video/mp4;base64,([A-Za-z0-9+/=]+)"',html)
assert embedded and base64.b64decode(embedded.group(1),validate=True)==mp4.read_bytes()
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-show_format','-of','json',str(mp4)]))
assert len(info['streams'])==1
v=info['streams'][0];assert v['codec_name']=='h264' and v['codec_type']=='video'
assert (v['width'],v['height'])==(W*S,H*S) and int(v['nb_read_frames'])==FPS*SECONDS
assert abs(float(info['format']['duration'])-SECONDS)<.1
cap=cv2.VideoCapture(str(mp4));frames=[]
for t in (0,18,RELEASE-1,RELEASE+5,SECONDS-1):
    cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,frame=cap.read();assert ok
    grey=cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY)
    assert grey.std()>10
    frames.append(grey)
    print('sample',t,'mean',round(float(grey.mean()),2),'std',round(float(grey.std()),2),'disk mean',round(float(grey[cv2.resize(DISK.astype(np.uint8),(W*S,H*S),interpolation=cv2.INTER_NEAREST)>0].mean()),2))
cap.release()
assert all(float(np.mean(np.abs(a.astype(float)-b)))>2 for a,b in zip(frames,frames[1:]))
print('exact embedded media, silent H264 stream, frame count, duration and five distinct decoded samples passed')
print('MP4 SHA256',hashlib.sha256(mp4.read_bytes()).hexdigest())
