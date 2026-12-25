from pathlib import Path
import sys,json,re,math
from build import data,rows,W,H
p=Path(sys.argv[1]); text=p.read_text(); raw=re.search(r'const sections=(\[.*?\]);',text).group(1); sec=json.loads(raw)
assert sec==data() and len(sec)==H
originals=[rows('person.svg'),rows('chair.svg')]
for k in range(2):
    area=lambda a: sum(sum(row[j+1]-row[j] for j in range(0,len(row),2)) for row in a)
    kept=area([r[k] for r in sec]); old=area(originals[k]);print(f'Profile {k}: {kept}/{old} pixels retained ({kept/old:.4%})');assert kept/old>.99

def project(row,t):
    xs,zs=row;c=math.cos(t);s=math.sin(t);out=[]
    for x0,x1 in zip(xs[::2],xs[1::2]):
        for z0,z1 in zip(zs[::2],zs[1::2]):
            out.append((min(x0*c,x1*c)+min(z0*s,z1*s),max(x0*c,x1*c)+max(z0*s,z1*s)))
    # union intervals (integer endpoints for orthogonal views)
    union=[]
    for a,b in sorted(out):
        if union and a<=union[-1][1]+1e-8:union[-1][1]=max(union[-1][1],b)
        else:union.append([a,b])
    return union
for row in sec:
    for theta,k,flip in [(0,0,False),(math.pi/2,1,False),(math.pi,0,True)]:
        expected=[[-b,-a] if flip else [a,b] for a,b in zip(row[k][::2],row[k][1::2])]
        actual=project(row,theta)
        assert [[round(x) for x in pair] for pair in actual]==sorted(expected)
    for t in [i*math.pi/24 for i in range(25)]:
        for a,b in project(row,t):assert -409<a<b<409
assert '__SECTIONS__' not in text
assert not re.search(r'<(?:script|img|link)[^>]+(?:src|href)=',text)
print('Exact sections, three endpoint projections, 25 angle bounds and embedded-only resources verified.')
