const assert=require('node:assert/strict'); const {W,H,DURATION,drops,dropAt}=require('../model.js');
assert.equal(drops.length,521);assert.equal(DURATION,78);
for(const d of drops){let prev=-Infinity;for(let t=0;t<=DURATION;t+=.25){let p=dropAt(d,t);assert.ok(Number.isFinite(p.x+p.y+p.r+p.a));assert.ok(p.y>=prev-1e-10);prev=p.y;assert.ok(p.a>=0&&p.a<=1&&p.r>0);}assert.equal(dropAt(d,DURATION).a,0);}
assert.equal(drops.filter(d=>d.moving).length>100,true);console.log('521 trajectories, finite, monotonic vertical motion, final opacity zero');
