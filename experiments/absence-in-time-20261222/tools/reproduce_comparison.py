from pathlib import Path
import sys,json,base64
import numpy as np
from PIL import Image
root=Path(__file__).resolve().parents[1]
parent=root/'src'/'frames'
frames=sorted(parent.glob('*.jpg'))
assert [p.name for p in frames]==[f'{i:03d}.jpg' for i in range(81)]
# Adjacent full-frame mean absolute RGB difference. No claim of perceptual equivalence.
arr=[np.asarray(Image.open(p).convert('RGB').resize((176,176),Image.Resampling.BOX),dtype=np.float64) for p in frames]
diff=np.array([np.abs(a-b).mean() for a,b in zip(arr,arr[1:])])
# Allocate at least 60ms per transition, the rest in proportion to image change.
uniform=np.linspace(3,15,81)
weighted=np.r_[3,3+np.cumsum(.06+(12-80*.06)*diff/diff.sum())]
assert abs(weighted[-1]-15)<1e-9
weighted[-1]=15
out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
(out/'timing.json').write_text(json.dumps({'adjacent_mean_abs_rgb':diff.tolist(),'uniform':uniform.tolist(),'weighted':weighted.tolist(),'duration':18},indent=2)+'\n')
urls=['data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode() for p in frames]
for mode,times in [('uniform',uniform),('weighted',weighted)]:
 text=(root/'src/index.html').read_text().replace('/*FRAMES*/[]',json.dumps(urls,separators=(',',':'))).replace('/*TIMES*/[]',json.dumps(times.tolist(),separators=(',',':'))).replace('/*APP*/',(root/'src/app.js').read_text())
 (out/f'absence-{mode}.html').write_text(text)
