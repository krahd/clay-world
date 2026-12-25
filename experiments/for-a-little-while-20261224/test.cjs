const assert=require('node:assert/strict');const {offset,DURATION}=require('./film.js');
assert.equal(DURATION,52);assert.equal(offset(0),-1000);assert.equal(offset(18),-12);assert.equal(offset(32),12);assert.equal(offset(52),1360);
let prev=offset(0);for(let i=1;i<=5200;i++){const a=offset(i/100);assert(Number.isFinite(a)&&a>=prev-1e-8);prev=a}
for(const t of [18,32])assert(Math.abs(offset(t+.001)-offset(t-.001))<.01);
for(let t=18;t<=32;t+=.1)assert(Math.abs(offset(t))<=12.01);
console.log('5200 samples: monotonic displacement, continuous matching interval, duration and endpoints verified');
