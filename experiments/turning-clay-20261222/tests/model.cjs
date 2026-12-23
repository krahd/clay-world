const assert=require('node:assert/strict'),m=require('../src/model.js');
const {create,tick,stamp,sample,point,stroke,U,V,DT,TURN}=m;
let s=create();stamp(s,.999,.5);assert(sample(s,.001,.5)<-.02);assert(sample(s,.999,.5)<-.025);assert(!stamp(s,.1,0));assert.equal(s.marks,1);
let t=create();for(let i=0;i<1080;i++)tick(t,DT);assert(Math.min(t.phase,1-t.phase)<1e-10);assert.equal(t.marks,0);
let counts=[];for(const turning of [false,true]){let s=create(),prior=null;for(let i=0;i<180;i++){tick(s,DT,turning);let q=point(s,320,280);if(prior)stroke(s,prior,q);else stamp(s,q.u,q.v);prior=q;}let count=s.field.reduce((n,x)=>n+(x<-.015),0);counts.push(count);assert(s.field.every(x=>Number.isFinite(x)&&x>=-.106&&x<=.036));}assert(counts[1]>counts[0]*6);console.log({hold3sStill:counts[0],hold3sTurning:counts[1]});
for(let n=0;n<16;n++){let a=create(),b=create();for(let i=0;i<600;i++){for(let s of [a,b]){tick(s,DT,Boolean(n%2));if(i%4===0)stamp(s,(i*.003+n*.13)%1,.5+.35*Math.sin(i*.027));}}assert.deepEqual(a,b);}
let edge=create();assert(point(edge,320,320));assert.equal(point(edge,0,320),null);assert.equal(point(edge,320,0),null);assert(stroke(edge,{u:.99,v:.5},{u:.01,v:.5})<10);console.log('16 deterministic replay pairs, seam, bounds, inverse and hold controls passed');
