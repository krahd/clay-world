const assert=require('node:assert/strict'),M=require('../model.js');
const s=M.create(100,80),c=40*100+50,far=0;
let p=M.phase(s,c);for(let i=0;i<60;i++)M.advance(s,.1,[{x:.505,y:.50625}]);assert(Math.abs(M.phase(s,c)-p)<1e-4||Math.abs(M.phase(s,c)-p-M.N)<1e-4);assert(Math.abs(M.phase(s,far)-12)<1e-5);
const delay=s.lag[c];for(let i=0;i<180;i++)M.advance(s,.1);assert.equal(s.lag[c],delay);assert(Math.abs(M.phase(s,c)-36)<1e-4);assert(Math.abs(M.phase(s,far)-48)<1e-4);
// Wrap and interpolation including last frame to first frame.
let q=M.create(1,1);q.clock=35.75;let out=new Uint8ClampedArray(4),frames=Array.from({length:72},(_,i)=>new Uint8Array([i,2*i,0,255]));M.composite(q,frames,out);assert.deepEqual([...out],[36,71,0,255]);
assert.throws(()=>M.advance(q,1));console.log('PASS local time retention, persistent delay, wrap interpolation');
