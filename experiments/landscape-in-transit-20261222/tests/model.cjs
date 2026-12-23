const assert=require('node:assert/strict');const M=require('../model.js');
const total=146731.44457686527, span=total*M.fraction;
let prev=M.state(0,total);
for(let k=0;k<=94000;k++){
 const t=k/1000,s=M.state(t,total);assert(s.head>=prev.head&&s.tail>=prev.tail);assert(s.head>=s.tail&&s.head<=total&&s.tail>=0);assert(s.head-s.tail<=span+1e-9);
 if(s.head<total&&s.tail>0)assert(Math.abs(s.head-s.tail-span)<1e-9);
 prev=s;
}
assert.deepEqual(M.state(0,total),{head:0,tail:0,ended:false});assert.deepEqual(M.state(M.duration,total),{head:total,tail:total,ended:true});
assert.equal(M.segment(10,20,9,0),null);assert.deepEqual(M.segment(10,20,16,12),[2,6]);assert.deepEqual(M.segment(10,20,30,0),[0,10]);assert.equal(M.segment(10,20,30,21),null);
console.log('94001 sampled states, monotonic endpoints, constant interior arc length, clipping and endpoints PASS');
