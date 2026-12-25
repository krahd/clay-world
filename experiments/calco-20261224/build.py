"""Calco: deterministic original drawn pressure marks, not a scan."""
from pathlib import Path
import sys, io, base64, math, json, html
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W,H=960,1240
# Original one-stroke alphabet. Coordinates are in pen units, not a font asset.
# Multiple strokes separated by |; space separated coordinate pairs.
GLYPHS={
'A':'0,1 .39,.02 .78,1|.15,.62 .63,.59',
'B':'.05,1 .04,.03 .41,.03 .65,.17 .62,.36 .45,.47 .05,.49|.42,.48 .68,.57 .71,.77 .59,.95 .05,1',
'C':'.72,.15 .53,.02 .24,.07 .07,.29 .04,.68 .19,.91 .46,.99 .73,.83',
'D':'.04,1 .05,.02 .36,.04 .65,.24 .72,.48 .65,.77 .45,.96 .04,1',
'E':'.69,.03 .04,.04 .03,.98 .73,.96|.05,.49 .53,.47',
'F':'.72,.03 .05,.04 .02,1|.05,.48 .55,.47',
'G':'.72,.16 .52,.03 .24,.06 .06,.32 .06,.68 .23,.94 .53,.98 .72,.8 .72,.55 .43,.56',
'H':'.05,.02 .05,1|.72,.03 .68,1|.05,.5 .7,.48',
'I':'.16,.02 .15,1',
'J':'.64,.03 .62,.7 .52,.94 .29,1 .09,.9 .03,.75',
'K':'.05,.03 .04,1|.7,.03 .07,.56 .74,1',
'L':'.06,.02 .04,.98 .66,.98',
'M':'.02,1 .04,.03 .43,.63 .8,.02 .84,1',
'N':'.04,1 .05,.03 .73,.97 .72,.02',
'O':'.39,.03 .16,.12 .04,.37 .05,.71 .22,.95 .49,.98 .7,.83 .77,.51 .69,.19 .39,.03',
'P':'.04,1 .04,.04 .42,.04 .65,.18 .68,.39 .51,.55 .05,.55',
'Q':'.39,.03 .16,.12 .04,.37 .05,.71 .22,.95 .49,.98 .7,.83 .77,.51 .69,.19 .39,.03|.46,.69 .85,1.06',
'R':'.04,1 .04,.04 .41,.04 .65,.18 .68,.39 .51,.54 .05,.55|.37,.55 .73,1',
'S':'.72,.15 .52,.04 .25,.07 .09,.23 .16,.42 .5,.53 .68,.69 .62,.88 .41,.99 .13,.94 .03,.83',
'T':'.01,.04 .75,.03|.4,.05 .37,1',
'U':'.04,.02 .03,.67 .1,.87 .34,.99 .59,.93 .71,.72 .73,.03',
'V':'.02,.03 .36,1 .73,.02',
'W':'.02,.03 .22,1 .48,.41 .69,.98 .93,.02',
'X':'.02,.04 .75,.98|.73,.02 .04,.99',
'Y':'.01,.02 .38,.51 .73,.02|.38,.51 .36,1',
'Z':'.02,.04 .72,.04 .04,.97 .75,.97',
'Á':'0,1 .39,.02 .78,1|.15,.62 .63,.59|.34,-.18 .53,-.32',
'É':'.69,.03 .04,.04 .03,.98 .73,.96|.05,.49 .53,.47|.33,-.18 .52,-.32',
'Í':'.16,.02 .15,1|.12,-.17 .3,-.32',
'Ó':'.39,.03 .16,.12 .04,.37 .05,.71 .22,.95 .49,.98 .7,.83 .77,.51 .69,.19 .39,.03|.33,-.18 .52,-.32',
'Ú':'.04,.02 .03,.67 .1,.87 .34,.99 .59,.93 .71,.72 .73,.03|.33,-.18 .52,-.32',
'Ñ':'.04,1 .05,.03 .73,.97 .72,.02|.2,-.2 .35,-.28 .5,-.19 .65,-.24',
'.':'.07,.98 .12,.98', ',':'.13,.94 .05,1.12',
}
# Lower-case strokes use a common baseline, but their ascenders, descenders,
# pen lifts and widths are drawn independently.
GLYPHS.update({
'a':'.54,.44 .35,.33 .15,.42 .05,.63 .08,.87 .23,.98 .44,.91 .57,.72|.57,.34 .56,.83 .63,.98 .72,.95',
'b':'.08,0 .06,.96|.07,.59 .25,.36 .46,.35 .59,.5 .61,.72 .49,.92 .29,.98 .07,.91',
'c':'.58,.43 .42,.33 .22,.36 .08,.52 .05,.73 .15,.92 .36,.98 .6,.88',
'd':'.57,.46 .36,.34 .16,.39 .06,.57 .05,.8 .2,.97 .4,.93 .56,.76|.59,.02 .56,.79 .64,.98 .73,.95',
'e':'.07,.66 .49,.6 .55,.48 .42,.34 .24,.36 .08,.53 .06,.76 .19,.94 .39,.98 .6,.88',
'f':'.15,1.01 .19,.45 .24,.12 .37,.02 .54,.05|.03,.4 .49,.39',
'g':'.55,.43 .35,.34 .14,.4 .05,.59 .07,.82 .25,.98 .45,.89 .55,.74|.56,.35 .54,1.14 .43,1.31 .19,1.36 .03,1.23',
'h':'.07,.01 .05,.98|.08,.58 .25,.38 .44,.35 .57,.48 .58,.94',
'i':'.12,.36 .1,.83 .17,.96 .25,.94|.14,.12 .16,.12',
'j':'.23,.35 .21,1.12 .13,1.3 .01,1.28|.24,.12 .25,.12',
'k':'.07,.01 .04,.98|.57,.35 .09,.66 .63,.99',
'l':'.12,.02 .07,.79 .12,.94 .26,.96',
'm':'.04,.35 .05,.97|.05,.52 .2,.34 .34,.38 .41,.54 .41,.96|.42,.55 .57,.35 .72,.38 .8,.53 .8,.95',
'n':'.05,.34 .05,.98|.05,.53 .23,.35 .4,.37 .53,.49 .54,.96',
'o':'.33,.34 .15,.4 .06,.59 .07,.78 .2,.94 .39,.97 .56,.86 .62,.63 .55,.44 .33,.34',
'p':'.07,.34 .06,1.35|.08,.56 .26,.36 .47,.35 .6,.51 .6,.74 .48,.92 .26,.97 .08,.88',
'q':'.57,.44 .36,.33 .15,.38 .05,.57 .06,.8 .23,.96 .42,.89 .57,.71|.57,.34 .56,1.36',
'r':'.05,.36 .06,.98|.06,.56 .2,.37 .37,.36 .47,.43',
's':'.54,.41 .37,.34 .2,.39 .12,.51 .22,.62 .44,.71 .51,.83 .42,.94 .25,.98 .06,.9',
 't':'.23,.12 .2,.78 .24,.94 .39,.96 .47,.9|.03,.41 .47,.39',
'u':'.06,.35 .05,.77 .13,.91 .3,.97 .48,.88 .57,.71|.57,.35 .56,.84 .63,.98 .72,.95',
'v':'.03,.35 .29,.99 .56,.34',
'w':'.02,.35 .21,.98 .42,.49 .62,.98 .82,.34',
'x':'.04,.35 .58,.98|.55,.36 .03,.98',
'y':'.05,.35 .06,.77 .15,.94 .31,.97 .5,.85 .57,.69|.57,.35 .54,1.14 .42,1.32 .17,1.34 .04,1.24',
'z':'.04,.36 .55,.36 .05,.98 .6,.96',
})
for accented,base in [('á','a'),('é','e'),('í','i'),('ó','o'),('ú','u')]:
    GLYPHS[accented]=GLYPHS[base].split('|')[0] if base=='i' else GLYPHS[base]
    GLYPHS[accented]+='|.21,.19 .37,.05'
GLYPHS['ñ']=GLYPHS['n']+'|.1,.17 .23,.1 .36,.17 .49,.12'
# Line divisions are part of the imagined writing, not responsive layout.
LINES=[
 ('El mantel de flores',109,182,49),
 ('es prestado.',116,236,48),
 ('Hay que lavarlo a mano.',113,292,48),
 ('Si todavía tenés el papel',108,378,45),
 ('del taller fijate si anotaron',117,431,45),
 ('el número de la otra llave.',117,484,45),
 ('La del portón no sirve',124,572,48),
 ('para el candado.',134,628,48),
 ('El domingo no viene Raúl',179,782,42),
]
def smooth(pts):
    # A little softening of hand-made corners, keeping endpoints.
    out=[pts[0]]
    for a,b,c in zip(pts,pts[1:],pts[2:]):
        out.extend([(a[0]*.09+b[0]*.91,a[1]*.09+b[1]*.91),b,(c[0]*.09+b[0]*.91,c[1]*.09+b[1]*.91)])
    return out+[pts[-1]]

def create_maps(depth=1.0):
    rng=np.random.default_rng(47019)
    # Draw at twice the rendered resolution so sub-pixel strokes retain shape.
    S=2; im=Image.new('L',(W*S,H*S)); draw=ImageDraw.Draw(im)
    for line_no,(line,x0,y0,size) in enumerate(LINES):
        x=x0; tilt=rng.uniform(-.025,.025); phase=rng.uniform(0,6.28)
        for i,ch in enumerate(line):
            if ch==' ': x+=size*rng.uniform(.43,.63);continue
            raw=GLYPHS[ch]; sx=size*rng.uniform(.90,1.06); sy=size*rng.uniform(.90,1.09)
            slant=rng.uniform(-.055,.14); y=y0+(x-x0)*tilt+1.5*math.sin(i*.8+phase)+rng.normal(0,1.2)
            right=max(float(p.split(',')[0]) for s in raw.split('|') for p in s.split())
            for stroke in raw.split('|'):
                pts=[]
                for p in stroke.split():
                    a,b=map(float,p.split(','));pts.append(((x+(a+slant*(1-b))*sx)*S,(y+b*sy)*S))
                pts=smooth(pts)
                width=rng.uniform(1.65,2.65)*S
                strength=rng.uniform(.56,1.0)*(.77 if line_no in (2,5,8) else 1.0)
                phase2=rng.uniform(0,6.28)
                # Interpolate varying pressure along the pen's path, rather than
                # stamping an equally deep typographic outline.
                samples=[pts[0]]
                for a,b in zip(pts,pts[1:]):
                    n=max(1,math.ceil(math.dist(a,b)/3))
                    samples.extend([(a[0]+(b[0]-a[0])*j/n,a[1]+(b[1]-a[1])*j/n) for j in range(1,n+1)])
                for j,(a,b) in enumerate(samples):
                    v=j/max(1,len(samples)-1)
                    taper=.66+.34*min(1,v*8,(1-v)*8)
                    pressure=round(255*strength*taper*(.80+.20*math.sin(v*6.28+phase2)))
                    r=width*taper*(.82+.18*math.cos(v*6.28+phase2))/2
                    draw.ellipse((a-r,b-r,a+r,b+r),fill=pressure)
            x+=sx*(right+rng.uniform(.075,.16))
        assert x<W-25,(line,x)
    mask=im.resize((W,H),Image.Resampling.LANCZOS)
    narrow=np.asarray(mask.filter(ImageFilter.GaussianBlur(.68)),dtype=np.float32)/255
    wide=np.asarray(mask.filter(ImageFilter.GaussianBlur(2.2)),dtype=np.float32)/255
    # A compressed trough with a shallow raised shoulder around the stroke.
    groove=depth*(-1.10*narrow+.44*wide)
    y,x=np.mgrid[:H,:W].astype(np.float32)
    def noise(w,h):
        a=rng.integers(0,256,(h,w),dtype=np.uint8)
        return (np.asarray(Image.fromarray(a).resize((W,H),Image.Resampling.BICUBIC),dtype=np.float32)-127.5)/127.5
    # Irregular paper fibres, subtle compression marks, and two shallow handling creases.
    micro=noise(W,H); fine=noise(W//2,H//2); medium=noise(70,90); broad=noise(13,17)
    crease1=np.exp(-((y-(1017+.054*(x-480)+6*np.sin(x/160)))/3.2)**2)*np.exp(-((x-710)/330)**2)
    crease2=np.exp(-((x-(77+.035*(y-630)))/4.4)**2)*np.exp(-((y-880)/270)**2)
    height=groove+.022*micro+.047*fine+.095*medium+.58*broad+.32*crease1-.17*crease2
    gy,gx=np.gradient(height)
    # Base albedo has no glyph information. Legibility is produced by raking light.
    albedo=np.clip(239+1.8*micro+1.2*fine+1.5*medium+3.4*broad,220,250)
    enc=np.stack((np.clip(np.round(128+gx*130),0,255),np.clip(np.round(128+gy*130),0,255),np.round(albedo)),axis=-1).astype(np.uint8)
    return Image.fromarray(enc),mask

def png_bytes(im):
    b=io.BytesIO();im.save(b,format='PNG',compress_level=9);return b.getvalue()

def build(out,depth=1.0):
    image,_=create_maps(depth)
    data=base64.b64encode(png_bytes(image)).decode('ascii')
    text='\n'.join(t for t,*_ in LINES if t)
    template=Path(__file__).with_name('template.html').read_text(encoding='utf8')
    out.write_text(template.replace('@@MAP@@',data).replace('@@TEXT@@',html.escape(text)),encoding='utf8')

if __name__=='__main__':
    build(Path(sys.argv[1]),float(sys.argv[2]) if len(sys.argv)>2 else 1.0)
