"""Check the discrete volume partition and end states; not a physical casting test."""
from pathlib import Path
import sys,json
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
import render as r
r.set_num_threads(8);f=r.makefield();solid=f[:,:,:,0]<0;void=f[:,:,:,1]<0;assert not np.any(solid&void)
z=(r.LO+np.arange(r.N)*r.STEP)[None,None,:];a=int(solid.sum());b=int(void.sum());assert a>100000 and b>30000
records=[];prev=a;prevcast=0
for cut in np.linspace(1.24,-1.24,81):
 s=int((solid&(z<cut)).sum());v=int((void&(z>cut)).sum());assert s<=prev and v>=prevcast;prev=s;prevcast=v;records.append([s,v])
assert records[0]==[a,0] and records[-1]==[0,b]
assert records[40][0]>0 and records[40][1]>0
print(json.dumps({'grid':r.N,'clay_voxels':a,'void_voxels':b,'monotonic_sections':len(records),'start':records[0],'middle':records[40],'end':records[-1]}))
