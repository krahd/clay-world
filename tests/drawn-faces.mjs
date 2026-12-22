import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
const local=process.env.DRAWN_FACES_LOCAL;
const source=fs.readFileSync(local?'drawn-faces.js':'browser-results/bundle.mjs','utf8');
const snippet=source.match(/\/\/ BEGIN DRAWN FACES[\s\S]*?\/\/ END DRAWN FACES/)[0];
const T=await import(local?new URL('../three.mjs',import.meta.url):'data:text/javascript;base64,'+Buffer.concat(['vendor/three/three.module.min-00.txt','vendor/three/three.module.min-01.txt'].map(p=>fs.readFileSync(p))).toString('base64'));
const {drawnFaceSpecs,drawnRadius,drawnFacePoint,drawnFaceParts}=new Function('T',snippet+'\n;return {drawnFaceSpecs,drawnRadius,drawnFacePoint,drawnFaceParts}')(T);
assert.equal(T.REVISION,'170');
for(const [name,s] of Object.entries(drawnFaceSpecs)){
 const parts=drawnFaceParts(name),g=parts[0].geo,p=g.attributes.position,index=g.index.array,edges=new Map();let volume=0,minArea=Infinity;
 const a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3(),cross=new T.Vector3();
 for(let i=0;i<index.length;i+=3){const tri=[index[i],index[i+1],index[i+2]];a.fromBufferAttribute(p,tri[0]);b.fromBufferAttribute(p,tri[1]);c.fromBufferAttribute(p,tri[2]);volume+=a.dot(cross.crossVectors(b,c))/6;const area=cross.crossVectors(b.clone().sub(a),c.clone().sub(a)).length()/2;minArea=Math.min(minArea,area);for(let k=0;k<3;k++){const u=tri[k],v=tri[(k+1)%3],key=Math.min(u,v)+':'+Math.max(u,v);const e=edges.get(key)||[0,0];e[0]++;e[1]+=u<v?1:-1;edges.set(key,e)}}
 assert(volume>0&&minArea>1e-8);assert([...edges.values()].every(e=>e[0]===2&&e[1]===0));assert.equal(p.count-edges.size+index.length/3,2);
 const body=new T.Mesh(g,new T.MeshBasicMaterial());body.updateMatrixWorld(true);const ray=new T.Raycaster();let maxError=0;
 for(let i=0;i<36;i++){const a=i*Math.PI/18;for(const r of [0,.25,.5,.75,.92]){const radius=drawnRadius(s,a)*r,px=s.center[0]+Math.cos(a)*radius,py=s.center[1]-Math.sin(a)*radius,q=drawnFacePoint(s,px,py);ray.set(new T.Vector3(q.x,q.y,3),new T.Vector3(0,0,-1));const hit=ray.intersectObject(body,false)[0];assert(hit,'surface ray missed');maxError=Math.max(maxError,Math.abs(hit.point.z-q.z));}}
 assert(maxError<.018,'facial projection mismatch');assert.equal(parts.filter(x=>x.pupil).length,2);
 for(const part of parts){const v=part.geo.attributes.position;assert([...v.array].every(Number.isFinite));assert([...part.geo.attributes.normal.array].every(Number.isFinite));part.geo.computeBoundingBox();assert(part.geo.boundingBox.max.z<1.0&&part.geo.boundingBox.min.z>-.8);}
 const bone=new T.Bone(),skel=new T.Skeleton([bone]),skin=new T.SkinnedMesh(g,new T.MeshStandardMaterial());const ids=new Uint16Array(p.count*4),weights=new Float32Array(p.count*4);for(let i=0;i<p.count;i++)weights[i*4]=1;g.setAttribute('skinIndex',new T.BufferAttribute(ids,4));g.setAttribute('skinWeight',new T.BufferAttribute(weights,4));skin.add(bone);skin.updateMatrixWorld(true);skin.bind(skel);for(let pose=0;pose<24;pose++){bone.rotation.set(.2*Math.sin(pose),.25*Math.cos(pose),.12*Math.sin(pose*.7));skin.updateMatrixWorld(true);for(let i=0;i<p.count;i+=19){const q=new T.Vector3().fromBufferAttribute(p,i);skin.applyBoneTransform(i,q);assert(Number.isFinite(q.x+q.y+q.z));assert(Math.abs(q.length()-new T.Vector3().fromBufferAttribute(p,i).length())<1e-5)}}
 console.log(name,JSON.stringify({vertices:p.count,triangles:index.length/3,edges:edges.size,volume,minArea,maxProjectionError:maxError,facialParts:parts.length-1,poses:24}));
}
