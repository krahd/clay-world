import assert from 'node:assert/strict';
import {create,segment,incision,tick,relief,DT,Q} from '../src/model.mjs';
const sum=a=>a.reduce((x,y)=>x+y,0);
const distance=(a,b)=>a.reduce((x,y,k)=>x+Math.abs(y-b[k]),0)/a.length;
function localDifference(a,b){let n=0,total=0;for(let k=0;k<a.length;k++){const x=(k%Q)*2/(Q-1)-1,y=Math.floor(k/Q)*2/(Q-1)-1;if(Math.hypot(x-.76,y)<.18){total+=Math.abs(a[k]-b[k]);n++;}}return total/n;}
function components(s){const seen=new Uint8Array(s.u.length);let groups=[];for(let i=0;i<seen.length;i++){if(seen[i]||s.u[i]<.5)continue;const stack=[i];seen[i]=1;let n=0;while(stack.length){const k=stack.pop();n++;for(const l of [k-1,k+1,k-Q,k+Q])if(l>=0&&l<seen.length&&!seen[l]&&s.u[l]>=.5){seen[l]=1;stack.push(l);}}if(n>=12)groups.push(n);}return groups.sort((a,b)=>b-a);}
const a=create(),b=create(),r=create(),edge=create(),records=[];
for(const s of [a,r])assert(segment(s,{x:-.55,y:-.3},{x:.56,y:.25})>20);
assert(incision(edge,.76,0,Math.PI/2));
assert(!incision(edge,1,0));const initialCut=sum(a.cut),edgeInitial=sum(edge.cut);assert(initialCut>0&&edgeInitial>0);
for(let i=1;i<=1800;i++){
 for(const s of [a,b,r,edge])tick(s,DT);
 if([30,90,150,300,600,900,1800].includes(i)){
  records.push({seconds:i/30,averageExcitationDifference:distance(a.u,b.u),peripheralDifference:distance(edge.u,b.u),peripheralLocalDifference:localDifference(edge.u,b.u),activeComponents:components(a),idleComponents:components(b),remainingCut:sum(a.cut)/initialCut,remainingPeripheralCut:sum(edge.cut)/edgeInitial,activeFraction:sum(a.u)/sum(a.qmask)});
  for(const s of [a,b,edge]){assert(s.u.every(v=>Number.isFinite(v)&&v>=0&&v<=1));assert(s.v.every(v=>Number.isFinite(v)&&v>=0&&v<=1));assert(relief(s).every(Number.isFinite));}
 }
}
console.log(JSON.stringify(records,null,2));assert.deepEqual(a.u,r.u);assert.deepEqual(a.v,r.v);assert.deepEqual(a.cut,r.cut);
assert(records.some(x=>x.averageExcitationDifference>.05));assert(records.some(x=>x.peripheralLocalDifference>.08));assert(records.at(-1).activeFraction>.02);assert(records.at(-1).remainingCut<.3);assert(records.at(-1).remainingPeripheralCut<.5);
assert.throws(()=>tick(a,1));
