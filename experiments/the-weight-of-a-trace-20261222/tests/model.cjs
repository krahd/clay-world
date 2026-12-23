const assert=require('node:assert/strict');const {create,rub,reset}=require('../src/model.js');
const m=create(180),n=m.n;const sum=a=>a.reduce((x,y)=>x+y,0);
const path=[];for(let j=0;j<9;j++)for(let i=0;i<40;i++)path.push([-.68+i*.034,-.4+j*.10]);
const check=()=>{assert(Math.abs(sum(m.clay)+sum(m.paper)-m.initial)<1e-7);assert(Math.abs(sum(m.paper)-m.transferred)<1e-7);for(let j=0;j<n;j++)for(let i=0;i<n;i++){const k=j*n+i,p=j*n+n-1-i;assert(m.clay[k]>=0&&m.clay[k]<=m.original[k]);assert(Math.abs(m.original[k]-m.clay[k]-m.paper[p])<1e-9);if(m.mask[k]===0)assert.equal(m.clay[k],0);}};
assert.equal(rub(m,9,9),0);assert.equal(rub(m,NaN,0),0);assert.equal(rub(m,0,0,0),0);assert.equal(m.transferred,0);
for(const p of path)rub(m,...p);check();const first=m.transferred;assert(first>m.initial*.1);const a=Array.from(m.paper);
reset(m);check();assert.equal(m.transferred,0);for(const p of path)rub(m,...p);assert.deepEqual(Array.from(m.paper),a);check();
for(let i=0;i<400;i++)rub(m,-.22,.08,1.5);check();assert(m.transferred>first);const peak=m.transferred;reset(m);check();assert.equal(sum(m.paper),0);assert.equal(sum(m.clay),m.initial);console.log(JSON.stringify({cells:n*n,matched_rubs:path.length,firstTransferred:first/m.initial,afterRepeatedRubbing:peak/m.initial,localAndGlobalConservation:true,determinism:true,reset:true},null,2));
