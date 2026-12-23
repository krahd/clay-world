"""Render original procedural dusk drawing and a fixed, composed stereo score."""
from pathlib import Path
import numpy as np, json, wave, subprocess
from PIL import Image, ImageDraw, ImageFilter
ROOT=Path(__file__).resolve().parents[1]; A=ROOT/'assets'; A.mkdir(exist_ok=True)
W,H=1440,900; rng=np.random.default_rng(68231)
Y,X=np.mgrid[0:H,0:W]; y=Y/H;x=X/W
# A high horizon, with a quiet central channel and a heavy foreground bank.
def noise(w,h,seed):
 r=np.random.default_rng(seed); a=r.integers(0,256,(h,w),dtype=np.uint8)
 return np.asarray(Image.fromarray(a).resize((W,H),Image.Resampling.BICUBIC),dtype=np.float32)/255-.5
n= noise(45,29,12)*7+noise(180,112,13)*4+rng.normal(0,1.9,(H,W)); cloud=noise(12,8,19)*10
haze=np.exp(-((y-.46)/.15)**2); cool=np.clip(1-y*1.45,0,1)
base=np.stack([13+20*haze+5*cool,22+20*haze+7*cool,32+17*haze+10*cool],axis=2)
base+= (n+cloud*(y<.48))[...,None]
# water, with sparse irregular horizontal scoring, no perfectly repeated lines
water=y>.465
wv=(np.sin(Y*.095+noise(20,120,15)*7)*1.8+noise(55,160,17)*6)*water
base+=wv[...,None]; base-= ((y-.465).clip(0)*22)[...,None]
img=Image.fromarray(np.clip(base,0,255).astype('uint8'),'RGB')
d=ImageDraw.Draw(img)
for i in range(4100):
 yy=int(rng.uniform(.47,1)*H); xx=int(rng.uniform(0,W)); z=(yy/H-.47)/.53
 length=int(rng.uniform(2,30)*(0.25+z)); rgb=tuple(np.array(img.getpixel((xx,yy)))+rng.integers(-6,8))
 d.line((xx,yy,min(W-1,xx+length),yy),fill=tuple(int(np.clip(c,0,255)) for c in rgb))
# uneven hills and banks, layered silhouettes, each with a distinct geological contour
lands=[
 ([(0,.445),(.07,.415),(.14,.425),(.21,.382),(.29,.419),(.35,.432),(.43,.461)],.481,(25,33,42),5),
 ([(.53,.463),(.61,.435),(.69,.418),(.76,.397),(.81,.403),(.88,.375),(1,.414)],.480,(24,31,40),6),
 ([(0,.414),(.06,.384),(.11,.397),(.17,.361),(.23,.404),(.28,.439),(.36,.466)],.503,(15,23,31),7),
 ([(.65,.468),(.71,.439),(.77,.421),(.84,.429),(.90,.390),(.95,.406),(1,.394)],.497,(16,24,31),8),
 ([(0,.470),(.07,.459),(.12,.493),(.17,.509),(.22,.514),(.28,.538),(.32,.558),(.36,.568),(.28,.595),(.18,.630),(.08,.671),(0,.695)],.78,(11,17,23),9),
 ([(.73,.532),(.78,.515),(.83,.513),(.88,.496),(.94,.504),(1,.470)],.61,(13,19,25),10),
]
for idx,(pts,bottom,col,seed) in enumerate(lands):
 rr=np.random.default_rng(seed); xp,yp=zip(*pts); xs=np.linspace(xp[0],xp[-1],int((xp[-1]-xp[0])*W)+1); ys=np.interp(xs,xp,yp)+rr.normal(0,.0015,len(xs))+.0015*np.sin(xs*277)
 poly=[(int(a*W),int(b*H)) for a,b in zip(xs,ys)]
 # The water-facing edge returns to the frame on an irregular diagonal.
 if idx in (0,2):
  tip=poly[-1]; poly +=[(tip[0]-13,tip[1]+5),(int(tip[0]*.78),int(bottom*H)),(0,int((bottom+.014)*H))]
 elif idx in (1,3):
  tip=poly[0]; poly +=[(W,int((bottom+.012)*H)),(int(tip[0]+(W-tip[0])*.23),int(bottom*H)),(tip[0]+9,tip[1]+5)]
 elif idx==4:
  poly=[(0,int(.47*H)),(int(.09*W),int(.46*H)),(int(.15*W),int(.49*H)),(int(.26*W),int(.535*H)),(int(.32*W),int(.55*H)),(int(.37*W),int(.568*H)),(int(.335*W),int(.591*H)),(int(.29*W),int(.625*H)),(int(.21*W),int(.654*H)),(int(.16*W),int(.72*H)),(int(.07*W),int(.76*H)),(0,int(.80*H))]
 elif idx==5:
  tip=poly[0];poly +=[(W,int(.616*H)),(int(.90*W),int(.603*H)),(int(.81*W),int(.578*H)),(int(.75*W),int(.55*H)),(tip[0],tip[1]+4)]
 mask=Image.new('L',(W,H)); ImageDraw.Draw(mask).polygon(poly,fill=255)
 arr=np.zeros((H,W,3),dtype=np.uint8); tex=n*.50+noise(70,50,seed+70)*5
 for k in range(3):arr[:,:,k]=np.clip(col[k]+tex,0,255)
 img.paste(Image.fromarray(arr),mask=mask)
# hand-shaped clustered buildings, almost swallowed by the hillside; no outlines of windows in the unlit state.
d=ImageDraw.Draw(img); windows=[]
# (x,y,width,height); left hamlet is nearer, right is distant and spare
houses=[(.065,.477,35,24),(.103,.488,26,19),(.142,.502,30,23),(.195,.524,39,24),(.238,.541,23,17),(.276,.554,28,19),(.755,.518,17,12),(.790,.515,18,14),(.821,.513,25,15),(.867,.504,20,13),(.902,.501,16,12),(.941,.496,26,17)]
for i,(xx,yy,bw,bh) in enumerate(houses):
 cx=int(xx*W); by=int(yy*H); left=cx-bw//2; top=by-bh
 d.polygon([(left-3,top+1),(cx-2,top-int(bh*.39)),(left+bw+3,top+2)],fill=(7,12,17))
 d.polygon([(left,top),(left+bw,top),(left+bw-1,by),(left+1,by+1)],fill=(14,19,24) if i%3 else (19,23,27))
 d.line((left,by,left+bw,by),fill=(8,13,18))
 windows.append(dict(x=round((cx-2)/W,6),y=round((top+bh*.52)/H,6),w=(3 if i<6 else 2),h=(5 if i<6 else 3),water=round((.79 if i<2 else .70 if i<4 else .64 if i==4 else .605 if i==5 else .625 if i>9 else .59 if i>6 else .56)*H/H,6)))
# fine drypoint scratches on the foreground silhouette, deliberately sparse and sloped
for i in range(1550):
 xx=int(rng.uniform(0,.31)*W); yy=int(rng.uniform(.53,.99)*H)
 if xx/W < max(0,.34-(yy/H-.56)*1.0):
  l=int(rng.uniform(2,11));d.line((xx,yy,xx+l,yy-2), fill=(15,21,27) if i%4 else (21,26,30))
# subtle vignette
arr=np.asarray(img).astype(float); vign=np.clip(1-.27*((x-.51)**2*2+(y-.49)**2*1.8),.7,1);arr*=vign[...,None]
Image.fromarray(np.uint8(np.clip(arr,0,255))).save(A/'night.jpg',quality=93,subsampling=0,optimize=False)
# score: composed by hand. Each side has its own melodic phrase, then the two overlap,
# interrupt, and finish on different notes. Times are seconds, pitches MIDI, amplitude, window.
# Timing is independent of rendering frame rate. No repeated random note generator.
left=[(1.8,50,.7,0),(2.62,57,.48,2),(3.48,55,.57,1),(5.00,53,.65,4),
 (10.0,50,.62,0),(10.82,57,.53,2),(11.67,55,.52,1),(12.58,60,.40,3),(13.75,53,.7,4),
 (19.1,50,.65,0),(19.95,55,.5,1),(20.81,57,.54,2),(21.65,62,.43,5),(23.2,60,.6,3),(24.92,53,.62,4),
 (28.35,57,.51,2),(29.2,55,.5,1),(30.06,53,.6,4),(31.77,50,.62,0),(34.34,52,.43,5),
 (38.0,50,.68,0),(40.57,57,.38,2)]
right=[(6.7,65,.62,7),(7.73,64,.52,9),(8.77,60,.58,6),
 (14.9,65,.55,7),(15.93,64,.51,9),(16.96,62,.48,10),(18.0,60,.55,6),
 (21.7,65,.56,7),(22.73,64,.54,9),(23.77,62,.48,10),(24.8,69,.44,11),(26.35,67,.57,8),
 (29.15,65,.55,7),(30.18,64,.5,9),(31.21,60,.56,6),(33.28,62,.53,10),(35.34,64,.44,9),
 (38.87,65,.51,7),(41.60,64,.42,9)]
events=sorted([dict(t=t,m=m,v=v,i=i,side=s) for s,seq in enumerate([left,right]) for t,m,v,i in seq],key=lambda e:e['t'])
DURATION=46; sr=44100; audio=np.zeros((DURATION*sr,2),dtype=np.float64)
for j,e in enumerate(events):
 rr=np.random.default_rng(900+j); s=e['side']; f=440*2**((e['m']-69)/12); tt=np.arange(int(sr*3.1))/sr
 # ceramic-like modal strike at left, narrower, brighter string-like pluck at right.
 ratios=[1,2.002,2.71,3.93,5.43,7.2] if not s else [1,2,3.006,4.009,5.013,6.02]
 amps=[1,.29,.15,.12,.07,.035] if not s else [1,.32,.23,.10,.055,.024]
 decays=[.78,.36,.21,.16,.10,.065] if not s else [1.02,.51,.28,.20,.13,.08]
 signal=sum(a*np.sin(2*np.pi*f*r*tt+rr.uniform(-.04,.04))*np.exp(-tt/d) for a,r,d in zip(amps,ratios,decays))
 raw=rr.normal(0,1,len(tt)); raw=np.r_[0,np.diff(raw)]*.06*np.exp(-tt/.014)
 signal=(signal+raw)*(1-np.exp(-tt/.004))*e['v']*.15
 pan=.22 if not s else .79; gains=np.sqrt([1-pan,pan]); start=round(e['t']*sr); end=min(start+len(tt),len(audio)); audio[start:end]+=signal[:end-start,None]*gains
 # quiet reflections across water: diffusion-like taps, not additional notes or feedback.
 for delay,level in [(0.071,.12),(.149,.09),(.233,.075),(.382,.043),(.571,.025)]:
  off=start+round(delay*sr); end=min(off+len(tt),len(audio)); audio[off:end]+=signal[:end-off,None]*gains[::-1]*level
# final silence is deliberate; no looping, peak normalisation only, no invented field recording
peak=np.max(np.abs(audio));audio*=.70/peak
pcm=(np.clip(audio,-1,1)*32767).astype('<i2')
with wave.open(str(A/'score.wav'),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes(pcm.tobytes())
subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(A/'score.wav'),'-map_metadata','-1','-c:a','libmp3lame','-b:a','160k','-write_xing','1',str(A/'score.mp3')],check=True)
(A/'score.json').write_text(json.dumps(dict(duration=DURATION,windows=windows,events=events),separators=(',',':'))+'\n')
print('events',len(events),'peak before normalization',peak,'audio RMS',np.sqrt(np.mean(audio**2)))
