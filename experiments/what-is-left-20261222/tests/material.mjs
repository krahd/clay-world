import assert from 'node:assert/strict';
import {create,tick,incision,segment,relief,DT,N} from '../src/model.mjs';
const mass=s=>s.nodes.reduce((a,p)=>a+p.m,0);
function run(seed,wet){const s=create(seed),history=[],n=s.nodes.length;let last=mass(s),previous=new Set();assert.equal(s.broken,0);
 for(let i=1;i<=2100;i++){
  if(wet&&[120,360,600].includes(i)){const before=mass(s);let a={x:-.48,y:-.36};for(let j=1;j<30;j++){const t=j/29,b={x:-.48+.92*t,y:-.36+.66*t+.26*Math.sin(t*Math.PI)};segment(s,a,b);a=b;}assert(mass(s)>before);last=mass(s);}
  tick(s);const m=mass(s);assert(m<=last+1e-8,`moisture increased without water at ${i}`);last=m;
  if(i%150===0){for(const k of previous)assert(s.edges[k].broken);previous=new Set(s.brokenEdges);assert.equal(previous.size,s.broken);assert(s.nodes.every(p=>Number.isFinite(p.px)&&Number.isFinite(p.py)&&p.m>=0&&p.m<=1));history.push({time:i*DT,wet:m/n,broken:s.broken});}
 }
 assert(s.broken>100);assert(last/n<1e-5);const final=new Set(s.brokenEdges),old=s.broken;assert(incision(s,0,0));for(let j=0;j<60;j++)tick(s);assert(s.broken>=old);for(const i of final)assert(s.edges[i].broken);
 const h=relief(s);assert.equal(h.length,N*N);assert(h.every(Number.isFinite));assert(s.gap.every(v=>v>=0&&v<=1));assert(s.wet.every(v=>v>=0&&v<=1.00001));return {history,final};
}
const output=[];for(const seed of [42719,7341,21869]){const idle=run(seed,false),water=run(seed,true),difference=[...idle.final].filter(i=>!water.final.has(i)).length+[...water.final].filter(i=>!idle.final.has(i)).length;assert(difference>50);output.push({seed,changedBonds:difference,idle:idle.history,water:water.history});}
const a=create(),b=create();for(let i=0;i<600;i++){tick(a);tick(b);}assert.deepEqual(a.brokenEdges,b.brokenEdges);assert.deepEqual(a.nodes.map(p=>[p.m,p.px,p.py]),b.nodes.map(p=>[p.m,p.px,p.py]));assert.throws(()=>tick(a,DT*2));assert.equal(incision(a,2,2),false);
console.log(JSON.stringify({runs:output,deterministic:true,irreversible:true,finite:true},null,2));
