import fs from 'node:fs';import vm from 'node:vm';import assert from 'node:assert/strict';
const src=fs.readFileSync(new URL('../template.html',import.meta.url),'utf8');
const code=src.slice(src.indexOf('function inverse('),src.indexOf('let out=[0,0]'));
const f=vm.runInNewContext('const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),smooth=x=>{x=clamp(x,0,1);return x*x*(3-2*x)};'+code+';inverse');
const map=(x,y,t)=>{let a=[];f(x,y,t,a);return a};let maxError=0,n=0;
for(let t of [0,5,14,27,42])for(let x=-.3;x<=.3;x+=.033)for(let y=-.4;y<=.4;y+=.037){const a=map(x,y,t),e=1e-6,b=map(x+e,y,t),c=map(x,y+e,t),d=map(x-e,y,t),g=map(x,y-e,t);const det=((b[0]-d[0])*(c[1]-g[1])-(b[1]-d[1])*(c[0]-g[0]))/(4*e*e);assert.ok(Number.isFinite(det));maxError=Math.max(maxError,Math.abs(det-1));if(!t)assert.ok(Math.hypot(a[0]-x,a[1]-y)<1e-12);n++}assert.ok(maxError<.003);console.log(JSON.stringify({samples:n,maxJacobianError:maxError}));
