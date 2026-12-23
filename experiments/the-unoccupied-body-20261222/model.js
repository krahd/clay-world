/* An invented choreography, not a crowd simulation. No external data. */
(function(root){
'use strict';
const W=1100,H=760,DURATION=96;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const ease=x=>{x=clamp(x);return x*x*(3-2*x)};
const mix=(a,b,t)=>a+(b-a)*t;
function rng(seed){return ()=>{seed=(Math.imul(1664525,seed)+1013904223)>>>0;return seed/4294967296}}
const tilt=1.46,ct=Math.cos(tilt),st=Math.sin(tilt);
function local(x,y){x-=W*.5;y-=H*.49;return [ct*x+st*y,-st*x+ct*y]}
function world(x,y){return [W*.5+ct*x-st*y,H*.49+st*x+ct*y]}
// Deliberately asymmetrical gap, not a drawn contour or an actual person.
function gap(x,y){const [a,b]=local(x,y);
 const capsule=(x1,y1,x2,y2,r1,r2)=>{const dx=x2-x1,dy=y2-y1,t=clamp(((a-x1)*dx+(b-y1)*dy)/(dx*dx+dy*dy));return Math.hypot(a-x1-t*dx,b-y1-t*dy)-mix(r1,r2,t)};
 return Math.min(Math.hypot(a+224,b+7)-40,
 capsule(-193,-7,-156,0,15,23),capsule(-146,0,-30,1,56,42),
 capsule(-133,-31,-78,-114,25,19),capsule(-78,-114,-4,-145,19,13),
 capsule(-133,31,-82,116,25,19),capsule(-82,116,-19,148,19,13),
 capsule(-29,-20,87,-55,35,28),capsule(87,-55,217,-76,28,19),
 capsule(-29,20,83,60,35,29),capsule(83,60,214,89,29,20));
}
function make(seed=3941){const r=rng(seed),people=[];
 const cols=31,rows=19,left=100,right=1000,top=83,bottom=677;
 for(let row=0;row<rows;row++){
  const y=mix(top,bottom,row/(rows-1)),rowDelay=row*.42+r()*1.4,rowExit=(rows-1-row)*.46+r()*1.4;const allowed=[];
  for(let x=left;x<=right;x++)if(gap(x,y)>=13)allowed.push(x);
  for(let col=0;col<cols;col++){
   const u=(col+.5)/cols,jx=(r()-.5)*3.5,jy=(r()-.5)*3.2;
   const sx=mix(left,right,u)+jx,sy=y+jy,x=allowed[Math.floor(u*(allowed.length-1))]+jx;
   const p={x,y:sy,sx,sy,delay:rowDelay,exit:rowExit,phase:r()*6.28,speed:.8+r()*.5,size:.88+r()*.28,shade:r(),shape:Math.floor(r()*12),row,col,curve:(r()-.5)*3};
   people.push(p);
  }
 }
 return people;
}
function pose(p,t){
 const arrive=ease((t-7-p.delay)/26),restore=ease((t-58-p.exit)/26),k=arrive*(1-restore);
 const x=mix(p.sx,p.x,k),y=p.y+Math.sin(k*Math.PI)*p.curve;
 const walk=Math.sin(arrive*Math.PI)+Math.sin(restore*Math.PI);
 const angle=Math.sin(p.phase)*.08+(p.x-p.sx>0?1:-1)*Math.min(.32,Math.abs(p.x-p.sx)/85)*Math.sin(k*Math.PI)*(.85+.15*Math.sin(t*p.speed+p.phase));
 return {x:x+Math.sin(t*.9*p.speed+p.phase)*.27*walk,y:y+Math.cos(t*p.speed+p.phase)*.32*walk,angle,walk,alpha:1};
}
const api={W,H,DURATION,rng,clamp,ease,make,pose,gap};if(typeof module!=='undefined')module.exports=api;else root.Clay=api;
})(typeof globalThis==='undefined'?this:globalThis);
