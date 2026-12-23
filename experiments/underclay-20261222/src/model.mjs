// A relief made jointly by a visitor and three moving forms.
export const N=448, R=.916, DT=1/30;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const tau=Math.PI*2;
export const index=(x,y)=>Math.round(clamp((y+1)*.5*(N-1),0,N-1))*N+Math.round(clamp((x+1)*.5*(N-1),0,N-1));
export function radius(t){return R+.010*Math.sin(3*t+.3)+.009*Math.cos(7*t-1)+.004*Math.sin(13*t);}
export function inside(x,y,margin=0){return Math.hypot(x,y)<radius(Math.atan2(y,x))-margin;}
function rng(seed){return()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};}
export function create(seed=7351){
 const random=rng(seed),len=N*N;
 const s={seed,time:0,base:new Float32Array(len),grain:new Float32Array(len),mask:new Uint8Array(len),edge:new Float32Array(len),user:new Float32Array(len),traces:new Float32Array(len),live:new Float32Array(len),marks:0,agents:[
 {x:-.34,y:-.31,a:.4,phase:.6,kind:0}, {x:.34,y:-.12,a:2.1,phase:2,kind:1}, {x:-.08,y:.39,a:-.6,phase:4.8,kind:2}]};
 for(let j=0;j<N;j++)for(let i=0;i<N;i++){
  const x=i*2/(N-1)-1,y=j*2/(N-1)-1,k=j*N+i,t=Math.atan2(y,x),r=Math.hypot(x,y),rr=radius(t),d=rr-r;
  if(d<=0)continue;s.mask[k]=1;s.edge[k]=Math.min(1,d/(2.2/(N-1)));
  const fine=(random()-.5), med=.53*Math.sin(x*59+y*31+3.1*Math.sin(y*13))+.47*Math.sin(x*39-y*51+2.9*Math.sin(x*17)), broad=.53*Math.sin(x*11+y*7+2*Math.sin(y*5))+.47*Math.cos(y*13-x*7+2*Math.sin(x*4));
  s.grain[k]=fine*.48+med*.18+broad*.34;
  // Soft rounded lip, thrown rings, slightly irregular hand-worked floor.
  const lip=.095*Math.exp(-(((d-.047)/.035)**2)), bevel=.035*Math.min(1,d/.019);
  const ring=.00065*Math.sin((r+.012*Math.sin(t*5)+.006*Math.sin(t*9))*225)*(.18+.82*Math.exp(-(((r-.75)/.15)**2)));
  s.base[k]=bevel+.045*r*r+lip+ring+.00075*med+.0038*broad+.00065*fine;
 }
 return s;
}
// Bounded patch stamps; elliptical, rotated when appropriate. Signed material changes.
export function stamp(field,x,y,rx,ry,angle,amount,mode='add',mask=null){
 const c=Math.cos(angle),q=Math.sin(angle),rad=Math.max(rx,ry)*2.7,scale=(N-1)/2;
 const x0=Math.max(0,Math.floor((x-rad+1)*scale)),x1=Math.min(N-1,Math.ceil((x+rad+1)*scale));
 const y0=Math.max(0,Math.floor((y-rad+1)*scale)),y1=Math.min(N-1,Math.ceil((y+rad+1)*scale));
 for(let j=y0;j<=y1;j++)for(let i=x0;i<=x1;i++){
  const k=j*N+i;if(mask&&!mask[k])continue;
  const u=i/scale-1-x,v=j/scale-1-y, a=(c*u+q*v)/rx,b=(-q*u+c*v)/ry,z=a*a+b*b;if(z>7.3)continue;
  const w=Math.exp(-z),v0=field[k];
  if(mode==='smooth'){field[k]=v0*(1-amount*w);continue;}
  if(mode==='max'){field[k]=Math.max(v0,amount*w);continue;}
  field[k]=clamp(v0+amount*w,-.15,.15);
 }
}
export function incision(s,x,y,angle=0){if(!inside(x,y,.075))return false;
 // Push a little displaced material up on either side of each incision.
 const dx=-Math.sin(angle)*.029,dy=Math.cos(angle)*.029;
 stamp(s.user,x+dx,y+dy,.033,.014,angle,.014,'add',s.mask);
 stamp(s.user,x-dx,y-dy,.033,.014,angle,.014,'add',s.mask);
 stamp(s.user,x,y,.034,.020,angle,-.037,'add',s.mask);s.marks++;return true;
}
export function segment(s,a,b){const d=Math.hypot(b.x-a.x,b.y-a.y),angle=Math.atan2(b.y-a.y,b.x-a.x);const n=Math.max(1,Math.ceil(d/.019));let count=0;
 for(let j=1;j<=n;j++){const t=j/n;if(incision(s,a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,angle))count++;}return count;
}
function field(s,x,y){const k=index(x,y);return s.user[k]+s.traces[k];}
function turn(a,b){return Math.atan2(Math.sin(b-a),Math.cos(b-a));}
export function tick(s,dt=DT){
 if(!(dt>0&&dt<=DT))throw Error('bounded step');s.time+=dt;
 for(const a of s.agents){
  const t=s.time,k=a.kind;
  // They have separate temperaments: the coil seeks hollows, the fan crosses
  // them, and the fork is repelled by abrupt depth. None needs a visitor.
  let sx=0,sy=0;const d=.045;
  sx=(field(s,a.x+d,a.y)-field(s,a.x-d,a.y))/(2*d);sy=(field(s,a.x,a.y+d)-field(s,a.x,a.y-d))/(2*d);
  let vx=Math.cos(a.a)*.55,vy=Math.sin(a.a)*.55;
  const response=[-1.6,.22,1.45][k];vx+=sx*response;vy+=sy*response;
  vx+=.21*Math.cos(t*.29+k*2.8+a.y*5);vy+=.21*Math.sin(t*.24+k*1.9-a.x*4);
  // The lip turns them inward, and bodies do not collapse into a cluster.
  const r=Math.hypot(a.x,a.y);if(r>.52){const f=(r-.52)*6;vx-=a.x/r*f;vy-=a.y/r*f;}
  for(const other of s.agents){if(other===a)continue;const dx=a.x-other.x,dy=a.y-other.y,dist=Math.hypot(dx,dy);if(dist<.30&&dist>.001){const f=(.30-dist)*5;vx+=dx/dist*f;vy+=dy/dist*f;}}
  a.a+=clamp(turn(a.a,Math.atan2(vy,vx)),-dt*1.9,dt*1.9);
  // The same material gradient that steers a form also distends it.
  const pressure=clamp(Math.hypot(sx,sy)*.33,0,1);a.strain=(a.strain||0)+(pressure-(a.strain||0))*dt*2.2;
  const speed=[.074,.053,.086][k]*(.86+.14*Math.sin(t*1.1+a.phase));
  a.x+=Math.cos(a.a)*speed*dt;a.y+=Math.sin(a.a)*speed*dt;
  const rr=Math.hypot(a.x,a.y);if(rr>.66){a.x*=.66/rr;a.y*=.66/rr;}
  // The trace is a physical part of the next terrain decision. The fan smooths
  // incisions locally; coil deposits; fork makes a pair of fine dragged cuts.
  if(k===0)stamp(s.traces,a.x,a.y,.030,.020,a.a,.00085,'add',s.mask);
  if(k===1){stamp(s.user,a.x,a.y,.041,.033,a.a,.013,'smooth',s.mask);stamp(s.traces,a.x,a.y,.033,.020,a.a,-.00055,'add',s.mask);}
  if(k===2){for(const sign of [-1,1])stamp(s.traces,a.x-Math.sin(a.a)*.025*sign,a.y+Math.cos(a.a)*.025*sign,.032,.009,a.a,-.0006,'add',s.mask);}
 }
}
// Three distinct relief organisms composed of pressed ridges, not icons on top.
export function sculpt(s){
 s.live.fill(0);
 for(const a of s.agents){const {x,y,kind:k}=a, t=s.time, angle=a.a;
  const c=Math.cos(angle),q=Math.sin(angle),strain=a.strain||0,pulse=[1.20,1.28,1.38][k]*(1+.055*Math.sin(t*2.2+a.phase));
  const put=(u,v,rx,ry,rot,h)=>stamp(s.live,x+(c*u-q*v)*pulse,y+(q*u+c*v)*pulse,rx*pulse,ry*pulse,angle+rot,h,'max',s.mask);
  if(k===0){ // a curled body: broad inner swell and one continuous raised ridge
   put(0,0,.103,.083,0,.047);
   for(let j=0;j<94;j++){const f=j/93,th=f*tau*(1.57+.13*Math.sin(t*.88+a.phase)-.17*strain)+.5,r=.012+(.116+.015*Math.sin(t*.88+a.phase)+.018*strain)*f;put(r*Math.cos(th),r*Math.sin(th)*.80,.020,.019,th,.064+.037*Math.sin(f*Math.PI));}
   const end=tau*(1.57+.13*Math.sin(t*.88+a.phase)-.17*strain)+.5;put(.139*Math.cos(end+.13),.106*Math.sin(end+.13),.035,.023,end+.8,.075);
  } else if(k===1){ // an opening fan, stalk and uneven radial ribs
   const opening=.88+.19*Math.sin(t*1.4+a.phase)-.24*strain;
   put(-.046,0,.101,.073,0,.047);put(-.090,0,.060,.024,0,.068);
   for(let j=0;j<7;j++){const th=(j-3)*.31*opening+.055*Math.sin(t*1.2+j*.7);for(let i=0;i<23;i++){const f=i/22,r=.022+f*(.15-.017*Math.abs(j-3));put(-.044+r*Math.cos(th),r*Math.sin(th),.019,.012,th,.045+.055*Math.sin(f*Math.PI*.86));}}
  } else { // two prongs, segmented spine; asymmetric root-like crawler
   put(.045,0,.079,.033,0,.083);put(.092,-.006,.045,.040,.1,.086);
   for(let j=0;j<11;j++){const f=j/10,u=.065-f*.18;const v=.011*Math.sin(f*5+t*2);put(u,v,.025,.036*(1-f*.4),.12,.098-f*.025);}
   for(const side of [-1,1])for(let j=0;j<12;j++){const f=j/11;put(-.052-.082*f,side*(.012+(.047-.019*strain+.012*Math.sin(t*1.4+side))*f)+.012*Math.sin(f*3+t*1.4),.023,.014,-side*.45,.064*(1-.46*f));}
  }
 }
 return s.live;
}
export function relief(s){sculpt(s);const out=new Float32Array(N*N);for(let i=0;i<out.length;i++)out[i]=s.mask[i]?s.base[i]+s.user[i]+s.traces[i]+s.live[i]:0;return out;}
