const assert=require('node:assert/strict'),Paper=require('../model.js');
let p=new Paper(50,50);p.line([10,10],[40,10]);p.line([40,10],[40,40]);p.line([40,40],[10,40]);assert.equal(p.detach().length,0);p.line([10,40],[10,10]);let q=p.detach();assert.equal(q.length,1);assert(q[0].length>600);assert.equal(p.cells[25*50+25],0);assert.equal(p.cells[2*50+25],1);assert.equal(p.detach().length,0);
p=new Paper(50,50);p.line([-1,20],[51,20]);q=p.detach();assert.equal(q.length,1);assert(q[0].length>1200);assert.equal(p.cells[0],1);assert.equal(p.cells[49*50+49],0);
p=new Paper(50,50);p.line([0,0],[50,0]);assert(p.cells.slice(0,50).every(x=>x===1));assert.equal(p.detach().length,1);
console.log('model: open cut retained, closure and transverse severance detach, held edge preserved');
