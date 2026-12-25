from render import W,H,S,PAD,row,render
from hashlib import sha256
from io import BytesIO
shared=0; max_front=0; max_back=0
for y in range(H):
    marks,active=row(y)
    if not active: continue
    f=set(active); r=set(range(active[0],active[-1]+1))-f
    assert f.isdisjoint(r) and f|r==set(range(active[0],active[-1]+1))
    assert all(marks[x] for x in f)
    if any(x<80 for x in f) and any(x>85 for x in f):
        assert any(80<=x<=85 for x in r);shared+=1
    for indices,face in ((f,True),(r,False)):
        run=0
        for x in range(W):
            run=run+1 if x in indices else 0
            if face:max_front=max(max_front,run)
            else:max_back=max(max_back,run)
assert shared>20 and max_front<=8 and max_back>20
for back in (False,True):
    a=render(back); b=render(back)
    assert a.size==(W*S+2*PAD,H*S+2*PAD) and a.tobytes()==b.tobytes()
    print('reverse' if back else 'face',sha256(a.tobytes()).hexdigest())
assert render().tobytes()!=render(True).tobytes()
print('Shared rows:',shared,'Max face float (crossings):',max_front,'Max reverse float:',max_back)
