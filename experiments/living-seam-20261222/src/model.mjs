// A relief made jointly by a visitor and three moving forms.
export const N=448, R=.902, DT=1/30;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const tau=Math.PI*2;
export const index=(x,y)=>Math.round(clamp((y+1)*.5*(N-1),0,N-1))*N+Math.round(clamp((x+1)*.5*(N-1),0,N-1));
export function radius(t){return R+.023*Math.sin(3*t+.3)+.016*Math.cos(5*t-1)+.006*Math.sin(11*t);}
export function inside(x,y,margin=0){return Math.hypot(x,y)<radius(Math.atan2(y,x))-margin;}
function rng(seed){return()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};}
export function create(seed=7351){
 const random=rng(seed),len=N*N;
 const s={seed,time:0,base:new Float32Array(len),grain:new Float32Array(len),mask:new Uint8Array(len),edge:new Float32Array(len),user:new Float32Array(len),traces:new Float32Array(len),live:new Float32Array(len),marks:0,thread:{x:-.35,y:.17,a:-.7,travel:0,path:[],load:0}, dust:new Float32Array(len)};
 for(let j=0;j<N;j++)for(let i=0;i<N;i++){
  const x=i*2/(N-1)-1,y=j*2/(N-1)-1,k=j*N+i,t=Math.atan2(y,x),r=Math.hypot(x,y),rr=radius(t),d=rr-r;
  if(d<=0)continue;s.mask[k]=1;s.edge[k]=Math.min(1,d/(2.2/(N-1)));
  const fine=(random()-.5), med=.53*Math.sin(x*59+y*31+3.1*Math.sin(y*13))+.47*Math.sin(x*39-y*51+2.9*Math.sin(x*17)), broad=.53*Math.sin(x*11+y*7+2*Math.sin(y*5))+.47*Math.cos(y*13-x*7+2*Math.sin(x*4));
  s.grain[k]=fine*.48+med*.18+broad*.34;
  // Soft rounded lip, thrown rings, slightly irregular hand-worked floor.
  const lip=.063*Math.exp(-(((d-.047)/.035)**2)), bevel=.035*Math.min(1,d/.019);
  const ring=.00028*Math.sin((r+.012*Math.sin(t*5)+.006*Math.sin(t*9))*225)*(.18+.82*Math.exp(-(((r-.75)/.15)**2)));
  s.base[k]=bevel+.035*r*r+lip+ring+.00055*med+.0048*broad+.00065*fine;
 }
 for(let i=100;i>=0;i--){const d=i*.005,th=s.thread.a-d*3.5,x=s.thread.x-d*Math.cos(th),y=s.thread.y-d*Math.sin(th),dx=Math.cos(th)+d*3.5*Math.sin(th),dy=Math.sin(th)-d*3.5*Math.cos(th);s.thread.path.push({x,y,a:Math.atan2(dy,dx)});}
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
 stamp(s.user,x+dx,y+dy,.033,.014,angle,.009,'add',s.mask);
 stamp(s.user,x-dx,y-dy,.033,.014,angle,.009,'add',s.mask);
 stamp(s.user,x,y,.034,.020,angle,-.027,'add',s.mask);s.marks++;return true;
}
export function segment(s,a,b){const d=Math.hypot(b.x-a.x,b.y-a.y),angle=Math.atan2(b.y-a.y,b.x-a.x);const n=Math.max(1,Math.ceil(d/.019));let count=0;
 for(let j=1;j<=n;j++){const t=j/n;if(incision(s,a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,angle))count++;}return count;
}
// One continuous travelling fold, not an animal icon. Incisions steer the head.
const turn=(a,b)=>Math.atan2(Math.sin(b-a),Math.cos(b-a));
function sample(s,x,y){return s.user[index(x,y)];}
// Move signed relief toward a flat surface inside a small elliptical area.
// Return the removed signed height sum; no claim of physical mass conservation.
function mend(s,x,y,angle,rate){
 const scale=(N-1)/2,c=Math.cos(angle),q=Math.sin(angle),rad=.083;
 let removed=0;
 for(let j=Math.max(0,Math.floor((y-rad+1)*scale));j<=Math.min(N-1,Math.ceil((y+rad+1)*scale));j++)for(let i=Math.max(0,Math.floor((x-rad+1)*scale));i<=Math.min(N-1,Math.ceil((x+rad+1)*scale));i++){
  const k=j*N+i;if(!s.mask[k])continue;const u=i/scale-1-x,v=j/scale-1-y,z=((c*u+q*v)/.047)**2+((-q*u+c*v)/.026)**2;if(z>7)continue;
  const change=s.user[k]*rate*Math.exp(-z);s.user[k]-=change;removed+=change;
 }
 return removed;
}
export function tick(s,dt=DT){
 if(!(dt>0&&dt<=DT))throw Error('bounded step');s.time+=dt;
 const a=s.thread,t=s.time;
 // Search a forward fan for actual grooves, not for stored gesture coordinates.
 let vx=Math.cos(a.a)*.65+.31*Math.cos(t*.19+a.y*5),vy=Math.sin(a.a)*.65+.31*Math.sin(t*.23-a.x*4);
 let strongest=0,target=null;
 for(let j=0;j<17;j++)for(const d of [.08,.16,.25,.34]){
   const th=a.a+(j-8)*Math.PI/9,x=a.x+d*Math.cos(th),y=a.y+d*Math.sin(th);
   if(!inside(x,y,.15))continue;const strength=Math.max(0,-sample(s,x,y)-.008)*(1-d*.9);
   if(strength>strongest){strongest=strength;target={x,y};}
 }
 if(target){const attraction=Math.min(2.8,strongest*38),dx=target.x-a.x,dy=target.y-a.y,r=Math.hypot(dx,dy);vx+=attraction*dx/r;vy+=attraction*dy/r;}
 const r=Math.hypot(a.x,a.y);if(r>.52){const force=(r-.52)*10;vx-=a.x/r*force;vy-=a.y/r*force;}
 a.a+=clamp(turn(a.a,Math.atan2(vy,vx)),-dt*2.5,dt*2.5);
 const speed=.106*(.82+.18*Math.sin(t*2.3));a.x+=Math.cos(a.a)*speed*dt;a.y+=Math.sin(a.a)*speed*dt;
 const rr=Math.hypot(a.x,a.y);if(rr>.72){a.x*=.72/rr;a.y*=.72/rr;}
 a.travel+=speed*dt;
 // Resample by travelled distance: the body bends continuously through its past,
 // regardless of simulation frame rate or the angle of the next decision.
 if(a.travel>=.0045){a.path.push({x:a.x,y:a.y,a:a.a});a.travel=0;if(a.path.length>102)a.path.shift();}
 const removed=mend(s,a.x,a.y,a.a,dt*3.2);
 a.load=clamp(a.load+(-removed*.006-a.load*.8)*dt,0,.5);
 const tail=a.path[0];
 // Where the travelling fold passes, a subdued raised seam and paired
 // depressions remain. They settle slowly instead of accumulating without bound.
 const strength=.0015+Math.min(.003,Math.abs(removed)*.0004);
 stamp(s.traces,tail.x,tail.y,.030,.014,tail.a,strength,'add',s.mask);
 for(const sign of [-1,1])stamp(s.traces,tail.x-Math.sin(tail.a)*.023*sign,tail.y+Math.cos(tail.a)*.023*sign,.029,.009,tail.a,-strength*.45,'add',s.mask);
 if(Math.floor(t*10)!==Math.floor((t-dt)*10)){for(let i=0;i<s.traces.length;i++)s.traces[i]*=.996;}
}
export function sculpt(s){
 s.live.fill(0);const a=s.thread,pts=[...a.path,{x:a.x,y:a.y,a:a.a}];
 // A travelling crest whose changing curvature and phase are carried in one
 // continuous body. The crest and its recessed flanks share one surface.
 for(let i=0;i<pts.length;i++){
  const p=pts[i],f=i/(pts.length-1),envelope=Math.sin(Math.PI*f)**.65;
  const pulse=.78+.22*Math.sin(f*23-s.time*3.6),width=.012+.030*envelope*(.84+.16*Math.sin(f*9-s.time*1.5));
  stamp(s.live,p.x,p.y,.022,width,p.a,.008+(.098+.04*a.load)*envelope*pulse,'max',s.mask);
 }
 // Recessed flanks, computed separately so max blending cannot erase a trough.
 s.dust.fill(0);
 for(let i=1;i<pts.length-1;i+=2){const p=pts[i],f=i/(pts.length-1),e=Math.sin(Math.PI*f)**.75;
  const width=.020+.031*e;for(const sign of [-1,1])stamp(s.dust,p.x-Math.sin(p.a)*width*sign,p.y+Math.cos(p.a)*width*sign,.020,.012,p.a,.021*e,'max',s.mask);
 }
 for(let i=0;i<s.live.length;i++)s.live[i]-=s.dust[i];
 // The fold is a single surface; smooth the scallops at sampled path joins.
 for(let y=0;y<N;y++)for(let x=2;x<N-2;x++){const k=y*N+x;s.dust[k]=(s.live[k-2]+4*s.live[k-1]+6*s.live[k]+4*s.live[k+1]+s.live[k+2])/16;}
 for(let y=2;y<N-2;y++)for(let x=2;x<N-2;x++){const k=y*N+x;s.live[k]=(s.dust[k-2*N]+4*s.dust[k-N]+6*s.dust[k]+4*s.dust[k+N]+s.dust[k+2*N])/16;}
 return s.live;
}
export function relief(s){sculpt(s);const out=new Float32Array(N*N);for(let i=0;i<out.length;i++)out[i]=s.mask[i]?s.base[i]+s.user[i]+s.traces[i]+s.live[i]:0;return out;}
