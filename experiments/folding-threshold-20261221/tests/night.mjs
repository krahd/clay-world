// Real Three.js CPU scene and articulated-pose qualification, not WebGL or human playtesting.
import fs from 'node:fs';import assert from 'node:assert/strict';
import {initial,dispatch,NIGHT_ANIMALS} from '../src/model.mjs';import {makeScene} from '../src/scene.mjs';
const T=await import('data:text/javascript;base64,'+fs.readFileSync(new URL('../vendor/three.module.min.js',import.meta.url)).toString('base64'));
const snapshot=v=>[v.friend,...v.petals.map(x=>x.g),v.sky,...v.skyLimbs,v.skyHead,...v.skyMarks].map(o=>[...o.position.toArray(),...o.quaternion.toArray(),...o.scale.toArray()]);
const close=(a,b)=>a.every((row,i)=>row.every((x,j)=>Math.abs(x-b[i][j])<1e-9));
let cases=0,poses=0,accessible=0,geometry=new Set(),angles=new Set();
for(const aspect of [1.6,.72,.56])for(let shape=0;shape<3;shape++)for(let angle=0;angle<6;angle++){
 const state={...initial(),room:2,shape,angle,notes:[2,0,1]};const old=JSON.stringify(state),v=makeScene(T,state,aspect);assert.deepEqual(v.skyMarks.map(g=>g.userData.note),state.notes);assert.equal(v.skyMarks.length,3);assert.equal(v.petals.length,7);const base=snapshot(v);if(aspect===1.6&&angle===0)geometry.add(v.sky.getObjectsByProperty('isMesh',true).length);if(aspect===1.6&&shape===0)angles.add(v.sky.quaternion.toArray().map(x=>x.toFixed(6)).join(','));
 const required=new Set(['go0','go1','friend','reveal']);for(const m of v.all){if(!m.userData.action)continue;const q=m.getWorldPosition(new T.Vector3()).project(v.camera);if(Math.abs(q.x)<=1&&Math.abs(q.y)<=1){const id=v.hit([q.x,q.y]);required.delete(id);}}assert.equal(required.size,0,`Hidden action ${[...required]} shape=${shape} angle=${angle} aspect=${aspect}`);accessible++;
 for(const phase of [.12,.25,.48,.75]){
  v.perform({pose:'friend',notes:[2,0,1]},phase,Math.sin(Math.PI*phase));assert.ok(!close(snapshot(v),base),'articulated performance must change real transforms');assert.ok(v.skyLimbs.some(g=>Math.abs(g.rotation.z)>.01));assert.ok(v.petals.some(({g,a})=>Math.abs(g.rotation.z-a)>.01));for(const row of snapshot(v))assert.ok(row.every(Number.isFinite));v.restPerformance();assert.ok(close(snapshot(v),base),'interrupt and reset must restore all articulated transforms exactly');poses++;
 }
 assert.equal(JSON.stringify(state),old);v.dispose();cases++;
}
assert.equal(geometry.size,3,'each animal must have different geometry, not merely different scale');assert.equal(angles.size,6,'lantern settings must all change the sky orientation');
for(let shape=0;shape<3;shape++){
 let s=initial();for(let k=0;k<shape;k++)s=dispatch(s,'shape').state;s=dispatch(s,'go2').state;const act=dispatch(s,'friend');assert.match(act.effect.message,new RegExp(NIGHT_ANIMALS[shape]));assert.equal(act.state,s);const v=makeScene(T,s,.72);assert.equal(v.skyMarks.length,0,'silent clay still has a complete creature');assert.ok(v.skyLimbs.length>0);v.dispose();
}
console.log(JSON.stringify({sceneCases:cases,restoredArticulatedPoses:poses,visibleActionSets:accessible,distinctGeometryCounts:[...geometry],distinctLanternOrientations:angles.size,silentClayAnimals:3},null,2));
