'use strict';
const L=196, W=82, WALLS=[[0,0,900,30],[0,630,900,30],[0,30,30,600],[870,30,30,600],[430,30,40,227],[430,403,40,227]];
const start=()=>({x:230,y:330,a:Math.PI/2});
const end=(s,k)=>[s.x+k*L/2*Math.cos(s.a),s.y+k*L/2*Math.sin(s.a)];
function legal(s){
 const c=Math.cos(s.a),d=Math.sin(s.a),axes=[[1,0],[0,1],[c,d],[-d,c]];
 for(const [x,y,w,h] of WALLS){
  const dx=x+w/2-s.x,dy=y+h/2-s.y;
  if(axes.every(([u,v])=>Math.abs(dx*u+dy*v)<L/2*Math.abs(u*c+v*d)+W/2*Math.abs(-u*d+v*c)+w/2*Math.abs(u)+h/2*Math.abs(v)-1e-7))return false;
 }
 return true;
}
function pull(s,k,tx,ty,onStep){
 if(![-1,1].includes(k)||!Number.isFinite(tx)||!Number.isFinite(ty))return s;
 // Bounded continuous movement. One end is pulled; the other is a temporary pivot.
 const p=end(s,k),dist=Math.hypot(tx-p[0],ty-p[1]);if(dist<.00001)return s;
 const n=Math.min(500,Math.ceil(dist/2));const dx=(tx-p[0])/n,dy=(ty-p[1])/n;
 let t=s;
 for(let i=0;i<n;i++){
  const m=end(t,k),q=end(t,-k),vx=m[0]+dx-q[0],vy=m[1]+dy-q[1];
  if(Math.hypot(vx,vy)<.00001)continue;
  let a=Math.atan2(k*vy,k*vx),c=Math.cos(a)*k,d=Math.sin(a)*k;
  const candidate={x:m[0]+dx-c*L/2,y:m[1]+dy-d*L/2,a};
  // Reject penetration, but permit rotation about the stationary end or translation along a wall.
  const pivot={x:q[0]+c*L/2,y:q[1]+d*L/2,a};
  const choices=[candidate,pivot,{...t,x:t.x+dx},{...t,y:t.y+dy}];
  // A rotation is subdivided above; no teleporting through a wall.
  const next=choices.find(legal)||t;
  if(next!==t && onStep)onStep(next);
  t=next;
 }
 return t;
}
if(typeof module!=='undefined')module.exports={L,W,WALLS,start,end,legal,pull};
