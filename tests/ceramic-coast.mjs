/** Closed native r170 coastline; no changes to the playable collision plane. */
import fs from 'node:fs';import assert from 'node:assert/strict';
const root=new URL('../',import.meta.url),read=p=>fs.readFileSync(new URL(p,root),'utf8');
const vendor=['vendor/three/three.module.min-00.txt','vendor/three/three.module.min-01.txt'].map(read).join('');
const T=await import('data:text/javascript;base64,'+Buffer.from(vendor).toString('base64'));
const bundle=read('browser-results/bundle.mjs'),start=bundle.indexOf('// Ceramic coast: closed'),end=bundle.indexOf('// End ceramic coast.',start);assert.ok(start>=0&&end>start);
const {coastRadius,coastGeometry,coastPoint}=new Function('T',bundle.slice(start,end)+';return {coastRadius,coastGeometry,coastPoint}')(T);
const g=coastGeometry(),p=g.attributes.position,idx=g.index,mesh=new T.Mesh(g,new T.MeshBasicMaterial());mesh.updateMatrixWorld();assert.equal(T.REVISION,'170');assert.ok([...p.array,...g.attributes.normal.array,...g.attributes.color.array].every(Number.isFinite));assert.equal(g.attributes.color.count,p.count);assert.equal(g.attributes.uv.count,p.count);
const edges=new Map(),a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),d=new T.Vector3(),ray=new T.Raycaster();let minArea=Infinity,volume=0,minRadius=Infinity,maxRadius=0;
for(let i=0;i<idx.count;i+=3){const ids=[idx.getX(i),idx.getX(i+1),idx.getX(i+2)];a.fromBufferAttribute(p,ids[0]);b.fromBufferAttribute(p,ids[1]);c.fromBufferAttribute(p,ids[2]);volume+=a.dot(d.crossVectors(b,c))/6;minArea=Math.min(minArea,d.subVectors(b,a).cross(c.clone().sub(a)).length()/2);for(let j=0;j<3;j++){const u=ids[j],v=ids[(j+1)%3],key=[Math.min(u,v),Math.max(u,v)].join(':');const e=edges.get(key)||[0,0];e[0]++;e[1]+=u<v?1:-1;edges.set(key,e);}}
assert.ok(minArea>1e-6&&volume>50);assert.ok([...edges.values()].every(([count,orientation])=>count===2&&orientation===0));assert.equal(p.count-edges.size+idx.count/3,2);
for(let j=0;j<720;j++){const t=j*Math.PI/360,r=coastRadius(t);minRadius=Math.min(minRadius,r);maxRadius=Math.max(maxRadius,r);assert.ok(r>8.25&&r<9.2);const [x,z]=coastPoint(11*Math.cos(t),11*Math.sin(t),1);assert.ok(Math.abs(Math.hypot(x,z)-(r-1))<1e-8);for(const r of [0,4,7.65]){ray.set(new T.Vector3(r*Math.cos(t),2,r*Math.sin(t)),new T.Vector3(0,-1,0));const hit=ray.intersectObject(mesh)[0];assert.ok(hit&&Math.abs(hit.point.y)<1e-6);}}
assert.ok(g.boundingBox.min.y>=-.53&&g.boundingBox.max.y===0);console.log(JSON.stringify({vertices:p.count,triangles:idx.count/3,closedEdges:edges.size,minArea,volume,minRadius,maxRadius,groundRayChecks:2160},null,2));
