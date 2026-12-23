/* A wall becomes a second, social geography. Coordinates in clay-world units. */
(function(root){
'use strict';
const wall={z:5.6,left:-5.3,right:5.3,bottom:0,top:4.65};
const bodies=[
 {name:'Pip',x:-1.45,z:2.75,tone:196,color:'#b96a48',parts:[[-.28,.27,.25],[.27,.27,.25],[0,.70,.52],[-.36,1.12,.22],[.36,1.12,.22],[0,1.22,.42]],eyes:[[-.14,1.29],[.14,1.29]]},
 {name:'Spindle',x:.03,z:3.85,tone:293.66,color:'#668a81',parts:[[0,.29,.27],[0,.69,.35],[0,1.10,.40],[0,1.54,.36],[-.21,1.87,.17],[.21,1.87,.17]],eyes:[[-.13,1.60],[.13,1.60]]},
 {name:'Moth',x:1.38,z:2.15,tone:392,color:'#d3ac66',parts:[[-.35,.24,.22],[.35,.24,.22],[-.43,.75,.35],[.43,.75,.35],[0,.70,.42],[0,1.13,.35]],eyes:[[-.12,1.21],[.12,1.21]]}
];
const pairs=[[0,1],[0,2],[1,2]], H=.22, clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const inside=(x,y)=>x>=wall.left&&x<=wall.right&&y>=wall.bottom&&y<=wall.top;
const contains=(c,x,y)=>(x-c[0])**2+(y-c[1])**2<=c[2]**2+1e-9;
// Exact intersection of two closed discs and rectangular wall, using boundary intersections.
function lens(a,b){
 const [x,y,r]=a,[u,v,s]=b, dx=u-x,dy=v-y,d=Math.hypot(dx,dy);
 if(d>r+s+1e-9)return null;
 const cand=[[x,y],[u,v],[(x+u)/2,(y+v)/2]];
 if(d>1e-9&&d>=Math.abs(r-s)-1e-9){const h=(r*r-s*s+d*d)/(2*d),k=Math.sqrt(Math.max(0,r*r-h*h)); const mx=x+dx*h/d,my=y+dy*h/d; cand.push([mx,my],[mx-dy*k/d,my+dx*k/d],[mx+dy*k/d,my-dx*k/d]);}
 for(const e of [wall.left,wall.right]){for(const [cx,cy,cr] of [a,b]){const k=cr*cr-(e-cx)**2;if(k>=0){const t=Math.sqrt(k);cand.push([e,cy+t],[e,cy-t]);}}}
 for(const e of [wall.bottom,wall.top]){for(const [cx,cy,cr] of [a,b]){const k=cr*cr-(e-cy)**2;if(k>=0){const t=Math.sqrt(k);cand.push([cx+t,e],[cx-t,e]);}}}
 for(const e of [wall.left,wall.right])for(const f of [wall.bottom,wall.top])cand.push([e,f]);
 return cand.find(([x,y])=>inside(x,y)&&contains(a,x,y)&&contains(b,x,y))||null;
}
function pose(i,t,react,positions){const b={...bodies[i],...positions[i]},age=t-react.at,active=age>=0&&age<1.25;const wave=active?Math.sin(Math.PI*age/1.25)**2:0;
 const side=active?Math.sign(positions[react.other].x-b.x):0;
 // Deliberately visible clay bow; the projected silhouette uses the same pose.
 const a=b.parts.map(([x,y,r])=>[b.x+x+side*wave*.14*y,y*(1-wave*.075),r]);
 return {parts:a,lean:side*wave*.14,compress:1-wave*.075,wave};}
function shadow(i,parts,lamp,positions){const m=wall.z/positions[i].z;return parts.map(([x,y,r])=>[lamp+(x-lamp)*m,H+(y-H)*m,r*m]);}
function contact(a,b){for(let i=0;i<a.length;i++)for(let j=0;j<b.length;j++){const p=lens(a[i],b[j]);if(p)return p;}return null;}
function create(mode='shadow'){return {mode,t:0,lamp:0,target:0,react:bodies.map(()=>({at:-100,other:0})),pair:pairs.map(()=>({held:0,away:1,armed:true,last:-100})),positions:bodies.map(b=>({x:b.x,z:b.z,tx:b.x,tz:b.z})),events:[],total:0};}
function geometry(s){const poses=bodies.map((_,i)=>pose(i,s.t,s.react[i],s.positions));return {poses,shadows:poses.map((p,i)=>shadow(i,p.parts,s.lamp,s.positions))};}
// Each resident moves differently after a meeting. These are local response rules,
// not scripted third-character encounters. Movement occurs even with a fixed lamp.
function respond(s,i,j){const a=s.positions[i],b=s.positions[j],side=Math.sign(b.x-a.x)||1;
 const [dx,dz]=i===0?[side*.70,-.48]:i===1?[-side*1.26,.30]:[side*.45,.84];
 a.tx=clamp(a.x+dx,-2.5,2.5);a.tz=clamp(a.z+dz,1.7,4.35);
}
// A bystander wants to make its own shadow visible, not necessarily touch anyone.
// It seeks the wall's centre at a safe physical position. This is a distinct,
// testable rule; no lookup of future pair identity or synthetic contact.
function witness(s,i){const a=s.positions[i],g=geometry(s),visible=g.shadows[i].some(([x,y,r])=>x-r>=wall.left&&x+r<=wall.right&&y+r<=wall.top);
 if(visible)return;
 let best=null,score=Infinity;
 for(let z=2.1;z<=4.351;z+=.25)for(let x=-2.5;x<=2.501;x+=.25){
 if(s.positions.some((b,j)=>i!==j&&(Math.hypot(x-b.x,z-b.z)<1.28||Math.hypot(x-b.tx,z-b.tz)<1.28)))continue;
 const m=wall.z/z,sx=s.lamp+(x-s.lamp)*m,cost=Math.abs(sx)*.8+Math.hypot(x-a.x,z-a.z)*.45;
 if(cost<score){score=cost;best=[x,z];}}
 if(best){[a.tx,a.tz]=best;}}
function move(s,dt){for(let i=0;i<s.positions.length;i++){const a=s.positions[i];const dx=a.tx-a.x,dz=a.tz-a.z,d=Math.hypot(dx,dz);if(d<.001)continue;const k=Math.min(1,dt*.72/d,dt*2.4),x=a.x+dx*k,z=a.z+dz*k;
 if(s.positions.every((b,j)=>i===j||Math.hypot(x-b.x,z-b.z)>=1.12)){a.x=x;a.z=z;}else{a.tx=a.x;a.tz=a.z;}}}
function step(s,dt=1/60){s.t+=dt;s.lamp+=(clamp(s.target,-3.5,3.5)-s.lamp)*(1-Math.exp(-12*dt));if(s.mode==='agency'||s.mode==='witness')move(s,dt);const g=geometry(s),fired=[];
 pairs.forEach(([i,j],k)=>{const p=s.pair[k],where=contact(g.shadows[i],g.shadows[j]);const hit=(s.mode==='shadow'||s.mode==='agency'||s.mode==='witness')?!!where:s.mode==='body'?Math.hypot(bodies[i].x-bodies[j].x,bodies[i].z-bodies[j].z)<1.15:false;
 if(hit){p.held+=dt;p.away=0;if(p.armed&&p.held>=.28&&((s.mode!=='agency'&&s.mode!=='witness')||s.t-p.last>=4)){p.armed=false;p.last=s.t;const e={t:s.t,i,j,where:where||[0,0]};s.react[i]={at:s.t,other:j};s.react[j]={at:s.t+.16,other:i};s.events.push(e);s.total++;if(s.mode==='agency'||s.mode==='witness'){respond(s,i,j);respond(s,j,i);if(s.mode==='witness')witness(s,3-i-j);}if(s.events.length>64)s.events.shift();fired.push(e);}}
 else{p.held=0;p.away+=dt;if(p.away>=.30)p.armed=true;}});return fired;}
const api={wall,bodies,pairs,H,lens,contact,create,geometry,step,clamp};if(typeof module!=='undefined')module.exports=api;else root.Shadow=api;
})(globalThis);
