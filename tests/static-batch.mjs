/** Static scene equivalence test using the exact native Three.js build source. */
import fs from 'node:fs';import assert from 'node:assert/strict';
const root=new URL('../',import.meta.url),read=p=>fs.readFileSync(new URL(p,root),'utf8');
const T=await import('data:text/javascript;base64,'+Buffer.from(['vendor/three/three.module.min-00.txt','vendor/three/three.module.min-01.txt'].map(read).join('')).toString('base64'));
const source=read('browser-results/bundle.mjs'),start=source.indexOf('const palette={grass:'),end=source.indexOf('const staticBatch=batchStatic();',start);
assert.ok(start>=0&&end>start);
const scene=new T.Scene(),floor={material:{color:new T.Color()}},clayTexture=null;scene.background=new T.Color();
let seed=71;function random(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296;}
const check=`
const original=staticMeshes.slice();const groups=new Map();for(const mesh of original){mesh.updateMatrix();const key=[mesh.parent.uuid,mesh.geometry.uuid,mesh.material.uuid,mesh.castShadow,mesh.receiveShadow,mesh.renderOrder,mesh.layers.mask].join('|');if(!groups.has(key))groups.set(key,[]);groups.get(key).push({matrix:mesh.matrix.clone(),parent:mesh.parent,geometry:mesh.geometry,material:mesh.material,mesh});}
const stats=batchStatic();assert.ok(stats.removedDrawObjects>=300);assert.equal(staticMeshes.length,0);
let matched=0;for(const group of groups.values()){if(group.length<2)continue;const first=group[0],batch=first.parent.children.find(o=>o.isInstancedMesh&&o.geometry===first.geometry&&o.material===first.material&&o.count===group.length);assert.ok(batch);assert.equal(batch.castShadow,first.mesh.castShadow);assert.equal(batch.receiveShadow,first.mesh.receiveShadow);for(let i=0;i<group.length;i++){const m=new T.Matrix4();batch.getMatrixAt(i,m);assert.ok(m.elements.every((v,k)=>Math.abs(v-group[i].matrix.elements[k])<1e-5));assert.equal(group[i].mesh.parent,null);matched++;}assert.ok(batch.boundingSphere.radius>0);}
assert.equal(matched,stats.sourceMeshes);console.log(JSON.stringify(stats,null,2));`;
new Function('T','assert','scene','floor','clayTexture','random',source.slice(start,end)+check)(T,assert,scene,floor,clayTexture,random);
