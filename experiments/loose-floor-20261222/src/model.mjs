// One continuous cutaway room; no score, sequence, unlock or resource economy.
export const X=3.55,Z=2.05,STEP=1/120, LIMIT=0.95;
export const ANCHORS=[-2.35,0,2.35];
export const NAMES=['Dog','Flower','Monster'];
const clamp=(x,a,b)=>Math.min(b,Math.max(a,x));
export function height(land,x,z){
 const rim=.30*((x/X)**6+(z/Z)**6);
 return rim+land.reduce((y,a,i)=>y+a*Math.exp(-((x-ANCHORS[i])**2/1.40+(z-.1)**2/2.9)),0);
}
export function slope(land,x,z){
 let dx=1.8*x**5/X**6,dz=1.8*z**5/Z**6;
 for(let i=0;i<3;i++){const a=land[i]*Math.exp(-((x-ANCHORS[i])**2/1.40+(z-.1)**2/2.9));dx-=2*(x-ANCHORS[i])*a/1.40;dz-=2*(z-.1)*a/2.9;}
 return [dx,dz];
}
export const zone=x=>x< -1.175?0:x>1.175?2:1;
export function initial(){return {land:[-.15,.25,-.15],history:[],ball:{x:.02,z:.7,vx:-.65,vz:0},friends:ANCHORS.map((x,i)=>({x,z:-.95,home:x,pose:0,cool:0,dir:i===2?-1:1})),time:0,events:[],heard:[],lastFriend:-1,trail:[[.02,.7]],prints:[]};}
function newPhrase(s){s.heard=[];s.lastFriend=-1;s.trail=[[s.ball.x,s.ball.z]];s.prints=[];}
export function change(s,i,value,remember=true){if(!Number.isInteger(i)||i<0||i>2||!Number.isFinite(value))return false;value=clamp(value,-LIMIT,LIMIT);if(Math.abs(value-s.land[i])<1e-8)return false;if(remember){s.history.push([...s.land]);if(s.history.length>24)s.history.shift();newPhrase(s);}s.land[i]=value;return true;}
export function undo(s){if(!s.history.length)return false;s.land=s.history.pop();newPhrase(s);return true;}
export function roll(s){const b=s.ball;b.vx=b.x>=0?-3.35:3.35;b.vz=-.65*b.z;newPhrase(s);}
function towards(v,t,max){return v+clamp(t-v,-max,max);}
function bound(b){for(const [p,v,lim] of [['x','vx',X-.26],['z','vz',Z-.26]]){if(Math.abs(b[p])>lim){b[p]=Math.sign(b[p])*lim;b[v]=-Math.sign(b[p])*Math.abs(b[v])*.64;}}}
export function tick(s,dt=STEP){
 if(!(dt>0&&dt<=STEP))throw Error('fixed bounded step required');
 const b=s.ball;s.events=[];s.time+=dt;
 const [dx,dz]=slope(s.land,b.x,b.z), drag=Math.exp(-1.15*dt);
 b.vx=(b.vx-3.5*dx*dt)*drag;b.vz=(b.vz-3.5*dz*dt)*drag;
 const speed=Math.hypot(b.vx,b.vz);if(speed>4){b.vx*=4/speed;b.vz*=4/speed;}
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
  if(a.cool===0&&!s.heard.includes(i)&&Math.hypot(b.x-a.x,b.z-a.z)<.86){
   a.pose=1;a.cool=.75;s.events.push(i);s.heard.push(i);s.prints.push({kind:i,x:b.x,z:b.z});
   if(i===0){b.vx=3.35;b.vz=-.62*b.z;}
   if(i===1){ // The flower lifts and redirects, towards whichever side slopes down.
    const l=height(s.land,b.x-.75,b.z),r=height(s.land,b.x+.75,b.z);
    b.vx=(s.lastFriend===0?1:s.lastFriend===2?-1:l<r?-1:1)*3.15;b.vz=-.62*b.z;
   }
   if(i===2){b.vx=-3.35;b.vz=-.62*b.z;}s.lastFriend=i;
  }
 }
}
export function advance(s,seconds){const events=[];for(let i=0;i<Math.round(seconds/STEP);i++){tick(s);events.push(...s.events);}return events;}
export function description(s){const z=zone(s.ball.x);return `Pearl near ${NAMES[z]}. ${s.land.map((v,i)=>`${NAMES[i]}: ${v>.22?'hill':v<-.22?'hollow':'low clay'}`).join('; ')}.`;}

// Expose the same finite material marks to quiet play, screen readers and the flat view.
// Describe only what occurred, in encounter order: no score or missing-character list.
const IMPRESSIONS=['Dog’s pawprint','Flower’s blossom','Monster’s grooves'];
export function impressionDescription(s){return s.prints.length?`Impressions: ${s.prints.map(p=>IMPRESSIONS[p.kind]).join('; ')}.`:'No impressions yet.';}
