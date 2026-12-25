const assert=require('node:assert/strict'); const {W,H,DURATION,drops,dropAt,lampAt}=require('../model.js');
assert.equal(drops.length,484);assert.equal(DURATION,92);
assert.equal(lampAt(34),1);assert.equal(lampAt(36),0);
let retained=0;for(const d of drops){let prev=-Infinity,prevLight=1;for(let t=0;t<=DURATION;t+=.25){let p=dropAt(d,t);assert.ok(Number.isFinite(p.x+p.y+p.r+p.a+p.light));assert.ok(p.y>=prev-1e-10);prev=p.y;assert.ok(p.a>=0&&p.a<=1&&p.r>0);assert.ok(p.light>=0&&p.light<=prevLight+1e-10);prevLight=p.light;}assert.equal(dropAt(d,DURATION).a,0);assert.equal(dropAt(d,DURATION).light,0);let p=dropAt(d,48);if(p.a>0&&p.light>.5&&p.y<H)retained++;}
assert.ok(retained>0);assert.ok(drops.some(d=>{let p=dropAt(d,67);return p.a>0&&p.light>.5&&p.y<H}));
console.log('484 trajectories; bounded, monotone memory decay; dark room with retained lenses; empty final frame');
