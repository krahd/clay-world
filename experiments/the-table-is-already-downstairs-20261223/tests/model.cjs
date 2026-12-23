const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');
const s=JSON.parse(fs.readFileSync(path.join(__dirname,'../score.json'),'utf8'));
assert.equal(s.movements.length,4);const rows=s.movements.flat();assert.equal(rows.length,34);
for(const m of s.movements){assert.ok(m.length>=8);for(const [i,[who,t,wait]] of m.entries()){assert.ok(['a','b'].includes(who));assert.ok(t.length>0);assert.ok([0,1,2].includes(wait));}}
assert.equal(new Set(rows.map(r=>r[1])).size,rows.length);console.log('34 unique utterances; four parts; speakers and pauses valid');
