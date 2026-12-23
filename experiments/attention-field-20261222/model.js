(function(root){'use strict';
const W=960,H=740, N=16,M=12, TAU=Math.PI*2;
function rand(seed){return ()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)}
function create(){const r=rand(7129),p=[];for(let j=0;j<M;j++)for(let i=0;i<N;i++){const x=72+i*53+(j%2)*22+(r()-.5)*9,y=70+j*54+(r()-.5)*9;p.push({x,y,a:(r()-.5)*TAU,shade:r(),size:.88+r()*.24,n:[]})}for(let i=0;i<p.length;i++)for(let j=0;j<p.length;j++)if(i!==j&&Math.hypot(p[i].x-p[j].x,p[i].y-p[j].y)<70)p[i].n.push(j);return p}
function step(p,source,dt,coupling=1){const a=p.map(q=>q.a);for(let i=0;i<p.length;i++){const q=p[i];let f=0;for(const j of q.n)f+=Math.sin(a[j]-a[i]);f=coupling*1.5*f/Math.max(1,q.n.length);if(source){const dx=source.x-q.x,dy=source.y-q.y,d=Math.hypot(dx,dy);if(d>2&&d<110)f+=4*(1-d/110)*Math.sin(Math.atan2(dy,dx)-a[i]);}q.a+=dt*f}return p}
const api={W,H,N,M,create,step};if(typeof module!=='undefined')module.exports=api;else root.Attention=api})(typeof globalThis==='undefined'?this:globalThis);
