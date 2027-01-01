"""Una orilla: deterministic original vector drawing. Python 3, NumPy, contourpy."""
from pathlib import Path
import numpy as np
import contourpy
P=Path(__file__).resolve().parent
W,H=760,1000
x=np.linspace(0,1,801); y=np.linspace(0,1,1051)
X,Y=np.meshgrid(x,y)
# A moving shoreline, rather than a symmetrical island.
shore=.49+.13*np.sin(2*np.pi*(Y-.05))-.10*np.exp(-((Y-.67)/.15)**2)+.055*np.sin(5*np.pi*(Y+.07))
d=X-shore
# Two different line families meet without ever occupying the same territory.
# Their spacing varies with the local derivative of the scalar field.
a=Y+.23*X+.13*np.exp(-((X-.28)/.31)**2)*np.sin(2*np.pi*(Y+.14))+.15*np.exp(d/.10)*np.sin(4.0*np.pi*(Y-.11))
b=.77*Y-.46*X+.105*np.sin(2*np.pi*(Y+.27*X))-.16*np.exp(-d/.11)*np.sin(3.8*np.pi*(Y+.05))
# A tapered open margin follows the shoreline, widening at two points.
margin=.008+.036*np.exp(-((Y-.30)/.12)**2)+.020*np.exp(-((Y-.82)/.09)**2)
# The outer rectangle is not outlined. Both materials end at the same cut.
fields=[(a,d> -margin, np.arange(-.22,1.37,.0121),'#26393b',1.75), (b,d<margin,np.arange(-.56,.74,.0150),'#9a5034',1.55)]
parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 1160" role="img" aria-labelledby="title"><title id="title">Una orilla</title><rect width="900" height="1160" fill="#f4efe4"/><g transform="translate(70 80)" fill="none" stroke-linecap="round" stroke-linejoin="round">']
counts=[]
for field,mask,levels,ink,width in fields:
    gen=contourpy.contour_generator(x=x,y=y,z=np.ma.array(field,mask=mask),corner_mask=True)
    n=0
    for i,v in enumerate(levels):
        for line in gen.lines(float(v)):
            if len(line)<5:continue
            if len(line)>30:
                line=line[np.r_[np.arange(0,len(line)-1,2),len(line)-1]]
            # A continuous, tapered outline gives each line a changing weight.
            p=line*np.array([W,H]); diff=np.gradient(p,axis=0)
            norm=np.maximum(np.linalg.norm(diff,axis=1),1e-9)
            normal=np.stack([-diff[:,1]/norm,diff[:,0]/norm],axis=1)
            distance=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
            if distance[-1]<2:continue
            outer=lambda q: min(q[0],q[1],1-q[0],1-q[1])<.00001
            start_taper=np.ones_like(distance) if outer(line[0]) else np.minimum(1,distance/9)
            end_taper=np.ones_like(distance) if outer(line[-1]) else np.minimum(1,(distance[-1]-distance)/9)
            taper=np.minimum(start_taper,end_taper)
            t=distance/distance[-1]
            weight=width*(.64+.36*(.5+.5*np.sin(i*2.39)))*(.46+.72*np.sin(np.pi*t)**.7)
            weight*=.91+.13*np.sin(2*np.pi*t+i*.54)+.07*np.sin(8*np.pi*t+i*1.1)
            r=(weight*(.13+.87*taper)/2)[:,None]
            outline=np.concatenate([p+normal*r,(p-normal*r)[::-1]])
            path='M'+' L'.join(f'{px:.2f},{py:.2f}' for px,py in outline)+' Z'
            parts.append(f'<path d="{path}" fill="{ink}" opacity="{.88+.11*(.5+.5*np.sin(i*1.41)):.3f}"/>');n+=1
    counts.append(n)
parts.append('</g></svg>')
svg='\n'.join(parts)+'\n'
(P/'drawing.svg').write_text(svg,encoding='utf-8')
html='''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Una orilla</title><style>html{background:#dad7d0;color:#302e2a}body{margin:0;min-height:100svh;display:grid;place-items:center}main{box-sizing:border-box;width:min(100%,calc(95svh * 900 / 1160));padding:12px}svg{display:block;width:100%;height:auto;box-shadow:0 2px 18px #201b171a}@media(max-width:600px){main{width:100%;padding:8px}}</style><main>'''+svg+'''</main></html>'''
(P/'preview.html').write_text(html,encoding='utf-8')
print('Paths:',counts)
