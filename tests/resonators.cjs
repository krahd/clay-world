const assert=require('node:assert/strict'),make=require('../src/simulation.cjs');
const step=(w,n)=>{for(let t=0;t<n;t++)w.step(1/60)};
for(let seed=1;seed<=8;seed++){
 const w=make(seed);w.possess(0);let a=w.agents[0],p=w.pieces[0];
 // Approach using ordinary deterministic movement, not teleportation.
 for(let t=0;t<720&&Math.hypot(p.x-a.x,p.z-a.z)>a.r+.6;t++){const dx=p.x-a.x,dz=p.z-a.z,n=Math.hypot(dx,dz);w.drive(dx/n,dz/n);step(w,1)}
 w.drive(0,0);assert(w.grip(),'reachable piece');assert.equal(w.pieces.filter(q=>q.holder===0).length,1);p=w.pieces.find(q=>q.holder===0);
 step(w,1);assert(Math.hypot(p.x-a.x,p.z-a.z)<a.r+p.r);assert(w.toss());assert.equal(p.holder,-1);
 step(w,30);assert(p.y>p.r);step(w,600);
 for(const q of w.pieces){assert([q.x,q.y,q.z,q.vx,q.vy,q.vz,q.angle].every(Number.isFinite));assert(q.y>=q.r-1e-9);assert(Math.hypot(q.x,q.z)<=7.7)}
 assert(w.strike(4));assert(!w.strike(4));assert.throws(()=>w.strike(-1));assert(w.strikes.length<=48);
 w.possess(5);assert(!w.grip());assert(!w.toss());step(w,20);
 const snap=w.snapshot(),restored=make(seed);restored.restore(snap);
 assert.deepEqual(restored.pieces,w.pieces);assert.deepEqual(restored.strikes,w.strikes);assert.deepEqual(restored.agents,w.agents);assert.deepEqual(restored.collective,w.collective);
}
console.log('Eight resonator approach, carry, toss, impact, bounds and exact replay scenarios passed.');
