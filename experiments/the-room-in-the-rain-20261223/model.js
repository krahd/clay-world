/* Deterministic, finite score: a glass surface after the rain has stopped. */
const W=1100,H=760,DURATION=78;
function rng(seed){return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};}
const rand=rng(382716), drops=[];
for(let i=0;i<520;i++){
  const x=rand()*W,y=rand()*H,r=1.1+Math.pow(rand(),3)*10.8;
  const start=5+rand()*54, moving=rand()<.19+r/29;
  drops.push({x,y,r,start,moving,speed:8+r*5+rand()*18,phase:rand()*6.28,fade:35+rand()*38});
}
// Deliberate, larger lenses: the final drop crosses the brightest region.
drops.push({x:601,y:80,r:29,start:54,moving:true,speed:30,phase:2,fade:78});
function dropAt(d,t){
  const dt=Math.max(0,t-d.start), moving=d.moving&&dt>0;
  const y=d.y+(moving?d.speed*(dt-.6*(1-Math.exp(-dt/.6))):0);
  const x=d.x+(moving?Math.sin(d.phase+dt*.48)*2.4-Math.sin(d.phase)*2.4:0);
  const a=Math.max(0,Math.min(1,(d.fade-t)/9,(H+30-y)/35));
  return {x,y,r:d.r*(moving?1+.12*Math.sin(dt*3+d.phase):1),a,moving,dt};
}
if(typeof module!=='undefined')module.exports={W,H,DURATION,rng,drops,dropAt};
