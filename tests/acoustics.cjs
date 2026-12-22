const assert=require('node:assert/strict'),make=require('../src/simulation.cjs');
const step=(w,n,roam=false)=>{for(let i=0;i<n;i++)w.step(1/60,roam)};
// Controlled acoustic fixture, isolated from autonomous motion.
const w=make(2026);for(let i=0;i<5;i++){const p=w.pieces[i];p.x=-3+i*1.4;p.z=0;p.y=p.r;}
assert(w.strike(0));const root=w.strikes.at(-1).serial;step(w,180);const hits=w.strikes.filter(h=>h.root===root);
assert(hits.length>=3);assert.equal(new Set(hits.map(h=>h.piece)).size,hits.length);assert(hits.every(h=>h.hop===0||h.energy<hits[0].energy));assert(hits.slice(1).every(h=>h.time>hits[0].time));assert.equal(w.acousticWaves.length,0);
console.log('acoustic chain',hits.map(h=>({piece:h.piece,hop:h.hop,at:h.time,energy:h.energy})));
const split=make(3);split.pieces[0].x=0;split.pieces[0].z=0;split.pieces[1].x=1.5;split.pieces[1].z=0;split.strike(0);const r=split.strikes.at(-1).serial;split.pieces[1].x=5;step(split,60);assert(!split.strikes.some(h=>h.root===r&&h.piece===1));
// Build an actual arrangement with existing player controls, then replay.
for(let seed=1;seed<=8;seed++){
 const w=make(seed);w.possess(0);
 const move=(x,z,tolerance=.5)=>{let a=w.agents[0];for(let i=0;i<1500&&Math.hypot(x-a.x,z-a.z)>tolerance;i++){const dx=x-a.x,dz=z-a.z,n=Math.hypot(dx,dz);w.drive(dx/n,dz/n);step(w,1,true);}w.drive(0,0);return Math.hypot(x-a.x,z-a.z)};
 move(w.pieces[0].x,w.pieces[0].z,1.4);assert(w.grip());const held=w.pieces.find(p=>p.holder===0);assert(held);
 const near=w.pieces.find(p=>p.id!==held.id&&p.id===4)||w.pieces[1];
 move(near.x-.8,near.z,1.0);w.grip();step(w,90,true);
 const serial=w.strikes.at(-1)?.serial??0;assert(w.strike(held.id));step(w,60,true);
 const snap=w.snapshot(),replay=make(seed);replay.restore(snap);assert.deepEqual(replay.pieces,w.pieces);assert.deepEqual(replay.strikes,w.strikes);assert.deepEqual(replay.acousticWaves,w.acousticWaves);
 assert(w.strikes.some(h=>h.serial>serial&&h.root!==h.serial),'actual player arrangement did not produce echo');
 assert(w.acousticWaves.length<=8);assert(w.acousticWaves.every(q=>q.pending.length<=4));
}
console.log('8 player arrangement/replay scenarios passed');
const stress=make(909);for(let i=0;i<5;i++){let a=i*2*Math.PI/5,p=stress.pieces[i];p.x=Math.cos(a)*.6;p.z=Math.sin(a)*.6;}
for(let t=0;t<3600;t++){if(t%3===0)for(let i=0;i<5;i++)stress.strike(i);stress.step(1/60,false);assert(stress.acousticWaves.length<=8);assert(stress.acousticWaves.every(w=>w.pending.length<=4));assert(stress.strikes.length<=48);assert(stress.strikes.every(h=>Number.isFinite(h.energy)&&h.energy>0));}
step(stress,120);assert.equal(stress.acousticWaves.length,0);console.log('3,600-tick dense strike stress passed');
