const assert=require('node:assert/strict'),{FRAME_COUNT,DURATION,frameAt,frameTime}=require('../model.js');
assert.equal(frameAt(0),0);assert.equal(frameAt(4),0);assert.equal(frameAt(58),143);assert.equal(frameAt(DURATION),143);
let seen=new Set(),last=0;for(let i=0;i<=68000;i++){const f=frameAt(i/1000);assert(f>=last);seen.add(f);last=f;}assert.equal(seen.size,FRAME_COUNT);
for(let i=1;i<FRAME_COUNT;i++){assert.equal(frameAt(frameTime(i)+.000001),i);assert.equal(frameAt(frameTime(i)-.000001),i-1);}
assert.throws(()=>frameAt(NaN));assert.throws(()=>frameTime(144));console.log('PASS 68,001 times; every one of 144 ordered states; boundaries and endpoint');
const {inscriptionEvent}=require('../model.js');let filled=new Set(),written=0,erased=0;
for(let i=1;i<144;i++){const e=inscriptionEvent(i);if(e.kind==='erase'){assert(filled.has(e.site));filled.delete(e.site);erased++;}else{assert(!filled.has(e.site));filled.add(e.site);written++;}assert(filled.size<=7);assert.equal(written-erased,filled.size);}
assert.equal(written,75);assert.equal(erased,68);assert.equal(filled.size,7);console.log('PASS 75 inscriptions, 68 erasures, seven occupied sites at endpoint');
