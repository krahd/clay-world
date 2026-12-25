from pathlib import Path
import sys
import numpy as np
from build import OPS, ORDERS, trace, twist, N, W, H
from xml.etree import ElementTree as ET
import re

p=np.linspace(18,W-18,81); q=np.linspace(18,H-18,91)
x,y=np.meshgrid(p,q)
for order in ORDERS:
    a,b=x.copy(),y.copy()
    for i in order: a,b=twist(a,b,OPS[i])
    for i in reversed(order):
        cx,cy,r,t=OPS[i];a,b=twist(a,b,(cx,cy,r,-t))
    assert np.max(np.hypot(a-x,b-y))<1e-9
    # Numerical local area conservation: central finite difference determinant.
    def f(a,b):
        for i in order:a,b=twist(a,b,OPS[i])
        return a,b
    e=1e-4
    ax,bx=f(x+e,y);cx,dx=f(x-e,y);ay,by=f(x,y+e);cy,dy=f(x,y-e)
    det=((ax-cx)*(by-dy)-(ay-cy)*(bx-dx))/(4*e*e)
    assert np.max(np.abs(det-1))<1e-4
    print('order',order,'max inverse error',np.max(np.hypot(a-x,b-y)),'max sampled determinant error',np.max(np.abs(det-1)))
a,b=trace(ORDERS[0]);c,d=trace(ORDERS[1]);assert a.shape==c.shape==(N,2401)
assert np.max(np.hypot(a-c,b-d))>100
assert np.allclose(a[:,[0,-1]],c[:,[0,-1]]) and np.allclose(b[:,[0,-1]],d[:,[0,-1]])
# endpoints agree across editions but need not be untransformed where a support meets the margin.
html=Path(sys.argv[1]).read_text(); svgs=re.findall(r'<svg.*?</svg>',html,re.S)
assert len(svgs)==2 and svgs[0]!=svgs[1]
for svg in svgs:
    root=ET.fromstring(svg);paths=root.findall('.//{http://www.w3.org/2000/svg}path')
    assert len(paths)==N and sum(p.attrib['stroke']=='#a33f2b' for p in paths)==1
    assert all(p.attrib['d'].count('L')==2400 for p in paths)
assert '@@' not in html
print('Two distinct plates; 96 continuous sampled paths each; inverse and sampled area tests passed.')
