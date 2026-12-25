from pathlib import Path
import sys,hashlib
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from render import wave_table,sample_time,render
s,r,t=wave_table()
assert s.shape==(1250,1400) and np.isfinite(s).all()
assert np.max(np.abs(s[:,0]))==0 and np.max(np.abs(s[0,:]))==0
x=np.linspace(-.75,.75,1800);tt=sample_time(x,'slit')
assert np.all(np.diff(tt)>0) and np.allclose([tt[0],tt[-1]],[-.2,2.6])
assert np.all(np.diff(sample_time(x,'reverse'))<0)
# Significant radial slope arrives later at greater radial separation.
peak=lambda radius:t[np.argmax(np.abs(s[np.argmin(abs(r-radius))]))]
arrivals=[peak(a) for a in [.12,.24,.40,.55]]
assert all(b>a for a,b in zip(arrivals,arrivals[1:])),arrivals
im=np.asarray(render(240));repeat=np.asarray(render(240))
assert np.array_equal(im,repeat)
assert not np.array_equal(im,np.asarray(render(240,'frozen')))
root=Path(__file__).resolve().parents[1];p=root/'plates/slit.png'
assert Image.open(p).size==(1800,1278)
assert hashlib.sha256(p.read_bytes()).hexdigest()==(root/'plate.sha256').read_text().strip()
print('finite radial model, initial and centre conditions, time map, radial peak progression, deterministic render and plate hash passed:',arrivals)
