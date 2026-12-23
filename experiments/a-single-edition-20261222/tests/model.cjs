const assert=require('node:assert/strict');const {create,press,reset}=require('../src/model.js');
const sum=a=>a.reduce((s,v)=>s+v,0);const m=create(180),n=create(180);let counts=[];
for(const [x,y,t] of [[-.35,-.42,-.28],[.28,.13,.75],[.52,-.35,1.8],[-.25,.5,2.5],[.99,.99,0]]){
 const before=sum(m.clay),p=sum(m.paper);const removed=press(m,x,y,t);assert(removed>0);assert(Math.abs(before-sum(m.clay)-removed)<1e-6);assert(Math.abs(sum(m.paper)-p-removed)<1e-6);assert.equal(press(n,x,y,t),removed);counts.push(removed/m.initial);assert(Math.abs(sum(m.clay)+sum(m.paper)-m.initial)<1e-6);
}
assert.deepEqual(m.clay,n.clay);assert.deepEqual(m.paper,n.paper);assert.equal(press(m,NaN,0,0),0);assert.equal(press(m,1.1,0,0),0);reset(m);assert.deepEqual(m.clay,m.original);assert.equal(sum(m.paper),0);
// At the upper-right paper edge only the overlapping source portion is lost.
const edge=create(180),middle=create(180);assert(press(edge,1,1,0)<press(middle,0,0,0));
// Each angle maps a different print, with equal total mass for fully covered contact except local tooth.
const a=create(180),b=create(180);press(a,0,0,0);press(b,0,0,Math.PI/2);assert.notDeepEqual(a.paper,b.paper);
console.log(JSON.stringify({fractions:counts,total:counts.reduce((a,b)=>a+b),edge:edge.transferred/middle.transferred,deterministic:true,conservation:true}));
