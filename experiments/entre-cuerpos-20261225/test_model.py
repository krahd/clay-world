from pathlib import Path
import sys,re,json,math
from profiles import data
from geometry import labels,union,connect,positive,overlap

def volume(rows):
    total=0.
    for row in rows:
        cuts=sorted({x for r in row for x in r[:2]})
        for a,b in zip(cuts,cuts[1:]):
            z=union([r[2:] for r in row if r[0]<(a+b)/2<r[1]])
            total+=(b-a)*sum(d-c for c,d in z)
    return total

a=data();b=json.loads(re.search(r'const sections=(\[.*?\]);',Path(sys.argv[1]).read_text())[1]);assert len(a)==len(b)==620
assert len(set(labels(a).values()))==356 and len(set(labels(b).values()))==1
for old,new in zip(a,b):
    assert new[:len(old)]==old
    for axis in (0,2):
        u=union([r[axis:axis+2] for r in old]);v=union([r[axis:axis+2] for r in new]);assert len(u)==len(v) and all(abs(x-y)<1e-8 for p,q in zip(u,v) for x,y in zip(p,q))
    for r in new:assert positive(r)
va,vb=volume(a),volume(b);assert va<=vb<va*1.02
print(f'620 rows; all original prisms retained; exact endpoint interval unions within 1e-8; 356 -> 1 positive-face-connected component; union volume {va:.3f} -> {vb:.3f} ({100*(vb/va-1):.4f}% added).')
