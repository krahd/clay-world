(function(root){
'use strict';
const W=640,H=400,N=72,PERIOD=36;
function create(w=W,h=H){return {w,h,clock:0,lag:new Float32Array(w*h)};}
function advance(s,dt,contacts=[]){
 if(!Number.isFinite(dt)||dt<0||dt>0.25)throw Error('invalid step');
 s.clock=(s.clock+dt)%PERIOD;
 // Each point remembers its own elapsed time. No data about people is retained.
 for(const c of contacts){
  const r=.20*s.h,cx=c.x*s.w,cy=c.y*s.h;
  for(let y=Math.max(0,Math.floor(cy-r));y<=Math.min(s.h-1,Math.ceil(cy+r));y++)for(let x=Math.max(0,Math.floor(cx-r));x<=Math.min(s.w-1,Math.ceil(cx+r));x++){
   const d=Math.hypot(x+.5-cx,y+.5-cy)/r;if(d>=1)continue;
   const t=Math.max(0,Math.min(1,(d-.55)/.45)),weight=1-t*t*(3-2*t);
   const i=y*s.w+x;s.lag[i]=(s.lag[i]+dt*weight)%PERIOD;
  }
 }
}
function phase(s,i){return ((s.clock-s.lag[i]+PERIOD)%PERIOD)*N/PERIOD;}
function composite(s,frames,out){
 for(let i=0;i<s.lag.length;i++){
  const p=phase(s,i),j=Math.floor(p),f=p-j,k=4*i,a=frames[j],b=frames[(j+1)%N];
  out[k]=a[k]+(b[k]-a[k])*f;out[k+1]=a[k+1]+(b[k+1]-a[k+1])*f;out[k+2]=a[k+2]+(b[k+2]-a[k+2])*f;out[k+3]=255;
 }
}
const api={W,H,N,PERIOD,create,advance,phase,composite};if(typeof module!=='undefined')module.exports=api;else root.Present=api;
})(globalThis);
