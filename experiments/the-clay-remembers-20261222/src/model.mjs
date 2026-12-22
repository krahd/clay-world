// One continuous cutaway room; no score, sequence, unlock or resource economy.
export const X=3.55,Z=2.05,STEP=1/120, LIMIT=0.95, MAX_PRINTS=6, MAX_SPEED=5.4;
export const ANCHORS=[-2.35,0,2.35];
export const NAMES=['Dog','Flower','Monster'];
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
// Contact leaves a soft depression in the actual surface. A repeated contact
// nearby renews that impression rather than excavating without bound.
const profiles=[[.24,.52,.40],[.22,.59,.59],[.27,.34,.68]];
function printField(prints,x,z){
 let y=0,dx=0,dz=0;
 for(const p of prints){const [d,rx,rz]=profiles[p.kind],u=x-p.x,v=z-p.z;
  const a=-d*Math.exp(-(u*u/(rx*rx)+v*v/(rz*rz)));
  y+=a;dx-=2*u*a/(rx*rx);dz-=2*v*a/(rz*rz);
 }// Saturate overlapping depressions smoothly; derivative stays consistent.
 const factor=Math.exp(y/.46);return [.46*(factor-1),dx*factor,dz*factor];
}
export function height(land,x,z,prints=[]){
 const rim=.30*((x/X)**6+(z/Z)**6);
 return rim+printField(prints,x,z)[0]+land.reduce((y,a,i)=>y+a*Math.exp(-((x-ANCHORS[i])**2/1.40+(z-.1)**2/2.9)),0);
}
export function slope(land,x,z,prints=[]){
 let [,dx,dz]=printField(prints,x,z);dx+=1.8*x**5/X**6;dz+=1.8*z**5/Z**6;
 for(let i=0;i<3;i++){const a=land[i]*Math.exp(-((x-ANCHORS[i])**2/1.40+(z-.1)**2/2.9));dx-=2*(x-ANCHORS[i])*a/1.40;dz-=2*(z-.1)*a/2.9;}
 return [dx,dz];
}
export const zone=x=>x< -1.175?0:x>1.175?2:1;
export function initial(){return {land:[-.15,.25,-.15],history:[],ball:{x:.02,z:.7,vx:-1.15,vz:0},friends:ANCHORS.map((x,i)=>({x,z:-.95,home:x,pose:0,cool:0,contact:false,dir:i===2?-1:1})),time:0,events:[],trail:[[.02,.7]],prints:[]};}
function impress(s,kind,x,z){
 // Six recent impressions at most. Same local impression is renewed, not stacked.
 s.prints=s.prints.filter(p=>p.kind!==kind||Math.hypot(p.x-x,p.z-z)>.42);
 s.prints.push({kind,x,z});if(s.prints.length>MAX_PRINTS)s.prints.shift();
}
export function change(s,i,value,remember=true){if(!Number.isInteger(i)||i<0||i>2||!Number.isFinite(value))return false;value=clamp(value,-LIMIT,LIMIT);if(Math.abs(value-s.land[i])<1e-8)return false;if(remember){s.history.push([...s.land]);if(s.history.length>24)s.history.shift();}s.land[i]=value;return true;}
export function undo(s){if(!s.history.length)return false;s.land=s.history.pop();return true;}
export function roll(s,direction=0){const b=s.ball;const d=direction===-1||direction===1?direction:b.x>=0?-1:1;b.vx=d*5.1;b.vz=-.45*b.z;}
function towards(v,t,max){return v+clamp(t-v,-max,max);}
function bound(b){for(const [p,v,lim] of [['x','vx',X-.26],['z','vz',Z-.26]]){if(Math.abs(b[p])>lim){b[p]=Math.sign(b[p])*lim;b[v]=-Math.sign(b[p])*Math.abs(b[v])*.64;}}}
export function tick(s,dt=STEP){
 if(!(dt>0&&dt<=STEP))throw Error('fixed bounded step required');
 const b=s.ball;s.events=[];s.time+=dt;
 const [dx,dz]=slope(s.land,b.x,b.z,s.prints), drag=Math.exp(-.86*dt);
 b.vx=(b.vx-3.5*dx*dt)*drag;b.vz=(b.vz-3.5*dz*dt)*drag;
 const speed=Math.hypot(b.vx,b.vz);if(speed>MAX_SPEED){b.vx*=MAX_SPEED/speed;b.vz*=MAX_SPEED/speed;}
 b.x+=b.vx*dt;b.z+=b.vz*dt;bound(b);
 const last=s.trail.at(-1);if(Math.hypot(b.x-last[0],b.z-last[1])>=.18){s.trail.push([b.x,b.z]);if(s.trail.length>128)s.trail.shift();}
 for(let i=0;i<3;i++){
  const a=s.friends[i];a.cool=Math.max(0,a.cool-dt);a.pose=Math.max(0,a.pose-dt*1.9);
  const nearby=Math.abs(b.x-a.home)<1.57;
  // Distinct local agency: Dog noses from behind; Flower perches and opens;
  // Monster reaches forward, then punts the pearl back into the room.
  const tx=nearby?clamp(b.x+(i===0?-.38:i===2?.35:0),a.home-.75,a.home+.75):a.home;
  const tz=nearby?clamp(b.z-.55,-1.05,1.0):-1.04;
  a.x=towards(a.x,tx,dt*[1.65,1.15,1.35][i]);a.z=towards(a.z,tz,dt*[1.45,.95,1.25][i]);
  a.dir=b.x>=a.x?1:-1;
  const distance=Math.hypot(b.x-a.x,b.z-a.z);
  // Re-arm through genuine separation, not a button or a shape edit.
  if(distance>1.16)a.contact=false;
  if(distance<.86&&!a.contact){
   a.contact=true;
   const incoming=Math.hypot(b.vx,b.vz);
   // A resting pearl may be approached but not repeatedly restarted by an actor.
   if(a.cool>0||incoming<.19)continue;
   a.pose=1;a.cool=.85;s.events.push(i);impress(s,i,b.x,b.z);
   // Social responses redirect a moving pearl, rather than injecting a fixed kick.
   // A dissipative send; no perpetual motor.
   const out=incoming*.87;
   let direction=i===0?1:i===2?-1:0;
   if(i===1){const l=height(s.land,b.x-.65,b.z,s.prints),r=height(s.land,b.x+.65,b.z,s.prints);direction=Math.abs(l-r)<.035?(b.vx<0?-1:1):l<r?-1:1;}
   b.vz=clamp(-.40*b.z,-out*.45,out*.45);b.vx=direction*Math.sqrt(Math.max(0,out*out-b.vz*b.vz));
  }
 }
}
export function advance(s,seconds){const events=[];for(let i=0;i<Math.round(seconds/STEP);i++){tick(s);events.push(...s.events);}return events;}
export function description(s){const z=zone(s.ball.x);return `Pearl near ${NAMES[z]}. ${s.land.map((v,i)=>`${NAMES[i]}: ${v>.22?'hill':v<-.22?'hollow':'low clay'}`).join('; ')}.`;}

// Expose the same finite material marks to quiet play, screen readers and the flat view.
// Describe only what occurred, in encounter order: no score or missing-character list.
const IMPRESSIONS=['Dog’s pawprint','Flower’s blossom','Monster’s grooves'];
export function impressionDescription(s){return s.prints.length?`Impressions: ${s.prints.map(p=>IMPRESSIONS[p.kind]).join('; ')}.`:'No impressions yet.';}
