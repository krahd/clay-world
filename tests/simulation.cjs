const assert=require('node:assert/strict'), make=require('../src/simulation.cjs');
for(let seed=2026;seed<2034;seed++){
 const w=make(seed);
 for(let i=0;i<36000;i++){
  if(i%6000===100)w.call(2,-2);
  if(i%9000===300)w.kick(1,1);
  w.step(1/60);
  for(const a of w.agents){assert(Number.isFinite(a.x+a.z+a.energy));assert(Math.abs(a.x)<=5.401&&Math.abs(a.z)<=5.101);assert(a.energy>=0&&a.energy<=1)}
 }
 const v=make(seed);v.restore(w.snapshot());
 assert.deepEqual(v.agents,w.agents);assert.deepEqual(v.collective,w.collective);assert.deepEqual(v.culture,w.culture);
 console.log(seed,w.collective.projects.filter(p=>p.status==='complete').length,w.metrics.greetings)
}
