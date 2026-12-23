const assert=require('node:assert/strict'), fs=require('node:fs'),path=require('node:path');
const s=JSON.parse(fs.readFileSync(path.join(__dirname,'../assets/score.json')));
assert.equal(s.duration,46);assert.equal(s.windows.length,12);assert.equal(s.events.length,41);
let last=-1;let sides=[0,0];for(const e of s.events){assert(e.t>last&&e.t+3<s.duration);last=e.t;assert(e.m>=48&&e.m<=72&&e.v>0&&e.v<=1);assert(e.i>=0&&e.i<12);assert.equal(e.i<6?0:1,e.side);sides[e.side]++}assert(sides.every(x=>x>10));
for(const w of s.windows)assert(w.x>0&&w.x<1&&w.y>0&&w.y<w.water&&w.water+.07<1);console.log('fixed score validated: '+s.events.length+' events; both sides present');
