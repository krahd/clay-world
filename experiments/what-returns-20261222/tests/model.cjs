const assert=require('node:assert/strict'),M=require('../model.js');
let n=[];assert(M.add(n,50,0));assert(!M.add(n,53,.05));assert(M.add(n,53,.6));assert(M.add(n,60,1.7));assert(M.add(n,57,3.95));assert(!M.add(n,50,4.2));assert(!M.add(n,52,4.1));const r=M.reply(n);assert.deepEqual(r.map(x=>x.pitch),[67,64,71,74]);assert(Math.abs(r[0].t-5.8)<1e-9);for(let i=1;i<r.length;i++){assert(Math.abs((r[i].t-r[i-1].t)-(n[n.length-i].t-n[n.length-i-1].t)*M.stretch)<1e-9);}
assert.deepEqual(M.reply([]),[]);let many=[];for(let i=0;i<8;i++)assert(M.add(many,50,.2*i));assert(!M.add(many,50,2));assert.equal(M.reply(many).length,8);
for(let sr of [44100,48000])for(let p of M.tones)for(let side of [0,1]){const a=M.sound(side?124-p:p,side,sr);assert(a.length>sr);assert(a.every(Number.isFinite));assert(Math.max(...a.slice(0,10000).map(Math.abs))<.25);assert(Math.abs(a[0])<1e-8);assert(Math.abs(a.at(-1))<.0002);}
// Worst-case bound: eight simultaneous voices, all maxima aligned.
assert(M.maxNotes*.13*(1+.32+.18+.11)*M.masterGain<.93);
assert(M.capture+1.45<M.capture+M.gap);
console.log('Headroom: analytical upper bound < 0.93; capture and response do not overlap.');
console.log('Model: temporal retrograde, interval inversion, note bounds, capture bounds, finite envelopes verified at 44.1/48 kHz.');
