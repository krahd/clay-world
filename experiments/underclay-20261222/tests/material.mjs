import assert from 'node:assert/strict';
import {create,segment,incision,tick,DT,relief,inside,N} from '../src/model.mjs';
import {colour} from '../src/visual.mjs';
const createMarked=()=>{const s=create();segment(s,{x:-.63,y:.10},{x:.64,y:.10});return s;};
const a=createMarked(),b=create(),c=createMarked();assert(a.marks>20);assert.equal(incision(a,1,1),false);
const sample=(s)=>s.agents.map(p=>[p.x,p.y,p.a,p.strain]);
for(let i=0;i<900;i++){tick(a);tick(b);tick(c);if(i%30===0)for(const s of [a,b,c])for(const p of s.agents)assert(inside(p.x,p.y,.20));}
assert.deepEqual(sample(a),sample(c));assert.deepEqual(a.traces,c.traces);assert.deepEqual(a.user,c.user);
const deltas=a.agents.map((p,i)=>Math.hypot(p.x-b.agents[i].x,p.y-b.agents[i].y));assert(deltas.every(d=>d>.15));
assert(a.traces.some(t=>t>.025));assert(a.traces.some(t=>t<-.025));assert(a.user.some(t=>t<-.025));
const h=relief(a),rgba=new Uint8ClampedArray(N*N*4);colour(a,h,rgba);
assert(h.every(Number.isFinite));assert.equal(rgba[3],0);assert(rgba.some((v,i)=>i%4===3&&v===255));
assert(incision(a,0,0));assert.throws(()=>tick(a,DT*2));
console.log(JSON.stringify({matchedControlEndpointDistances:deltas,simulationSeconds:30,deterministic:true,actualMaterialTraces:true,finite:true}));
