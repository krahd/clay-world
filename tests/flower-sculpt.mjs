/** Native Three.js geometry and rig acceptance, independent of GL. */
import fs from 'node:fs';
import assert from 'node:assert/strict';
const root=new URL('../',import.meta.url),read=p=>fs.readFileSync(new URL(p,root),'utf8');
const vendor=['vendor/three/three.module.min-00.txt','vendor/three/three.module.min-01.txt'].map(read).join('');
const T=await import('data:text/javascript;base64,'+Buffer.from(vendor).toString('base64'));
const bundle=read('browser-results/bundle.mjs');
const data=[JSON.parse(bundle.match(/const data=(\[.*?\]);/s)[1]).find(m=>m.name==='Flower')];
const a0=bundle.indexOf('// Source-drawing correspondence map'),a1=bundle.indexOf('let world=makeCollective',a0);
assert.ok(a0>=0&&a1>a0);
const dec=(s,C)=>new C(Uint8Array.from(atob(s),x=>x.charCodeAt(0)).buffer),V=a=>new T.Vector3(...a),actors=[],scene=new T.Scene(),clayTexture=null,eyeSpecs={'Flower':[]};const $=()=>({add(){}});class Option{};
new Function('T','data','dec','V','actors','scene','clayTexture','eyeSpecs','$','Option',bundle.slice(a0,a1))(T,data,dec,V,actors,scene,clayTexture,eyeSpecs,$,Option);
const a=actors[0],petals=a.meshes.filter(m=>m.name.startsWith('Drawn petal '));
assert.equal(T.REVISION,'170');assert.equal(petals.length,10);assert.equal(a.eyes.length,0);assert.equal(a.bones.filter(b=>b.name.startsWith('petal')).length,10);
assert.ok([1,3,4,5].every(i=>!a.meshes[i].visible&&!a.meshes[i].castShadow));
assert.ok(a.meshes[0].visible&&a.meshes[2].visible);
const v=new T.Vector3(),w=new T.Vector3(),u=new T.Vector3(),cross=new T.Vector3(),tmp=new T.Vector3();
let minArea=Infinity,minVolume=Infinity,maxBindError=0,maxRigError=0,totalFaces=0;
for(const m of petals){
 const p=m.geometry.attributes.position,idx=m.geometry.index,skin=m.geometry.attributes.skinIndex,weights=m.geometry.attributes.skinWeight;
 const edges=new Map();let volume=0;
 for(let n=0;n<idx.count;n+=3){
  const i=idx.getX(n),j=idx.getX(n+1),k=idx.getX(n+2);
  v.fromBufferAttribute(p,i);w.fromBufferAttribute(p,j);u.fromBufferAttribute(p,k);
  const area=cross.copy(w).sub(v).cross(tmp.copy(u).sub(v)).length();
  minArea=Math.min(minArea,area);assert.ok(area>1e-8);
  volume+=v.dot(cross.copy(w).cross(u))/6;
  for(const [x,y] of [[i,j],[j,k],[k,i]]){const key=[Math.min(x,y),Math.max(x,y)].join(':');const e=edges.get(key)||[0,0];e[0]++;e[1]+=x<y?1:-1;edges.set(key,e);}
 }
 assert.ok(volume>1e-5,'petal winding/volume');minVolume=Math.min(minVolume,volume);
 assert.ok([...edges.values()].every(e=>e[0]===2&&e[1]===0),'petal is not a consistently oriented closed surface');
 assert.equal(p.count-edges.size+idx.count/3,2);totalFaces+=idx.count/3;
 assert.ok(Array.from(m.geometry.attributes.normal.array).every(Number.isFinite));
 const expected=a.bones.findIndex(b=>b.name==='petal'+m.name.split(' ').at(-1));
 for(let j=0;j<p.count;j++){assert.equal(skin.getX(j),expected);assert.equal(weights.getX(j),1);}
 for(let f=0;f<25;f++){
  const phase=(f-1)*2*Math.PI/24;
  for(const b of a.bones){b.rotation.set(0,0,0);if(f&&b.name.startsWith('stem'))b.rotation.z=.055*Math.sin(phase);if(f&&b.name.startsWith('petal')){const j=+b.name.slice(5);b.rotation.y=.075*Math.sin(phase+j*.87);b.rotation.z=.035*Math.sin(phase+j*1.31);}}
  a.root.updateMatrixWorld(true);m.skeleton.update();
  let first=null;
  for(let j=0;j<p.count;j++){v.fromBufferAttribute(p,j);w.copy(v);m.applyBoneTransform(j,v);assert.ok(Number.isFinite(v.x+v.y+v.z));if(!f)maxBindError=Math.max(maxBindError,v.distanceTo(w));if(!first)first={v:v.clone(),w:w.clone()};else maxRigError=Math.max(maxRigError,Math.abs(first.v.distanceTo(v)-first.w.distanceTo(w)));}
 }
}
assert.ok(maxBindError<1e-5);assert.ok(maxRigError<1e-5);
const b=a.restBounds.getSize(new T.Vector3());assert.ok(b.x>1.6&&b.y>1.8&&b.z<.8);
console.log(JSON.stringify({petals:petals.length,totalFaces,minArea,minVolume,maxBindError,maxRigError,bounds:b.toArray(),facialMeshesVisible:false},null,2));
