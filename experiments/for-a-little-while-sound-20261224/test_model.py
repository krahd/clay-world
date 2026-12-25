from sound import sound,SR,D,offset
import numpy as np
import hashlib
x=sound();y=sound()
assert x.shape==(SR*D,2) and x.dtype.str=='<i2'
assert np.array_equal(x,y) and np.max(np.abs(x.astype('int32')))<32767
assert np.all(x[0]==0) and np.max(np.abs(x[-1].astype('int32')))<=1
rms=lambda x: float(np.sqrt(np.mean((x.astype(float)/32768)**2)))
assert .025<rms(x)<.25
assert np.any(x[:,0]!=x[:,1])
assert abs(float(offset(np.array([18]))[0])+12)<1e-6
assert abs(float(offset(np.array([32]))[0])-12)<1e-6
print('PCM SHA256',hashlib.sha256(x.tobytes()).hexdigest(),'peak',np.max(np.abs(x.astype('int32')))/32768,'RMS',rms(x))
for start,end in [(0,8),(18,32),(40,49)]:
    print(start,end,'RMS',rms(x[start*SR:end*SR]),'stereo correlation',np.corrcoef(x[start*SR:end*SR].T)[0,1])
