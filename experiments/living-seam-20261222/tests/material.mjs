import assert from 'node:assert/strict';
import {create,segment,tick,relief,inside,DT} from '../src/model.mjs';
const s=create(),control=create(),replay=create();
const line=[{x:-.45,y:.2},{x:.5,y:-.15}];
segment(s,...line);segment(replay,...line);
const depth=s=>s.user.reduce((a,b)=>a+Math.max(0,-b),0);
const initial=depth(s),results=[];
assert(initial>0);assert(depth(control)===0);
for(let i=1;i<=9000;i++){
 for(const a of [s,control,replay])tick(a,DT);
 if([90,300,900,1800,5400,9000].includes(i)){
  const ratio=depth(s)/initial,delta=Math.hypot(s.thread.x-control.thread.x,s.thread.y-control.thread.y);
  results.push({seconds:i/30,remainingIncisionDepthSum:ratio,headDisplacementAgainstIdle:delta,wakeAbsoluteHeightSum:s.traces.reduce((a,b)=>a+Math.abs(b),0)});
  assert(s.thread.path.every(p=>inside(p.x,p.y,.1)));assert(s.thread.path.length<=102);assert(relief(s).every(Number.isFinite));
 }
}
assert(results[1].remainingIncisionDepthSum<.5);assert(results[1].headDisplacementAgainstIdle>.2);assert(results.at(-1).remainingIncisionDepthSum<.1);
assert.deepEqual(s.user,replay.user);assert.deepEqual(s.traces,replay.traces);assert.deepEqual(s.thread,replay.thread);
assert.equal(depth(control),0);assert(s.traces.some(x=>x>0)&&s.traces.some(x=>x<0));
assert.throws(()=>tick(s,1));
console.log(JSON.stringify(results,null,2));
