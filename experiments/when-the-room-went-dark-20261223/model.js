/* The distant room and the water retain different times. No physical optics claim. */
const W=1100,H=760,DURATION=92;
function rng(seed){return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};}
const clamp=x=>Math.max(0,Math.min(1,x));
const smooth=x=>{const v=clamp(x);return v*v*(3-2*v);};
// A lamp is switched off. The water continues to carry an earlier image.
function lampAt(t){return 1-smooth((t-34)/1.5);}
const rand=rng(382716),drops=[];
for(let i=0;i<480;i++){
 const x=rand()*W,y=rand()*H,r=1.15+Math.pow(rand(),3.8)*11.8;
 const start=3+rand()*45,moving=rand()<.21+r/31;
 drops.push({x,y,r,start,moving,speed:6+r*4.5+rand()*21,phase:rand()*6.28,fade:32+rand()*33,delay:9+rand()*19,decay:3+rand()*8});
}
// Four isolated lenses. Their distinct trajectories carry the old illumination.
drops.push(
 {x:435,y:246,r:17,start:41,moving:true,speed:33,phase:.2,fade:68,delay:35,decay:8},
 {x:729,y:350,r:14,start:45,moving:true,speed:36,phase:4,fade:65,delay:25,decay:8},
 {x:553,y:179,r:21,start:53,moving:true,speed:23,phase:2.2,fade:84,delay:46,decay:7},
 {x:658,y:457,r:9,start:46,moving:true,speed:28,phase:1.3,fade:67,delay:31,decay:6}
);
function dropAt(d,t){
 const dt=Math.max(0,t-d.start),moving=d.moving&&dt>0;
 const y=d.y+(moving?d.speed*(dt-.75*(1-Math.exp(-dt/.75))):0);
 const x=d.x+(moving?Math.sin(d.phase+dt*.42)*3.2-Math.sin(d.phase)*3.2:0);
 const a=clamp(Math.min((d.fade-t)/8,(H+35-y)/35));
 const light=1-smooth((t-35.5-d.delay)/d.decay);
 return {x,y,r:d.r*(moving?1+.1*Math.sin(dt*2.3+d.phase):1),a,moving,dt,light};
}
if(typeof module!=='undefined')module.exports={W,H,DURATION,rng,drops,dropAt,lampAt};
