import assert from 'node:assert/strict';
import fs from 'node:fs';
const read=p=>fs.readFileSync(p,'utf8');
const vendor=read('vendor/three/three.module.min-00.txt')+read('vendor/three/three.module.min-01.txt');
const T=await import('data:text/javascript;base64,'+Buffer.from(vendor).toString('base64'));
const script=read('browser-results/bundle.mjs');
const payload=JSON.parse(script.match(/const data=(\[.*?\]);/s)[1]).filter(x=>x.name==='Flower');
const begin=script.indexOf('// Source-drawing correspondence map'),end=script.indexOf('let world=makeCollective',begin);
assert.ok(begin>=0&&end>begin,'could not isolate actual renderer geometry');
const dec=(s,C)=>new C(Uint8Array.from(atob(s),x=>x.charCodeAt(0)).buffer);
const V=a=>new T.Vector3(...a),actors=[],scene=new T.Scene(),clayTexture=null,eyeSpecs={Flower:[]},$=()=>({add(){}});
class Option{}
new Function('T','data','dec','V','actors','scene','clayTexture','eyeSpecs','$','Option',script.slice(begin,end))(T,payload,dec,V,actors,scene,clayTexture,eyeSpecs,$,Option);
const a=actors[0],centre=a.meshes[2];
assert.equal(a.m.name,'Flower');
assert.equal(centre.name,'Faceless original drawing flower centre');
assert.ok(centre.visible&&centre.isSkinnedMesh);
assert.equal(a.eyes.length,0);
assert.ok([1,3,4,5].every(i=>a.meshes[i].visible===false),'archived generated facial parts must stay hidden');
const g=centre.geometry,pos=g.attributes.position,skin=g.attributes.skinIndex,w=g.attributes.skinWeight;
g.computeBoundingBox();
const box=g.boundingBox,diam=box.getSize(new T.Vector3());
assert.ok(diam.x>.44&&diam.x<.55&&diam.y>.50&&diam.y<.60&&diam.z<.25);
const b=a.bones.findIndex(x=>x.name==='bloom');
assert.ok(b>=0);
for(let j=0;j<pos.count;j++){
 const p=new T.Vector3().fromBufferAttribute(pos,j);
 assert.ok(Number.isFinite(p.x+p.y+p.z));
 assert.equal(skin.getX(j),b);
 assert.equal(w.getX(j),1);
}
const start=a.bones.map(b=>b.rotation.clone()),v=new T.Vector3();
for(let phase=0;phase<24;phase++){
 for(let i=0;i<a.bones.length;i++){a.bones[i].rotation.copy(start[i]);if(a.bones[i].name==='bloom')a.bones[i].rotation.z=.14*Math.sin(phase*Math.PI/12);}
 a.root.updateMatrixWorld(true);centre.skeleton.update();
 for(let j=0;j<pos.count;j+=13){v.fromBufferAttribute(pos,j);centre.applyBoneTransform(j,v);assert.ok(Number.isFinite(v.x+v.y+v.z));}
}
console.log(JSON.stringify({name:centre.name,vertices:pos.count,dimensions:diam.toArray(),bloomBone:b,poses:24,visibleFaceParts:0}));
