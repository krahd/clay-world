const assert=require('node:assert/strict'), M=require('../model.js');
assert.deepEqual(M.at(0).body,M.at(0).shadow);assert.deepEqual(M.at(44).body,M.at(44).shadow);assert.notDeepEqual(M.at(0).body,M.at(44).body);
assert.equal(M.at(27).shadow.a,0);assert.ok(Math.abs(M.at(27).body.a)>.05);
for(let i=0;i<=440;i++){let s=M.at(i/10);for(let p of [s.body,s.shadow])assert.ok(Math.abs(Math.hypot(p.x-M.pivot.x,p.y-M.pivot.y)-M.length)<1e-8);assert.deepEqual(M.at(i/10,true).body,M.at(i/10,true).shadow)}
assert.ok(M.shadowTime(27)<27);assert.ok(M.at(44).shadow.a===0);console.log('441 states; coherent comparator, fixed suspension length, anticipatory rest, aligned distinct endpoints PASS');
