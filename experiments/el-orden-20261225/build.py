from pathlib import Path
import sys
import numpy as np

W,H=440,600
OPS=((171.,231.,150.,5.0),(264.,353.,154.,-4.8),(241.,177.,112.,2.4))
ORDERS=((0,1,2),(2,1,0))
N=96

def twist(x,y,op):
    cx,cy,r,a=op
    dx,dy=x-cx,y-cy
    q=np.maximum(0,1-(dx*dx+dy*dy)/(r*r))
    t=a*q*q
    return cx+dx*np.cos(t)-dy*np.sin(t),cy+dx*np.sin(t)+dy*np.cos(t)

def trace(order):
    x,y=np.meshgrid(np.linspace(18,W-18,2401),np.linspace(18,H-18,N))
    for i in order: x,y=twist(x,y,OPS[i])
    return x,y

def plate(order):
    x,y=trace(order)
    paths=[]
    for k,(xx,yy) in enumerate(zip(x,y)):
        s='M'+'L'.join(f'{a:.3f},{b:.3f}' for a,b in zip(xx,yy))
        color='#a33f2b' if k==35 else '#263c37'
        paths.append(f'<path d="{s}" stroke="{color}" stroke-width="{0.68 if k==35 else 0.34}"/>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Folded parallel lines, one red line passes through the field."><rect width="{W}" height="{H}" fill="#f2eee4"/><g fill="none" stroke-linecap="round" stroke-linejoin="round">'+''.join(paths)+'</g></svg>'

def main(out):
    p=[plate(order) for order in ORDERS]
    html=Path(__file__).with_name('template.html').read_text().replace('@@LEFT@@',p[0]).replace('@@RIGHT@@',p[1])
    Path(out).write_text(html,encoding='utf-8')

if __name__=='__main__': main(sys.argv[1])
