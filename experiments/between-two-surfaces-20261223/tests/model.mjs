import assert from 'node:assert/strict';import fs from 'node:fs';import vm from 'node:vm';
const ctx=vm.createContext({});vm.runInContext(fs.readFileSync(new URL('../model.js',import.meta.url),'utf8')+`
 globalThis.test={W,H,PAD,makePlate,render};`,ctx);const {W,H,PAD,makePlate,render}=ctx.test;
const a=makePlate(0),b=makePlate(1);assert.equal(a.length,(W+PAD*2)*H);assert.notDeepEqual(a,b);assert.deepEqual(a,makePlate(0));assert.deepEqual(b,makePlate(1));const fixed=render(a,b,0,'first');
for(const s of [-40,-15,-1,0,1,15,40]){assert.deepEqual(render(a,b,s,'first'),fixed);const f=render(a,b,s,'both'),g=render(a,b,s,'second');assert.equal(f.length,W*H*4);assert.notDeepEqual(f,g);assert.notDeepEqual(f,fixed);for(let i=3;i<f.length;i+=4)assert.equal(f[i],255);}
assert.notDeepEqual(render(a,b,-1),render(a,b,1));assert.deepEqual(render(a,b,0),render(a,b,0));assert.throws(()=>render(a,b,41));console.log('Seven displacements, fixed first plate, deterministic geometry and compositing, bounded shifts, opaque output passed');
