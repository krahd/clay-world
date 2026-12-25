// A small ensemble, not a flock optimiser. Each folded form has its own rhythm.
(function(root){
function create(){return {t:0,offer:null,forms:Array.from({length:11},(_,i)=>({id:i,x: .12+.76*((i*7%11)/10),y:.17+.66*((i*4%11)/10),vx:0,vy:0,angle:i*.77,phase:i*2.399963,scale:.73+((i*3)%7)*.08,colour:i%5}))};}
function offer(s,x,y){s.offer={x:Math.max(.04,Math.min(.96,x)),y:Math.max(.04,Math.min(.96,y)),age:0};}
function step(s,dt=1/60){s.t+=dt;if(s.offer){s.offer.age+=dt;if(s.offer.age>7)s.offer=null;}
const prev=s.forms.map(f=>({...f}));
for(const f of s.forms){const a=prev[f.id],t=s.t,p=f.phase;let ax=.12*Math.sin(t*.39+p)+.07*Math.cos(t*.83-p),ay=.11*Math.cos(t*.33+p*1.3);ax+=(.5-a.x)*.23;ay+=(.5-a.y)*.24;
for(const b of prev){if(b.id===a.id)continue;const dx=a.x-b.x,dy=a.y-b.y,d=Math.hypot(dx,dy);if(d<.14&&d>1e-8){const k=.68*(.14-d)/.14;ax+=k*dx/d;ay+=k*dy/d;}}
if(s.offer){const dx=s.offer.x-a.x,dy=s.offer.y-a.y,d=Math.hypot(dx,dy),weight=Math.sin(Math.PI*Math.min(1,s.offer.age/.55)/2)*Math.exp(-s.offer.age/2.5),sign=f.id%4===0?-.55:1;ax+=sign*weight*.65*dx/(.15+d);ay+=sign*weight*.65*dy/(.15+d);}
// Soft boundary plus a final exact safety clamp.
ax+=Math.max(0,.12-a.x)*9-Math.max(0,a.x-.88)*9;ay+=Math.max(0,.13-a.y)*9-Math.max(0,a.y-.87)*9;
f.vx=(a.vx+ax*dt)*Math.exp(-2.5*dt);f.vy=(a.vy+ay*dt)*Math.exp(-2.5*dt);f.x=Math.max(.05,Math.min(.95,a.x+f.vx*dt));f.y=Math.max(.07,Math.min(.93,a.y+f.vy*dt));if(Math.hypot(f.vx,f.vy)>.008){let delta=Math.atan2(f.vy,f.vx)-f.angle;delta=Math.atan2(Math.sin(delta),Math.cos(delta));f.angle+=delta*Math.min(1,dt*2);}}
return s;}
const api={create,step,offer};if(typeof module!=='undefined')module.exports=api;else root.Wind=api;
})(globalThis);
