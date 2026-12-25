"""Medianera: deterministic vector drawing. Python 3 standard library."""
import random, sys
from pathlib import Path
r=random.Random(622184)
parts=[]
def add(s): parts.append(s)
def rect(x,y,w,h,c,op=1,extra=''):
    add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}" opacity="{op:.3f}" {extra}/>')
def path(d,c,op=1,stroke='none',sw=1):
    add(f'<path d="{d}" fill="{c}" opacity="{op:.3f}" stroke="{stroke}" stroke-width="{sw}"/>')
def line(x,y,X,Y,c,sw=1,op=1):
    add(f'<path d="M{x:.2f} {y:.2f}L{X:.2f} {Y:.2f}" stroke="{c}" stroke-width="{sw:.2f}" opacity="{op:.3f}" fill="none"/>')
def dot(x,y,rad,c,op):
    add(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{rad:.2f}" fill="{c}" opacity="{op:.3f}"/>')
wall='M138 779 L138 304 L252 304 L252 141 L425 141 L425 108 L832 108 L832 163 L1009 163 L1009 779 Z'
rooms=[('bed','M268 173 L421 173 L421 148 L631 148 L631 337 L609 340 L593 333 L568 341 L526 336 L484 342 L448 333 L400 341 L358 337 L320 342 L268 339 Z','#d3c5a7'),('upper','M654 149 L820 149 L820 182 L974 182 L974 339 L943 342 L903 333 L874 338 L836 334 L798 342 L756 336 L700 343 L654 336 Z','#c0b9a8'),('middle','M157 361 L448 360 L448 553 L402 551 L370 556 L328 551 L287 559 L242 552 L203 556 L157 551 Z','#b5bdb1'),('kitchen','M470 360 L973 361 L973 552 L932 556 L895 550 L854 554 L801 551 L754 559 L701 552 L661 555 L607 550 L559 555 L511 551 L470 555 Z','#d6cdb4'),('lower','M158 578 L974 576 L974 752 L933 756 L867 750 L809 755 L759 749 L687 756 L613 753 L550 756 L487 750 L411 758 L352 749 L296 755 L231 750 L158 756 Z','#c4ae95')]
add('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 900" role="img" aria-labelledby="title desc"><title id="title">Medianera</title><desc id="desc">A frontal drawing of an exposed party wall. Traces of floors, stairs, wallpaper, a tiled kitchen and old fixtures remain on a wall open to the sky.</desc>')
add('<defs><clipPath id="wall"><path d="'+wall+'"/></clipPath>')
for name,d,c in rooms:add(f'<clipPath id="{name}"><path d="{d}"/></clipPath>')
add('</defs>')
# Broad empty exterior; small ambient variations, not a vignette.
rect(0,0,1200,900,'#e3dfd4')
for i in range(1800):
    x,y=r.uniform(0,1200),r.uniform(0,900);dot(x,y,r.uniform(.2,1.3),r.choice(['#a8a297','#f6f2e7']),r.uniform(.03,.16))
# Adjacent structure, almost blank plane and narrow strip of exposed side.
path('M1009 779L1009 87L1041 76L1041 0L1145 0L1145 779Z','#b7b4a9')
path('M1009 87L1041 76L1041 779L1009 779Z','#9a988e')
line(1041,78,1041,778,'#e2ded2',1.6,.65)
for i in range(6): line(1042,140+i*113,1145,140+i*113,'#969388',.5,.34)
# Wall silhouette and revealed bricks.
path(wall,'#a39987',1,'#797367',.9)
add('<g clip-path="url(#wall)">')
for j,y in enumerate(range(101,790,15)):
    for x in range(100-(j%2)*19,1030,39):
        v=r.uniform(0,1);c=r.choice(['#b6a28a','#b29b80','#9c8873','#c3af95','#aa9580','#ad9b87'])
        rect(x+r.uniform(-1,1),y+r.uniform(-.6,.6),r.uniform(36,38),r.uniform(12.4,14.0),c,.83)
        if v<.21: line(x+3,y+3,x+32,y+4,'#dfd0b6',.6,.44)
# Former room surfaces, torn unevenly at the lower edges.
for name,d,c in rooms:
    path(d,c,.98)
    add(f'<g clip-path="url(#{name})">')
    # irregular layers of painted plaster, larger scuffs and smaller marks
    for i in range(380):
        x,y=r.uniform(140,980),r.uniform(125,760);w=r.uniform(2,42);h=r.uniform(1,17)
        path(f'M{x:.1f} {y:.1f}l{w*.6:.1f} {-h*.3:.1f} {w*.4:.1f} {h*.6:.1f} {-w*.18:.1f} {h*.7:.1f} {-w*.82:.1f} {-h*.22:.1f}Z',r.choice(['#f3e6ca','#8c806c','#a79881','#efe7d8']),r.uniform(.04,.20))
    if name=='bed':
        # wallpaper, a repeating small sprig; the pattern stops where a cupboard stood.
        for yy in range(153,345,17):
            for xx in range(262+(yy//17%2)*10,641,21):
                if 492<xx<591 and yy>197: continue
                if r.random()<.13:continue
                line(xx,yy+4,xx+1,yy-3,'#97856c',.65,.51)
                path(f'M{xx} {yy}q-5 -1 -5 -5q4 0 5 5M{xx+1} {yy-1}q2 -5 5 -4q0 4 -5 4','#998a73',.45)
        rect(496,204,89,132,'#ded1b5',.92)
        line(493,204,589,204,'#8e806a',1.2,.5)
        line(495,205,495,337,'#8e806a',1.2,.55)
        # four small fixing holes and pale square where a picture hung.
        rect(327,221,78,56,'#e2d6bc',.84)
        dot(365,218,1.7,'#746754',.8)
        line(327,277,405,277,'#a99a80',.8,.75)
    if name=='upper':
        # alternate blue-grey paint under a poorly stripped wall.
        path('M665 163L816 161L817 182L966 182L963 212L922 218L904 206L850 218L803 205L757 221L701 213L665 228Z','#9faeac',.63)
        rect(765,257,144,77,'#dad1bd',.72)
        line(765,257,909,257,'#8c8579',1.5,.5)
        for x in [779,895]:dot(x,255,2,'#6d6559',.9)
    if name=='middle':
        # two paint bands and scar of a small handrail.
        rect(152,485,302,74,'#91a29c',.84)
        line(154,485,449,485,'#e1ded0',1.5,.8)
        for x,y in [(185,513),(258,474),(332,434),(406,395)]:
            rect(x-4,y-2,8,4,'#716d60',.72)
            dot(x,y,1.6,'#4f514b',.8)
    if name=='kitchen':
        # precise old tile field, interrupted by a removed sink and pipes.
        for j,y in enumerate(range(427,555,21)):
            for i,x in enumerate(range(475,974,22)):
                if (i in [8,9,10,11,12] and j in [3,4,5]) or r.random()<.035:continue
                rect(x,y,20.8,19.8,r.choice(['#d9d8c7','#dbd9c8','#cfccba','#e0decf']),.93)
                if (i+j)%4==0:
                    path(f'M{x+10.5} {y+5}l4 5 -4 5 -4 -5Z','#8c9a90',.47)
        rect(654,489,109,64,'#b0a18a',.92)
        line(648,487,769,487,'#7b7465',1.7,.67)
        for x in [677,739]:
            dot(x,495,3,'#70685c',.8)
            line(x,500,x,551,'#8e8b7c',1.9,.75)
        # the light band left by a cupboard with a surviving bracket.
        rect(813,377,118,49,'#dfd5bd',.88)
        line(813,426,931,426,'#948874',1.1,.68)
        path('M917 411l0 11 9 0','none',1,'#756d61',1.8)
    if name=='lower':
        rect(154,688,825,68,'#a08c76',.48)
        path('M569 589L964 585L963 633L916 631L896 640L850 630L795 639L746 628L707 636L665 627L608 638L569 629Z','#d7c5a9',.55)
        rect(778,603,129,147,'#d4c0a5',.76)
        line(778,603,907,603,'#9d8c75',1.1,.85)
    add('</g>')
# Local abrasion and exposed brick: the room boundaries are traces, not a grid.
# These shapes interrupt the wallpaper and tile field instead of shading every room uniformly.
abrasions=[
 ('M265 176L286 170L298 186L288 203L303 217L295 245L310 254L302 278L276 285L269 312L252 318L252 173Z', '#a4947c'),
 ('M595 151L629 150L635 207L622 220L630 238L613 250L612 268L592 276L585 253L596 232L581 211L593 194Z', '#b1a18a'),
 ('M662 300L692 293L707 308L728 304L742 321L736 343L700 347L663 338Z', '#a79984'),
 ('M167 376L195 366L214 379L205 406L222 415L203 440L211 453L194 469L165 461Z', '#a69e8a'),
 ('M482 427L506 421L515 435L507 454L529 466L518 479L532 490L516 512L491 517L476 534L470 506Z', '#aea18a'),
 ('M867 517L882 503L904 512L911 536L934 544L949 559L891 559L871 551Z', '#ada08a'),
 ('M558 625L577 610L602 619L611 638L627 644L625 667L647 682L635 704L601 710L587 735L567 742L550 713L566 691L549 675Z', '#a99a82'),
 ('M155 682L174 666L192 680L187 710L208 727L203 756L154 759Z', '#a89780')]
for k,(d,c) in enumerate(abrasions):
    path(d,c,.96)
    add(f'<clipPath id="abrasion{k}"><path d="{d}"/></clipPath><g clip-path="url(#abrasion{k})">')
    for j,y in enumerate(range(100,790,15)):
        for x in range(100-(j%2)*19,1030,39):
            if (x+y+k)%7==0: continue
            rect(x,y,37,13,r.choice(['#a8947c','#b9a58c','#9a8874','#b4a088']),.77)
    add('</g>')
# Small torn plaster slivers, sparse and locally clustered.
for cx,cy in [(281,285),(606,248),(705,318),(199,451),(519,476),(909,541),(603,676)]:
    for j in range(37):
        x,y=r.gauss(cx,22),r.gauss(cy,16);w,h=r.uniform(1,6),r.uniform(.6,3.2)
        path(f'M{x:.1f} {y:.1f}l{w:.1f} {-h:.1f} {-w*.3:.1f} {h*1.8:.1f}Z',r.choice(['#e4d8bc','#837867','#b0a088']),r.uniform(.28,.62))
# Pencil marks with no surviving names, just a small group of uneven horizontal ticks.
for y,w in [(717,9),(703,13),(687,8),(674,12),(658,7),(647,10)]:
    line(792,y,792+w,y+r.uniform(-.6,.6),'#81725d',.8,.69)
# Ghost floors and missing joists: not perfectly regular, and no black outlines.
for y,x0,x1 in [(348,252,1008),(564,139,1008),(767,139,1008)]:
    path(f'M{x0} {y-2}L{x1} {y}L{x1} {y+7}L{x0} {y+8}Z','#827765',.87)
    for x in range(x0+18,x1-10,47):
        w=r.uniform(12,21);h=r.uniform(7,12);yy=y+r.uniform(-2,2)
        rect(x,yy,w,h,'#605a50',r.uniform(.65,.94))
        line(x,yy+h,x+w,yy+h,'#c8b69b',1,.68)
    line(x0,y-3,x1,y-2,'#d2c2a6',1.1,.7)
# Stair cut: individual riser/tread marks and stripped plaster below the old flight.
x0,y0=166,742; n=15; dx,dy=23,11.6
stair=f'M{x0} {y0}'
for i in range(n):stair+=f'h{dx}v{-dy}'
endx=x0+n*dx;endy=y0-n*dy
path(stair+f'L{endx} {endy+16}L{x0} {y0+16}Z','#8a7b66',.9)
path(stair,'none',1,'#625b50',1.9)
for i in range(n):
    x=x0+i*dx;y=y0-i*dy
    line(x+2,y+3,x+dx-2,y+3,'#dfceb0',1.2,.8)
# A second stair flight, the upper treads interrupted by a later coat.
x0,y0=166,548;dx,dy=18,10.9;n=15
s=f'M{x0} {y0}'
for i in range(n):s+=f'h{dx}v{-dy}'
path(s+f'L{x0+n*dx} {y0-n*dy+12}L{x0} {y0+12}Z','#8c8979',.66)
path(s,'none',.85,'#6e6d60',1.25)
# Vertical scars and surviving electrical conduit; short wires terminate without spectacle.
for x,y0,y1 in [(449,360,554),(641,150,341),(561,577,750),(976,183,552)]:
    path(f'M{x-5} {y0}L{x+4} {y0+3}L{x+7} {y1-2}L{x-6} {y1}Z','#8e806b',.58)
    line(x,y0,x+1,y1,'#e1d1b7',.8,.64)
path('M944 369L944 404Q944 409 949 409L953 409L953 551','none',.88,'#776c5d',2.4)
rect(937,373,13,18,'#8c8777',.96)
rect(939,375,9,14,'#cbc2ac',.9)
path('M953 550q-4 9 5 13t-2 13','none',.9,'#665c4c',1.5)
# Old cracks and residual fixing points, placed independently of pattern.
for x,y in [(280,178),(714,187),(333,368),(602,366),(882,583),(217,591),(611,641),(929,682)]:
    d=f'M{x} {y}'
    for k in range(r.randint(4,8)):
        x+=r.uniform(-12,12);y+=r.uniform(4,14);d+=f'L{x:.2f} {y:.2f}'
    path(d,'none',r.uniform(.31,.64),'#726755',.65)
for _ in range(5500):
    x,y=r.uniform(138,1009),r.uniform(108,779)
    dot(x,y,r.uniform(.25,1.25),r.choice(['#6e6251','#f4ead2','#9c8c74']),r.uniform(.06,.24))
add('</g>')
# Ragged edge on top, clipped plaster and the empty ground.
for x0,x1,y in [(252,425,141),(425,832,108),(832,1009,163),(138,252,304)]:
    for x in range(x0+1,x1-1,8):
        path(f'M{x} {y+1}l3 {-r.uniform(0,3):.2f} 4 2Z','#7f7668',.63)
rect(0,779,1200,121,'#ccc6b8')
path('M139 779L1009 779L1115 803L260 814Z','#a9a295',.34)
line(0,779,1200,779,'#ada69a',.8,.8)
for i in range(1600):
    x,y=r.uniform(0,1200),r.uniform(780,900);dot(x,y,r.uniform(.2,1.3),r.choice(['#aca294','#e6dfd0']),r.uniform(.05,.24))
# A few small remaining fragments along the foot of the wall, no scenic rubble.
for i in range(43):
    x=r.uniform(140,1009);y=779+r.expovariate(.16);s=r.uniform(1.2,6)
    path(f'M{x:.2f} {y:.2f}l{s:.2f} {-s*.4:.2f} {s*.7:.2f} {s*.8:.2f} {-s*1.3:.2f} {s*.15:.2f}Z',r.choice(['#a89a83','#968775','#c1af93']),.66)
add('</svg>')
svg=''.join(parts)
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Medianera</title><style>html{background:#e3dfd4;color:#4f4a42}body{margin:0;min-height:100svh;display:grid;place-items:center}main{width:min(100%,1320px,calc(133.333svh - 90px));box-sizing:border-box;padding:clamp(12px,3vw,44px)}svg{width:100%;height:auto;display:block}h1{font:normal 13px Georgia,serif;letter-spacing:.04em;margin:13px 0 0;text-align:left} @media(max-width:500px){main{padding:8px}h1{margin:8px 0 0}}</style></head><body><main>'''+svg+'''<h1>Medianera</h1></main></body></html>'''
if __name__=='__main__':
    Path(sys.argv[1] if len(sys.argv)>1 else 'index.html').write_text(html,encoding='utf-8')
    if len(sys.argv)>2:Path(sys.argv[2]).write_text(svg,encoding='utf-8')
