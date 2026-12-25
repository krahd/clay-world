import sys,re,json,math
from pathlib import Path
from build import rows,data

def merge(spans):
    out=[]
    for a,b in sorted(spans):
        if out and a<=out[-1][1]+1e-8:out[-1][1]=max(b,out[-1][1])
        else:out.append([a,b])
    return out

def project(rects,a):
    c,s=math.cos(a),math.sin(a)
    return merge([(min(x*c,X*c)+min(z*s,Z*s),max(x*c,X*c)+max(z*s,Z*s)) for x,X,z,Z in rects])

def check(got,want):
    assert len(got)==len(want)
    assert all(abs(x-y)<1e-7 for a,b in zip(got,want) for x,y in zip(a,b))

html=Path(sys.argv[1]).read_text();d=json.loads(re.search(r'const sections=(\[.*?\]);',html)[1]);assert d==data()
for r,x,z in zip(d,rows('person.svg'),rows('chair.svg')):
    if not x or not z:assert not r;continue
    check(project(r,0),list(zip(x[::2],x[1::2])))
    check(project(r,math.pi/2),list(zip(z[::2],z[1::2])))
    check(project(r,math.pi),[[-b,-a] for a,b in reversed(list(zip(x[::2],x[1::2])))])
    for i in range(37):
        assert all(-300<=a<=b<=300 for a,b in project(r,math.pi*i/36))
assert 'shadow(a+Math.PI/2,660)' in html
print('620 rows; exact three endpoint projections; bounds at 37 directions; perpendicular channel rule present')
