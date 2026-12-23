from pathlib import Path
from PIL import Image
import numpy as np,json
root=Path(__file__).resolve().parents[1]; masks=[]
for axis in (0,1):
 a=np.asarray(Image.open(root/'assets'/f'axis{axis}.png'))[:,:,3]>127
 assert a.shape==(2169,2250)
 masks.append(np.stack([a[(i//10)*241:(i//10+1)*241,(i%10)*225:(i%10+1)*225] for i in range(90)]))
l,r=masks;l=l[:,:,::-1];q=[]
for i in range(90):
 for j in range(90):
  union=np.count_nonzero(l[i]|r[j]); assert union>0
  q.append((float(np.count_nonzero(l[i]&r[j])/union),i,j))
locked=[x for x in q if x[1]==x[2]];lookup={(i,j):v for v,i,j in q}
result={'pairs':len(q),'synchronised_max':max(locked),'synchronised_min':min(locked),'independent_max':max(q),'quarter_turn_delayed':lookup[23,0],'quarter_turn_caught_up':lookup[23,23]}
assert result['independent_max'][0]>.99 and result['quarter_turn_delayed']>.97 and result['quarter_turn_caught_up']<.81
print(json.dumps(result,indent=2))
