import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url),m=require('../model.js');
const start=m.segments(0),again=m.segments(0),end=m.segments(86);assert.deepEqual(start,again);assert.deepEqual(start,end);assert.notDeepEqual(start,m.segments(43));
let n=0;for(let t=0;t<=86;t+=1){const segments=m.segments(t);assert.equal(segments.length,start.length);let depth=-Infinity;for(const s of segments){assert.ok(s.z>=depth);depth=s.z;assert.ok(s.width>0);for(const p of [s.a,s.b]){assert.ok(Number.isFinite(p.x)&&Number.isFinite(p.y)&&Number.isFinite(p.z));assert.ok(p.x>10&&p.x<830&&p.y>10&&p.y<1040,JSON.stringify(p));n++}}}console.log(`${start.length} segments, ${n} finite in-frame projected endpoints over 87 one-second samples; deterministic; exact cycle closure`);
