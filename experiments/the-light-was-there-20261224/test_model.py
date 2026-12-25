import numpy as np
from render import times,scene,image
w,h=240,300
a,b=times('with',w),times('against',w)
assert np.all(np.diff(a)>0) and np.all(np.diff(b)<0)
assert np.allclose(a,b[::-1]) and np.allclose(a+b,1)
f=scene(a,w,h); r=scene(b,w,h)
assert f.shape==r.shape==(h,w,3)
assert np.array_equal(f,scene(a,w,h))
# Each scan column really is the corresponding column of the same instantaneous model.
for mode,t,scan in [('with',a,f),('against',b,r)]:
    for c in (0,17,60,119,180,239):
        frame=scene(float(t[c]),w,h)
        assert np.array_equal(frame[:,c],scan[:,c]),(mode,c)
assert f[60:220,55:185].mean()>r[60:220,55:185].mean()+30
assert np.mean(abs(f.astype(float)-r))>15
assert not np.array_equal(f,scene(.5,w,h))
assert not np.array_equal(r,scene(.5,w,h))
print('PASS: matched temporal support, 12 independent instantaneous-column checks, distinct exposures, deterministic pixels')
