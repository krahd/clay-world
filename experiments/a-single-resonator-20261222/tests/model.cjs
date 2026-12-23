const assert=require('node:assert/strict'),V=require('../model.js'),score=require('../score.json');
const sr=24000,events=V.crossings(score,0,1);assert.equal(events.length,46);assert.deepEqual(V.crossings(score,1,0),events.slice().reverse());
for(const dir of [-1,1]){const start=.013,all=V.crossings(score,start,start+dir*3),parts=[];for(let j=0;j<300;j++)parts.push(...V.crossings(score,start+dir*j/100,start+dir*(j+1)/100));assert.deepEqual(parts,all)}
const bank=score.rings.map((ring,i)=>ring.events.map(([p])=>V.voice(ring,i,sr,p)));
let peaks=[],coefficients=[];
for(const e of events){const a=bank[e.i][e.j],b=V.voice(score.rings[e.i],e.i,sr,e.at);assert.deepEqual(a,b);assert.ok(a[0]===0);let peak=0;for(const x of a){assert.ok(Number.isFinite(x));peak=Math.max(peak,Math.abs(x))}assert.ok(peak>.05&&peak<1);peaks.push(peak);coefficients.push(V.excitation(score.rings[e.i],e.at))}
assert.equal(new Set(coefficients.map(x=>JSON.stringify(x))).size,46);assert.ok(coefficients.some(x=>x.some(y=>y<0)));assert.equal(V.weights(score,.08,0).reduce((a,b)=>a+b,0),0);
console.log(JSON.stringify({cuts:46,uniqueExcitations:46,sharedModes:V.modes.map(m=>m[0]),eventPeakRange:[Math.min(...peaks),Math.max(...peaks)],deterministic:true,reversible:true,chunkInvariant:true,centreSilent:true},null,2));
