"""Original vector prints. Standard-library only; fixed seeded marks."""
import math, random
from html import escape
W,H=960,650
PAPER='#eee6d6'; INK='#262c2b'; TEAL='#42635e'; RUST='#ad5035'; OCHRE='#b9a27e'; PALE='#d7c9af'; WHITE='#f6efdf'; DARK='#253b38'
class Print:
 def __init__(self,seed): self.r=random.Random(seed);self.a=[];self.defs=[];self.n=0
 def add(self,s): self.a.append(s)
 def path(self,d,fill='none',stroke=INK,w=2,extra=''): self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')
 def poly(self,pts,fill,stroke=INK,w=2): self.add(f'<polygon points="{self.points(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round"/>')
 def points(self,p): return ' '.join(f'{x:.2f},{y:.2f}' for x,y in p)
 def line(self,x,y,u,v,c=INK,w=1,op=1): self.add(f'<path d="M{x:.2f} {y:.2f}L{u:.2f} {v:.2f}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" opacity="{op}"/>')
 def ellipse(self,x,y,rx,ry,fill,stroke='none',w=1): self.add(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')
 def rect(self,x,y,w,h,fill,stroke='none',sw=1): self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
 def clip(self,pts):
  self.n+=1; id=f'c{self.n}'; self.defs.append(f'<clipPath id="{id}"><polygon points="{self.points(pts)}"/></clipPath>');self.add(f'<g clip-path="url(#{id})">')
 def end(self): self.add('</g>')
 def hatch(self,pts,spacing=8,angle=35,c=INK,op=.25,w=.8):
  self.clip(pts); a=math.radians(angle);dx,dy=math.cos(a),math.sin(a); nx,ny=-dy,dx
  for d in range(-1300,1300,spacing):
   j=self.r.uniform(-.7,.7);self.line(480+nx*(d+j)-dx*1300,325+ny*(d+j)-dy*1300,480+nx*(d+j)+dx*1300,325+ny*(d+j)+dy*1300,c,w,op)
  self.end()
 def grain(self,pts,count,c=INK,op=.16):
  self.clip(pts); xs,ys=zip(*pts)
  for _ in range(count):
   x=self.r.uniform(min(xs),max(xs));y=self.r.uniform(min(ys),max(ys));self.line(x,y,x+self.r.uniform(.3,3),y+self.r.uniform(-.6,.6),c,self.r.uniform(.5,1.15),op)
  self.end()
 def wood(self,pts,axis=0,n=90,c=INK,op=.28):
  self.clip(pts);xs,ys=zip(*pts);xmin,xmax=min(xs),max(xs);ymin,ymax=min(ys),max(ys)
  for i in range(n):
   x=self.r.uniform(xmin,xmax);y=self.r.uniform(ymin,ymax);l=self.r.uniform(8,125)
   if axis==0: self.path(f'M{x:.1f} {y:.1f}q{l*.4:.1f} {self.r.uniform(-3,3):.1f} {l:.1f} {self.r.uniform(-2,2):.1f}',stroke=c,w=.8,extra=f'opacity="{op}"')
   else:self.path(f'M{x:.1f} {y:.1f}q{self.r.uniform(-3,3):.1f} {l*.4:.1f} {self.r.uniform(-2,2):.1f} {l:.1f}',stroke=c,w=.8,extra=f'opacity="{op}"')
  self.end()
 def svg(self): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}"><defs>{"".join(self.defs)}</defs><rect width="960" height="650" fill="{PAPER}"/>{"".join(self.a)}</svg>'

def old_room():
 p=Print(12)
 # interior, oblique plane. Large vacant space is the subject.
 wall=[(0,0),(960,0),(960,330),(0,388)];floor=[(0,388),(960,330),(960,650),(0,650)]
 p.poly(wall,PALE,'none');p.poly(floor,OCHRE,'none');p.wood(floor,1,290,INK,.17);p.grain(wall,1600,INK,.11)
 # side wall and opening
 p.poly([(0,0),(118,0),(118,354),(0,388)],TEAL,'none');p.hatch([(0,0),(118,0),(118,354),(0,388)],6,78,INK,.3)
 p.poly([(685,0),(890,0),(890,231),(685,245)],INK,INK,3);p.poly([(700,0),(875,0),(875,218),(700,231)],WHITE,'none');p.rect(783,0,7,226,INK);p.line(700,110,875,100,INK,6)
 p.poly([(681,242),(897,228),(914,239),(694,255)],INK,'none');p.line(118,354,960,304,INK,2);p.line(118,375,960,324,INK,4)
 # old floorboards: vanishing perspective from point (540,248)
 for x in range(-440,1500,105):
  u=540+(x-540)*.27;p.line(u,349,x,650,INK,1.6,.56)
 # protected patch, not an impossible exact rectangle; perspective and feathered edges
 patch=[(318,436),(586,419),(775,570),(273,604)]
 p.poly(patch,'#c2ad89','none');p.poly([(326,441),(582,425),(764,566),(284,596)],'#cbb897','none');p.grain(patch,1700,OCHRE,.26)
 for x in range(-440,1500,105):
  u=540+(x-540)*.27;p.clip(patch);p.line(u,349,x,650,INK,1.2,.43);p.end()
 # four small dark compression traces, imperfect and asymmetrical
 for x,y in [(337,450),(570,436),(298,583),(741,553)]:
  p.ellipse(x,y,7,2.5,'#89775b');p.ellipse(x+1,y-1,5,1.5,'#b9a27e')
 # oblique window light cutting across protected patch
 light=[(704,345),(884,335),(960,400),(960,471),(612,400)];p.poly(light,'#d8c9ad','none');p.grain(light,280,OCHRE,.20)
 p.line(780,341,938,453,'#b9a27e',3,.7)
 # screw on sill, a minor almost invisible event
 p.line(833,245,846,242,INK,2.6);p.line(834,241,835,248,INK,2)
 p.grain([(0,0),(960,0),(960,650),(0,650)],3000,INK,.08)
 return p.svg()

def landing():
 p=Print(23)
 # charcoal stairwell, long light shaft from door above
 p.rect(0,0,960,650,DARK);p.hatch([(0,0),(960,0),(960,650),(0,650)],8,83,INK,.28)
 p.poly([(0,0),(402,0),(287,650),(0,650)],TEAL,'none');p.grain([(0,0),(402,0),(287,650),(0,650)],1300,PAPER,.20)
 p.poly([(545,0),(798,0),(798,320),(545,300)],WHITE,'none');p.poly([(562,0),(775,0),(775,295),(562,278)],OCHRE,INK,3);p.rect(620,57,100,161,PALE,INK,2);p.ellipse(748,226,6,6,INK)
 # stairs, shadows on risers
 for i in range(7):
  y=305+i*52; left=446-i*69;right=866+i*35
  p.poly([(left,y),(right,y+13),(right+35,y+33),(left-19,y+21)],PALE,INK,1.4)
  p.poly([(left-19,y+21),(right+35,y+33),(right+35,y+65),(left-19,y+53)],OCHRE,INK,1.2)
  p.hatch([(left-19,y+21),(right+35,y+33),(right+35,y+65),(left-19,y+53)],5,2,INK,.32)
 # Tabletop separated from its legs, leaning across the lower stair.
 for i in range(4):
  x=72+i*25; y=287+i*13; pts=[(x,y),(x+17,y-3),(x+95,571+i*5),(x+75,574+i*5)];p.poly(pts,OCHRE,INK,2);p.wood(pts,1,40,INK,.4)
 p.add('<g transform="translate(0 105)">')
 top=[(170,179),(523,96),(700,379),(299,495)]
 p.poly([(170,179),(299,495),(311,515),(157,193)],RUST,INK,3);p.poly([(299,495),(700,379),(709,395),(311,515)],RUST,INK,3)
 p.poly(top,OCHRE,INK,4);p.wood(top,0,210,INK,.45)
 inner=[(207,201),(508,132),(654,364),(322,460)];p.poly(inner,PALE,INK,3);p.wood(inner,1,180,INK,.3)
 # apron visible on the underside; legs removed.
 p.poly([(207,201),(508,132),(523,155),(220,226)],RUST,INK,3)
 p.poly([(220,226),(322,460),(340,451),(239,217)],RUST,INK,3)
 p.poly([(508,132),(654,364),(635,373),(490,141)],RUST,INK,3)
 p.poly([(322,460),(654,364),(641,344),(313,438)],RUST,INK,3)
 p.poly([(378,420),(506,385),(496,371),(368,406)],INK,INK,2)
 for x,y in [(229,232),(501,153),(334,438),(631,365)]:
  p.ellipse(x,y,6,6,INK);p.ellipse(x,y,3,3,OCHRE)
 # remnant of adhesive tape, screws, paint on underside
 p.poly([(397,279),(449,264),(461,287),(407,303)],WHITE,'none');p.path('M412 284q11 -8 27 -9m-20 16 24 -7',stroke=INK,w=1.1)
 p.end()
 # railing crossing foreground, not a human figure
 p.path('M0 465L960 553L960 573L0 485Z',INK,INK,2);p.path('M49 487L49 650M250 506L250 650M473 527L473 650M690 547L690 650M906 568L906 650',stroke=INK,w=12)
 p.grain([(0,0),(960,0),(960,650),(0,650)],2500,PAPER,.10)
 return p.svg()

def underside():
 p=Print(34)
 # extreme detail. The print is an underside, not the room.
 p.rect(0,0,960,650,INK);board=[(36,24),(924,24),(924,626),(36,626)]
 p.poly(board,OCHRE,INK,3);p.wood(board,0,620,INK,.37);p.grain(board,4200,INK,.13)
 # joined boards with imperfect seam
 for y in [158,306,479]: p.path(f'M36 {y}Q300 {y-4} 514 {y+1}T924 {y-2}',stroke=INK,w=2,extra='opacity=".65"')
 # frame
 for pts in [[(36,24),(924,24),(878,96),(82,96)],[(36,24),(82,96),(82,555),(36,626)],[(924,24),(878,96),(878,555),(924,626)],[(36,626),(82,555),(878,555),(924,626)]]:
  p.poly(pts,RUST,INK,3);p.wood(pts,0,65,INK,.32)
 # stains and pale scrape, not explanatory labels
 p.path('M192 226Q255 202 312 225T402 276Q440 300 422 343T291 385Q202 379 175 318T192 226Z',fill='#9d805d',stroke='none',extra='opacity=".34"')
 p.path('M193 237Q240 208 310 233T402 285Q434 317 406 345T290 367Q221 365 193 324',stroke='#80694e',w=2,extra='opacity=".45"')
 for i in range(28):
  x=p.r.uniform(172,434);y=p.r.uniform(229,377);p.line(x,y,x+p.r.uniform(4,23),y+p.r.uniform(-4,3),OCHRE,1.3,.5)
 # old graphite pencil marks: measurements, a repeated drawing, a small illegible note
 p.path('M498 166L498 265M486 170L511 170M486 261L511 261M520 184L558 181M520 195L550 194',stroke=INK,w=1.7,extra='opacity=".55"')
 p.path('M342 454L347 412L369 396L389 415L388 453ZM351 429L379 428M359 412L359 451M399 440L410 409L435 407L449 441L399 440M413 410L414 440',stroke=INK,w=1.5,extra='opacity=".42"')
 p.path('M333 458q29 9 59 6t60 -6',stroke=INK,w=1.4,extra='opacity=".26"')
 # folded old paper wedged in apron; crop at bottom
 p.poly([(692,526),(808,519),(841,563),(716,572)],WHITE,INK,1.3);p.poly([(716,572),(841,563),(829,579),(724,588)],PALE,INK,1.2)
 for y in [537,544,551]:p.line(716,y,782,y-4,TEAL,1,.55)
 # screw socket with missing screw; other 3 screws intact
 for x,y in [(101,115),(859,115),(101,535)]:p.ellipse(x,y,11,11,INK);p.ellipse(x,y,8,8,PALE);p.line(x-5,y+3,x+5,y-3,INK,2)
 p.ellipse(859,535,11,11,INK);p.ellipse(859,535,5,5,DARK)
 # new cobalt-ish wax pencil drawing, partial near old mark, deliberately unresolved
 p.path('M615 354Q641 329 666 349L691 393L737 384L759 426L785 408',stroke=TEAL,w=5,extra='opacity=".85"');p.path('M614 354Q640 328 665 349L691 394L737 384L759 426L785 408',stroke=PAPER,w=.75,extra='opacity=".45"')
 return p.svg()

def new_room():
 p=Print(45)
 # lighter compact kitchen. No symmetrical echo of old room.
 p.rect(0,0,960,650,WHITE);wall=[(0,0),(960,0),(960,386),(0,345)];floor=[(0,345),(960,386),(960,650),(0,650)]
 p.poly(wall,PALE,'none');p.poly(floor,TEAL,'none');p.grain(wall,1700,INK,.13)
 # checker lino in perspective, clipped to floor
 p.clip(floor)
 for j in range(6):
  ya=348+10*j*j+15*j;yb=348+10*(j+1)**2+15*(j+1)
  for i in range(-9,10):
   a=480+i*(35+(ya-348)*.22);b=480+(i+1)*(35+(ya-348)*.22);c=480+(i+1)*(35+(yb-348)*.22);d=480+i*(35+(yb-348)*.22)
   p.poly([(a,ya),(b,ya),(c,yb),(d,yb)],WHITE if (i+j)%2==0 else TEAL,INK,.6)
 p.end();p.hatch(floor,10,40,INK,.08)
 # cupboard and window
 p.poly([(0,208),(299,226),(299,417),(0,384)],TEAL,INK,3);p.poly([(0,193),(315,211),(299,231),(0,213)],INK,INK,2)
 for x in [78,177,267]:p.line(x,231,x,400,INK,1.8);p.line(x-33,257,x-8,259,WHITE,3)
 p.rect(625,0,285,210,INK);p.rect(636,0,263,198,WHITE);p.line(764,0,764,198,INK,5);p.line(636,87,899,87,INK,4);p.rect(615,201,304,13,INK)
 # open curtain, patterned fabric (unlike previous room)
 curtain=[(628,0),(722,0),(702,173),(679,199),(630,187)];p.poly(curtain,TEAL,INK,2);p.hatch(curtain,9,84,WHITE,.55)
 # table in new space, back legs, front legs and red apron
 shadow=[(287,476),(676,445),(861,587),(504,632)];p.poly(shadow,DARK,'none');p.hatch(shadow,6,47,INK,.38)
 for pts in [[(327,330),(349,335),(341,476),(318,478)],[(687,353),(708,353),(726,492),(701,497)],[(477,444),(502,441),(497,624),(471,630)],[(815,424),(837,423),(860,586),(834,595)]]:
  p.poly(pts,OCHRE,INK,3);p.wood(pts,1,35,INK,.4)
 p.poly([(322,310),(691,326),(838,407),(472,438)],OCHRE,INK,3);p.wood([(322,310),(691,326),(838,407),(472,438)],0,190,INK,.4)
 p.poly([(322,310),(472,438),(472,454),(322,328)],RUST,INK,3);p.poly([(472,438),(838,407),(838,427),(472,458)],RUST,INK,3)
 # one drawer pulled just enough to see its darkness
 p.poly([(575,446),(696,435),(713,458),(590,471)],INK,INK,2);p.poly([(590,471),(713,458),(713,478),(590,491)],RUST,INK,2);p.ellipse(650,476,8,3,INK)
 # unremarkable lunch prep: plate, two halves of pear, pencil on tabletop
 p.ellipse(530,367,58,22,WHITE,INK,2);p.ellipse(530,367,44,15,PALE,INK,1)
 p.path('M509 363Q500 348 514 344Q527 340 532 355Q540 370 528 375Q517 377 509 363Z',fill=TEAL,stroke=INK,w=1.5);p.path('M538 357Q548 344 558 353Q565 362 558 371Q546 380 537 371Z',fill=OCHRE,stroke=INK,w=1.5)
 p.poly([(621,378),(707,386),(706,390),(620,383)],TEAL,INK,1);p.poly([(707,386),(718,389),(706,390)],PALE,INK,1)
 # small stool pulled partly out, foreground cropped
 p.poly([(79,530),(237,500),(311,551),(150,587)],RUST,INK,3);p.poly([(150,587),(311,551),(311,566),(150,603)],INK,INK,2);p.path('M150 603L143 650M300 570L310 650M92 548L85 650',stroke=INK,w=10)
 p.grain([(0,0),(960,0),(960,650),(0,650)],3500,INK,.09)
 return p.svg()

PRINTS=[old_room,landing,underside,new_room]
ALTS=["A vacant room with a pale patch on the floor and a tiny screw on the sill.","The table dismantled on a dark stairwell, its red apron and underside visible, with the four legs beside it.","Close view of the underside: worn wood, old pencil marks, folded paper and a newer blue line.","The table in a compact kitchen, with a plate and pencil on its top."]
