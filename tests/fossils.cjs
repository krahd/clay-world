const assert=require('node:assert/strict'),make=require('../src/simulation.cjs');
const step=(w,n,roam=false)=>{for(let i=0;i<n;i++)w.step(1/60,roam)};
const w=make(2026);for(let i=0;i<5;i++){const p=w.pieces[i];p.x=-3+i*1.4;p.z=0;p.y=p.r;}
assert(w.strike(0));step(w,180);assert(w.fossils.length>=2);
const f=w.fossils[0],frozen=JSON.stringify([f.a,f.b,f.tones]);
for(const p of w.pieces)p.z=4;
assert.equal(JSON.stringify([f.a,f.b,f.tones]),frozen);
const before=w.strikes.length;assert(w.revoice(f.id));assert.equal(w.strikes.length,before);assert.equal(w.voices.length,2);assert.deepEqual(w.voices.map(v=>v.tone),f.tones);assert(!w.revoice(f.id));
step(w,25);w.possess(3);assert(!w.revoice(f.id));w.possess(-1);assert(w.revoice(f.id));assert(!w.revoice(99999));assert.throws(()=>w.revoice(NaN));
for(let seed=1;seed<=8;seed++){
 const w=make(seed);w.possess(0);const move=(x,z,tolerance)=>{let a=w.agents[0];for(let i=0;i<1500&&Math.hypot(x-a.x,z-a.z)>tolerance;i++){const dx=x-a.x,dz=z-a.z,n=Math.hypot(dx,dz);w.drive(dx/n,dz/n);step(w,1,true)}w.drive(0,0)};
 move(w.pieces[0].x,w.pieces[0].z,1.4);assert(w.grip());const held=w.pieces.find(p=>p.holder===0),near=w.pieces.find(p=>p.id!==held.id&&p.id===4)||w.pieces[1];
 move(near.x-.8,near.z,1);w.grip();step(w,90,true);assert(w.strike(held.id));step(w,60,true);assert(w.fossils.length);w.possess(-1);assert(w.revoice(w.fossils[0].id));step(w,60,true);
 const replay=make(seed);replay.restore(w.snapshot());for(const k of ['pieces','strikes','fossils','voices','acousticWaves'])assert.deepEqual(replay[k],w[k]);
}
const stress=make(909);for(let cycle=0;cycle<160;cycle++){const a=cycle*.7,x=3.2*Math.cos(a),z=3.2*Math.sin(a);for(let i=0;i<5;i++){const p=stress.pieces[i];p.x=x+(i-2)*.9;p.z=z;p.y=p.r;p.vx=p.vy=p.vz=0;}for(let i=0;i<5;i++)stress.strike(i);step(stress,40);for(const f of stress.fossils.slice(-4))stress.revoice(f.id);assert(stress.fossils.length<=36&&stress.voices.length<=48);}
assert.equal(stress.fossils.length,36);assert.equal(stress.voices.length,48);assert(stress.fossils[0].id>1);
console.log('sound fossils: local causality, range, cooldown, eight real arrangement/replays, 6400-tick bounded-memory stress passed');
