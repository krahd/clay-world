(function(root){'use strict';
const W=640,H=400,N=72,PERIOD=36;
function create(w=W,h=H){return {w,h,clock:0,offset:new Float64Array(w*h)};}
function patch(s,c){const r=.20*s.h,cx=c.x*s.w,cy=c.y*s.h,points=[];let sum=0;
for(let y=Math.max(0,Math.floor(cy-r));y<Math.min(s.h,Math.ceil(cy+r));y++)for(let x=Math.max(0,Math.floor(cx-r));x<Math.min(s.w,Math.ceil(cx+r));x++){
const d=Math.hypot(x+.5-cx,y+.5-cy)/r;if(d>=1)continue;const t=Math.max(0,(d-.55)/.45),a=1-t*t*(3-2*t);points.push([y*s.w+x,a]);sum+=a;}
return {points,sum};}
function advance(s,dt,transfer){if(!Number.isFinite(dt)||dt<0||dt>.25)throw Error('invalid step');s.clock=(s.clock+dt)%PERIOD;
if(!transfer)return;const {from,to}=transfer;if(Math.hypot((from.x-to.x)*s.w,(from.y-to.y)*s.h)<2)return;
const a=patch(s,from),b=patch(s,to);if(!a.sum||!b.sum)return;const amount=dt*Math.min(a.sum,b.sum);
for(const [i,w] of a.points)s.offset[i]-=amount*w/a.sum;
for(const [i,w] of b.points)s.offset[i]+=amount*w/b.sum;
}
function phase(s,i){return (((s.clock+s.offset[i])%PERIOD+PERIOD)%PERIOD)*N/PERIOD;}
function composite(s,frames,out){for(let i=0;i<s.offset.length;i++){const p=phase(s,i),j=Math.floor(p),f=p-j,k=i*4,a=frames[j],b=frames[(j+1)%N];for(let c=0;c<3;c++)out[k+c]=a[k+c]+(b[k+c]-a[k+c])*f;out[k+3]=255;}}
const api={W,H,N,PERIOD,create,advance,phase,composite};if(typeof module!=='undefined')module.exports=api;else root.Present=api;
})(globalThis);
