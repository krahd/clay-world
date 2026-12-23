const assert=require('node:assert/strict'),m=require('../src/model.js');
const {create,stamp,sample,stroke,point,tick,DT,U,V}=m;
let a=create(),b=create(true);for(const s of [a,b]){let p={u:.96,v:.38},q={u:.04,v:.64};stamp(s,p.u,p.v);stroke(s,p,q);}
assert.deepEqual(a.marks,b.marks);assert(sample(a,.46,.38)===0);assert(sample(b,.46,.38)>.019);assert(sample(b,.96,.38)<-.02);let positive=0,negative=0;for(let i=0;i<b.field.length;i++){positive+=b.field[i]>.014;negative+=b.field[i]<-.014;}assert(positive>50&&negative>50);console.log({marks:b.marks,positive,negative});
for(let i=0;i<540;i++)tick(b,DT);assert(Math.abs(b.phase-.5)<1e-10);let q=point(b,320,112+410*.5);assert(Math.abs(q.u-.5)<1e-10);assert(sample(b,q.u,q.v)>.015);
// Overdraw both sides: cancellation is not linear after bounded clay deformation.
const c=create(true);for(let i=0;i<50;i++)stamp(c,.1,.5);const before=sample(c,.1,.5);for(let i=0;i<50;i++)stamp(c,.6,.5);const after=sample(c,.1,.5);console.log({opposingTraceBefore:before,opposingTraceAfter:after});assert(after>before);assert(c.field.every(x=>Number.isFinite(x)&&x>=-.106&&x<=.036));console.log('cast seam, half-turn, direct/remote reciprocal trace and opposing overdraw pass');
