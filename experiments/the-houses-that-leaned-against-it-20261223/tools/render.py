"""Original deterministic lithographic drawing. No imported assets."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W,H=1800,1260
R=np.random.default_rng(120239)
# coordinates are authored on a 900 x 630 drawing plane
S=2

def poly(d, pts, color): d.polygon([(round(x*S),round(y*S)) for x,y in pts],fill=color)
def line(d,pts,color,width=.6): d.line([(round(x*S),round(y*S)) for x,y in pts],fill=color,width=max(1,round(width*S)))
def box(d,x,y,w,h,c): poly(d,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],c)
def ragged(d,pts,c,step=4,amplitude=1.4):
    out=[]
    for (x,y),(a,b) in zip(pts,pts[1:]+pts[:1]):
        n=max(1,int(np.hypot(a-x,b-y)/step))
        for k in range(n):
            t=k/n; out.append((x+(a-x)*t+R.uniform(-amplitude,amplitude),y+(b-y)*t+R.uniform(-amplitude,amplitude)))
    poly(d,out,c)

# perspective projection on exposed party wall. Coordinates local to wall.
def P(x,y): return (326+x*.91, 125+y*.89-x*.125)
def wallpoly(d,pts,c,rough=0):
    pts=[P(x,y) for x,y in pts]
    if rough: ragged(d,pts,c,amplitude=rough)
    else: poly(d,pts,c)
def wl(d,pts,c,w=.7): line(d,[P(x,y) for x,y in pts],c,w)

def render():
    im=Image.new('RGB',(W,H),(223,218,200)); d=ImageDraw.Draw(im)
    # overcast sky, far industrial horizon
    for y in range(0,430,2):
        t=y/430; box(d,0,y,900,2,tuple(int(a+(b-a)*t) for a,b in zip((218,223,217),(240,228,202))))
    poly(d,[(0,405),(67,382),(130,386),(130,365),(189,365),(189,396),(258,376),(326,391),(326,508),(0,544)],(143,143,131))
    for x in range(0,320,12): line(d,[(x,406),(x,483)],(130,132,122),.35)
    # courtyard and rubble
    poly(d,[(0,488),(326,466),(852,444),(900,482),(900,630),(0,630)],(165,151,130))
    poly(d,[(0,545),(325,501),(897,480),(900,630),(0,630)],(185,171,144))
    # adjoining surviving rear facade on right; front building silhouette
    poly(d,[(781,65),(889,113),(889,477),(781,478)],(94,91,82))
    poly(d,[(781,65),(900,97),(900,475),(889,477),(889,113)],(119,106,91))
    for y in (143,239,339,417):
        for x in (811,850):
            poly(d,[(x,y),(x+22,y+6),(x+22,y+54),(x,y+50)],(46,55,54))
            line(d,[(x+1,y+50),(x+23,y+55)],(186,167,132),2)
            line(d,[(x+12,y+4),(x+12,y+52)],(124,120,99),.7)
    # party wall: silhouette with stepped gable and chimney
    wall=[(0,55),(108,55),(108,20),(157,20),(157,55),(240,-20),(340,24),(390,24),(390,0),(418,0),(418,50),(500,50),(500,465),(0,465)]
    mask=Image.new('L',(W,H)); md=ImageDraw.Draw(mask); wallpoly(md,wall,255)
    layer=Image.new('RGB',(W,H),(151,97,74)); q=ImageDraw.Draw(layer)
    # exposed brick, hand irregular joints
    for j,y in enumerate(range(-30,480,8)):
        for x in range(-20+(j%2)*15,530,30):
            col=tuple(np.clip(np.array([151,100,78])+R.normal(0,9)+R.normal(0,2,3),0,255).astype(int))
            wallpoly(q,[(x+.8,y+.8),(x+28.9,y+.7),(x+29.4,y+7),(x+.6,y+7.2)],col)
            wl(q,[(x,y),(x+30,y)],(105,78,65),.45)
    # plaster remnants from actual authored former room layout; rough and chipped edges
    rooms=[
        ([(9,78),(146,78),(145,176),(9,176)],(197,179,147)),
        ([(153,79),(321,79),(321,177),(153,177)],(169,188,168)),
        ([(329,80),(489,80),(489,177),(330,177)],(198,163,128)),
        ([(8,191),(179,191),(179,290),(8,290)],(207,191,155)),
        ([(186,191),(321,191),(321,290),(186,290)],(138,157,154)),
        ([(328,191),(488,191),(488,290),(328,290)],(203,181,143)),
        ([(8,305),(227,305),(227,411),(8,411)],(194,163,131)),
        ([(235,305),(384,305),(384,411),(235,411)],(190,194,173)),
        ([(392,305),(489,305),(489,411),(392,411)],(165,177,168)),
    ]
    for pts,c in rooms:
        wallpoly(q,pts,c,rough=2.1)
        x0,y0=pts[0]; x1,y1=pts[2]
        # layers of worn wallpaper: fine vertical line pairs, interrupted lower bands
        for x in range(x0+8,x1-3,10):
            c2=tuple(max(0,v-12) for v in c)
            wl(q,[(x,y0+2),(x,y1-4)],c2,.38)
            if R.random()<.6: wl(q,[(x+2,y0+3),(x+2,y1-4)],c2,.27)
        wallpoly(q,[(x0,y1-13),(x1,y1-13),(x1,y1-6),(x0,y1-6)],tuple(max(0,v-26) for v in c),rough=.5)
        # exposed pockets: localized peeling, not uniform noise
        for _ in range(28):
            x=R.uniform(x0+3,x1-3); y=R.uniform(y0+3,y1-3); r=R.uniform(1,6)
            col=tuple(np.clip(np.array(c)+R.normal(-15,9)+R.normal(0,2,3),0,255).astype(int))
            wallpoly(q,[(x-r,y),(x,y-r*.7),(x+r*.8,y-r*.25),(x+r,y+r*.4),(x-r*.4,y+r*.6)],col)
    # Jagged larger islands of exposed masonry: old repairs, not decorative speckle.
    for cx,cy,rx,ry in [(147,104,22,38),(10,252,17,35),(315,267,29,22),(485,126,22,49),(255,397,33,24),(370,185,46,12),(84,81,20,12)]:
        pts=[]
        for a in np.linspace(0,2*np.pi,37,endpoint=False):
            r=R.uniform(.52,1.18); pts.append((cx+rx*np.cos(a)*r,cy+ry*np.sin(a)*r))
        wallpoly(q,pts,(151,104,81),rough=.7)
        # a few remnant brick courses, clipped to the local repair footprint
        for y in range(int(cy-ry*.6),int(cy+ry*.7),7):
            span=rx*.5*np.sqrt(max(0,1-((y-cy)/ry)**2))
            wl(q,[(cx-span,y),(cx+span,y)],(111,83,68),.45)
    # Two different interior finishes. A restrained stencil survives only in fragments.
    for y in range(95,166,18):
        for x in range(160,315,20):
            if R.random()<.30: continue
            c=(137,156,139)
            wl(q,[(x-2,y),(x,y-4),(x+2,y),(x,y+3),(x-2,y)],c,.38)
            if R.random()>.35: wl(q,[(x-3,y+4),(x,y+2),(x+3,y+4)],c,.3)
    # Long capillary cracks descending from former joists, discontinuous and thin.
    for x,y,n in [(26,176,43),(311,177,38),(473,178,52),(211,293,31),(409,292,43),(75,415,27)]:
        pts=[(x,y)]
        for j in range(n):
            x+=R.uniform(-1.2,1.2); y+=R.uniform(.7,1.5); pts.append((x,y))
        wl(q,pts,(113,108,91),.32)
    # faded rectangle left by wardrobe; tiny nail holes, patterned kitchen tile
    wallpoly(q,[(28,203),(84,203),(84,268),(28,268)],(221,205,175),rough=.6)
    wl(q,[(28,268),(84,268)],(139,113,91),.55)
    for x,y in [(52,208),(103,207),(255,115),(272,115),(369,226),(419,332),(95,350)]:
        wallpoly(q,[(x-1.2,y-1),(x+1,y-1),(x+1,y+1),(x-1,y+1)],(82,68,56))
    for y in range(232,283,10):
        for x in range(332,483,10):
            wallpoly(q,[(x,y),(x+9,y),(x+9,y+9),(x,y+9)],(187,194,177) if (x//10+y//10)%7 else (122,151,143))
            wl(q,[(x,y+9),(x+9,y+9)],(124,128,112),.3)
    # diagonal stair scar, layered paint and broken stair-step impressions
    for i in range(11):
        x=14+i*18; y=403-i*9
        wallpoly(q,[(x,y),(x+18,y),(x+18,y-8),(x,y-8)],(101,93,77),rough=.6)
        wl(q,[(x,y-9),(x+18,y-9),(x+18,y-18)],(224,209,176),.8)
    wl(q,[(11,412),(217,309)],(122,89,65),3.1)
    # cut ceiling/floor lines, exposed joist sockets and roof ghost
    for y in (180,294,415):
        wallpoly(q,[(0,y),(500,y),(500,y+6),(0,y+6)],(95,73,61),rough=1.4)
        for x in range(11,500,23):
            h=R.uniform(4,8); wallpoly(q,[(x,y-2),(x+7,y-2),(x+7,y+h),(x,y+h)],(65,58,50),rough=.5)
    wl(q,[(0,76),(240,-9),(500,76)],(96,69,58),4)
    wl(q,[(0,83),(240,-2),(500,83)],(196,156,118),1)
    # thin disconnected plumbing remains, dark drainage scars
    for x in (147,324,388):
        wl(q,[(x,87),(x,178),(x+3,184),(x+3,291),(x,296),(x,424)],(101,93,75),1.3)
    # narrow masonry edges
    wl(q,[(1,55),(1,465)],(74,68,58),2)
    wl(q,[(499,50),(499,465)],(76,62,52),1.6)
    # weathering texture: mottled plaster and variable dry ink, masked to wall
    ar=np.array(layer,dtype=np.float32)
    noise=R.normal(0,1,(H,W))
    small=Image.fromarray(np.uint8(R.uniform(0,255,(72,103)))).resize((W,H),Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(5))
    blot=(np.asarray(small,dtype=np.float32)-127)/10
    # Fine, vertically stretched damp marks interrupt the regular masonry and paper.
    streak=Image.fromarray(np.uint8(R.uniform(0,255,(23,370)))).resize((W,H),Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(2.5))
    st=(np.asarray(streak,dtype=np.float32)-127)/17
    ar+= (noise*3.5+blot+st)[:,:,None]
    layer=Image.fromarray(np.uint8(np.clip(ar,0,255)))
    im.paste(layer,(0,0),mask); d=ImageDraw.Draw(im)
    # left narrow surviving facade, closer and in shadow; asymmetric frame
    poly(d,[(0,72),(145,110),(145,458),(0,507)],(83,88,82))
    poly(d,[(0,72),(15,75),(15,500),(0,507)],(61,69,67))
    for y in (133,225,321,413):
        for x in (28,86):
            poly(d,[(x,y),(x+32,y+8),(x+32,y+64),(x,y+60)],(45,53,53))
            line(d,[(x,y+60),(x+33,y+64)],(155,151,129),1.8)
            line(d,[(x+16,y+4),(x+16,y+61)],(110,112,98),.9)
    # rubble: no regular noise pattern; concentrated at foot of wall
    for _ in range(570):
        x=R.uniform(155,886); y=R.uniform(471,625)
        if y>510 and R.random()<.74: continue
        z=R.uniform(.8,4.8)*(1+(y-470)/240); c=tuple(np.clip(np.array([141,127,105])+R.normal(0,19)+R.normal(0,2,3),0,255).astype(int))
        poly(d,[(x-z,y),(x-z*.3,y-z*.5),(x+z,y-z*.2),(x+z*.7,y+z*.4)],c)
    # isolated bent steel rod and discarded plank
    line(d,[(203,530),(221,506),(233,510),(240,503)],(74,75,65),1.1)
    poly(d,[(495,555),(588,534),(592,538),(500,561)],(120,101,78))
    line(d,[(496,554),(588,534)],(211,186,144),.9)
    # foreground marks and telegraph wire, asymmetrical and thin
    line(d,[(0,98),(180,122),(320,120),(586,84),(900,26)],(63,69,66),.6)
    line(d,[(0,112),(180,136),(320,136),(586,101),(900,42)],(86,89,79),.45)
    # Shadow cast by the standing structure, falling across both former rooms and rubble.
    shadow=Image.new('L',(W,H),0); sd=ImageDraw.Draw(shadow)
    poly(sd,[(0,240),(103,238),(554,501),(790,630),(0,630)],120)
    shadow=shadow.filter(ImageFilter.GaussianBlur(3.2))
    im=Image.composite(Image.blend(im,Image.new('RGB',(W,H),(50,61,59)),.44),im,shadow)
    # unifying fine paper surface + soft litho grain
    ar=np.asarray(im,dtype=np.float32).copy(); ar+=R.normal(0,2.6,(H,W,1))
    return Image.fromarray(np.uint8(np.clip(ar,0,255))).crop((530,100,1590,1110))

if __name__=='__main__':
    import sys
    render().save(Path(sys.argv[1]),format='PNG',compress_level=7)
