'use strict';
const assert=require('node:assert/strict'),m=require('../model.js');
const a=m.make();assert.equal(a.length,589);assert.deepEqual(a,m.make());
let min=Infinity,ming=Infinity,maxReturn=0,maxShift=0;
for(let j=0;j<=384;j++){
 const t=j/4,ps=a.map(p=>m.pose(p,t));
 for(let i=0;i<ps.length;i++){
  const q=ps[i];assert(Number.isFinite(q.x)&&Number.isFinite(q.y)&&Number.isFinite(q.angle));assert(q.x>0&&q.x<m.W&&q.y>0&&q.y<m.H);
  if(i&&a[i].row===a[i-1].row){const d=q.x-ps[i-1].x;min=Math.min(min,d);assert(d>15,'Row ordering and centre clearance');}
  if(t===48){ming=Math.min(ming,m.gap(q.x,q.y));maxShift=Math.max(maxShift,Math.abs(q.x-a[i].sx));}
  if(t===96){const b=m.pose(a[i],0);maxReturn=Math.max(maxReturn,Math.abs(b.x-q.x),Math.abs(b.y-q.y),Math.abs(b.angle-q.angle));}
 }
}
assert(ming>10);assert(maxShift>100);assert(maxReturn<1e-9);
console.log(JSON.stringify({figures:a.length,states:385,minRowCentreClearance:min,minimumGapAtHold:ming,maxDisplacement:maxShift,maxReturnError:maxReturn},null,2));
