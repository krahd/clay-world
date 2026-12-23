const assert=require('node:assert/strict'),m=require('./model.js');
const run=(mode,sequence)=>{const s=m.create(mode),events=[];for(const [lamp,n] of sequence){s.target=lamp;for(let j=0;j<n;j++){events.push(...m.step(s));assert(Number.isFinite(s.lamp));}}return events;};
const journey=[[0,120],[-3.1,180],[-3.1,180],[0,120],[2.2,180],[2.2,180],[0,120],[-3.1,180]];
const events=run('shadow',journey);console.log(events);assert.deepEqual(events.map(e=>[e.i,e.j]),[[0,1],[1,2],[0,1]]);assert.deepEqual(events,run('shadow',journey));for(const mode of ['body','optical'])assert.equal(run(mode,journey).length,0);
assert.equal(m.lens([-20,2,1],[-19.5,2,1]),null);assert(m.lens([-5.4,2,1],[-5.7,2,1]));assert(m.lens([0,2,1],[2,2,1]));assert.equal(m.lens([0,2,1],[2.01,2,1]),null);
// Rapid transit should not trigger an encounter, and a prolonged hold should not retrigger it.
assert.equal(run('shadow',[[0,120],[-2.8,5],[0,120]]).length,0);assert.equal(run('shadow',[[-3.1,3600]]).length,1);
let ticks=0;for(let seed=1;seed<=12;seed++){let n=seed;const seq=Array.from({length:20},()=>{n=(Math.imul(n,1664525)+1013904223)>>>0;return [(n/2**32)*7-3.5,90];});const a=run('shadow',seq),b=run('shadow',seq);assert.deepEqual(a,b);ticks+=3600;for(const e of a)assert(e.where[0]>=m.wall.left&&e.where[0]<=m.wall.right);}
console.log(JSON.stringify({journeyEvents:events,seededPairedTicks:ticks,controls:['body','optical'],sustainedHold:'one event',shortTransit:'zero events'}));
const counts=[0,0,0],patterns={};for(let i=0;i<=140;i++){const s=m.create();s.lamp=-3.5+i*.05;const g=m.geometry(s);const key=m.pairs.map(([a,b],j)=>{const hit=!!m.contact(g.shadows[a],g.shadows[b]);counts[j]+=hit;return +hit;}).join('');patterns[key]=(patterns[key]||0)+1;}
assert.deepEqual(counts,[26,0,54]);assert.deepEqual(patterns,{'100':26,'000':61,'001':54});console.log(JSON.stringify({restPoseRailSamples:141,counts,patterns}));
