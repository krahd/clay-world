/** Exercise the real build's native Three.js dog geometry and skin, without a DOM or GL.
 * The browser suite remains separately required; this is not rendering acceptance.
 */
import fs from 'node:fs';
import assert from 'node:assert/strict';
const root=new URL('../',import.meta.url);
const read=p=>fs.readFileSync(new URL(p,root),'utf8');
const vendor=['vendor/three/three.module.min-00.txt','vendor/three/three.module.min-01.txt'].map(read).join('');
const T=await import('data:text/javascript;base64,'+Buffer.from(vendor).toString('base64'));
const bundle=read('browser-results/bundle.mjs');
const data=[JSON.parse(bundle.match(/const data=(\[.*?\]);/s)[1]).find(m=>m.name==='Dog')];
const a0=bundle.indexOf('// Source-drawing correspondence map'),a1=bundle.indexOf('let world=makeCollective',a0);
assert.ok(a0>=0&&a1>a0);
const dec=(s,C)=>new C(Uint8Array.from(atob(s),x=>x.charCodeAt(0)).buffer),V=a=>new T.Vector3(...a),actors=[],scene=new T.Scene(),clayTexture=null,eyeSpecs={'Dog':[[1,2,3],[4,5,6]]};const $=()=>({add(){}});class Option{};
new Function('T','data','dec','V','actors','scene','clayTexture','eyeSpecs','$','Option',bundle.slice(a0,a1))(T,data,dec,V,actors,scene,clayTexture,eyeSpecs,$,Option);
const a=actors[0],m=a.meshes[0],p=m.geometry.attributes.position,index=m.geometry.index,bones=a.bones;
assert.equal(T.REVISION,'170');assert.equal(a.meshes.length,7);assert.ok(bones.length>=16);
const base=dec(data[0].meshes[0].v,Float32Array),v=new T.Vector3(),w=new T.Vector3();
let minimumRatio=Infinity,maxRatio=0,degenerate=0,origDegenerate=0;
const area=(array,i,j,k)=>{const v=new T.Vector3().fromArray(array,i*3),w=new T.Vector3().fromArray(array,j*3),u=new T.Vector3().fromArray(array,k*3);return w.sub(v).cross(u.sub(v)).length()};
for(let n=0;n<index.count;n+=3){const i=index.getX(n),j=index.getX(n+1),k=index.getX(n+2),before=area(base,i,j,k),after=area(p.array,i,j,k);if(before<1e-9){origDegenerate++;continue}if(after<1e-9)degenerate++;minimumRatio=Math.min(minimumRatio,after/before);maxRatio=Math.max(maxRatio,after/before);}
assert.equal(degenerate,0);assert.ok(minimumRatio>.1);assert.ok(maxRatio<3);
assert.ok(Array.from(m.geometry.attributes.normal.array).every(Number.isFinite));
for(let i=0;i<p.count;i++){const wi=m.geometry.attributes.skinWeight;assert.ok(Math.abs(wi.getX(i)+wi.getY(i)+wi.getZ(i)+wi.getW(i)-1)<1e-5);}
let maxEdgeStretch=0,minEdgeStretch=Infinity,restError=0;
for(let f=0;f<33;f++){
 const phase=f===0?0:(f-1)*2*Math.PI/32;
 for(const b of bones){b.rotation.set(0,0,0);let n=b.name;if(f){if(n.startsWith('leg')){let i=+n[3],k=n.includes('_')?+n.split('_')[1]:0;b.rotation.z=(k===1?.12:.20)*Math.sin(phase+([0,1,1,0][i]||0)*Math.PI+k*.7);}if(n.startsWith('tail'))b.rotation.y=.18*Math.sin(phase*2);if(n==='jaw')b.rotation.z=-.08*(1-Math.cos(phase));if(n==='head')b.rotation.y=.06*Math.sin(phase);}}
 a.root.updateMatrixWorld(true);m.skeleton.update();const deformed=new Float32Array(p.array.length);for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);m.applyBoneTransform(i,v);assert.ok(Number.isFinite(v.x)&&Number.isFinite(v.y)&&Number.isFinite(v.z));v.toArray(deformed,i*3);if(!f)restError=Math.max(restError,v.distanceTo(w.fromBufferAttribute(p,i)));}
 if(f){for(let n=0;n<index.count;n+=3){const i=index.getX(n),j=index.getX(n+1),k=index.getX(n+2);for(const [u,v] of [[i,j],[j,k],[k,i]]){let before=Math.hypot(p.getX(u)-p.getX(v),p.getY(u)-p.getY(v),p.getZ(u)-p.getZ(v));if(before<.005)continue;let after=Math.hypot(deformed[u*3]-deformed[v*3],deformed[u*3+1]-deformed[v*3+1],deformed[u*3+2]-deformed[v*3+2]);maxEdgeStretch=Math.max(maxEdgeStretch,after/before);minEdgeStretch=Math.min(minEdgeStretch,after/before);}}}
}
assert.ok(restError<1e-5);assert.ok(maxEdgeStretch<2);assert.ok(minEdgeStretch>.25);
for(const b of bones)b.rotation.set(0,0,0);a.root.updateMatrixWorld(true);
const body=new T.Mesh(m.geometry,new T.MeshBasicMaterial({side:T.DoubleSide}));body.updateMatrixWorld(true);const eyeStats=[];
for(const [white,pupil] of [[1,2],[4,5]]){let b=a.meshes[white].geometry.boundingBox,c=b.getCenter(new T.Vector3()),sgn=Math.sign(c.z),ray=new T.Raycaster(new T.Vector3(c.x,c.y,sgn*4),new T.Vector3(0,0,-sgn));const hits=ray.intersectObject(body);assert.ok(hits.length);const surf=hits[0].point.z,extent=sgn>0?b.max.z:b.min.z,pb=a.meshes[pupil].geometry.boundingBox,pe=sgn>0?pb.max.z:pb.min.z;assert.ok(sgn*(extent-surf)>.01);assert.ok(sgn*(pe-extent)>.008);eyeStats.push({side:sgn,whiteWidth:b.max.x-b.min.x,bodySurface:surf,whiteExtent:extent,pupilExtent:pe});}
console.log(JSON.stringify({meshVertices:p.count,bones:bones.length,originalDegenerate:origDegenerate,newDegenerate:degenerate,minTriangleAreaRatio:minimumRatio,maxTriangleAreaRatio:maxRatio,restError,maxEdgeStretch,minEdgeStretch,eyeStats},null,2));
