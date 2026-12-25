import fs from 'node:fs';import vm from 'node:vm';import assert from 'node:assert/strict';
const c=vm.createContext({});vm.runInContext(fs.readFileSync(new URL('../model.js',import.meta.url),'utf8')+`
 globalThis.evidence={N,A,B,voxels,shadow};`,c);const {N,A,B,voxels,shadow}=c.evidence;
assert(voxels.length>1000);for(const [angle,mask] of [[0,A],[Math.PI/2,B]]){let rows=shadow(angle);for(let y=0;y<N;y++)for(let x=0;x<N;x++){let q=x+.5-N/2;assert.equal(rows[y].some(([a,b])=>q>=a&&q<=b),mask[y][x]);}}
for(let i=0;i<=90;i++){let r=shadow(i*Math.PI/180);for(let row of r)for(let [lo,hi] of row){assert(Number.isFinite(lo)&&Number.isFinite(hi)&&hi>lo);assert(lo>=-N&&hi<=N)}}
console.log(voxels.length,'voxels; exact 4608 endpoint silhouette cells; 91 finite intermediate projections');
const remaining=new Set(voxels.map(v=>v.join(','))),queue=[remaining.values().next().value];remaining.delete(queue[0]);for(let i=0;i<queue.length;i++){let a=queue[i].split(',').map(Number);for(let j=0;j<3;j++)for(let d of [-1,1]){let b=[...a];b[j]+=d;let k=b.join(',');if(remaining.delete(k))queue.push(k)}}assert.equal(remaining.size,0);console.log(queue.length,'face-connected voxels (not physical structural validation)');
