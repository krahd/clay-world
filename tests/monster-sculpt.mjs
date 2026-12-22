/** Native r170 monster rest geometry, correspondence and articulated rig. */
import fs from 'node:fs';import assert from 'node:assert/strict';
const root=new URL('../',import.meta.url),read=p=>fs.readFileSync(new URL(p,root),'utf8');
const vendor=['vendor/three/three.module.min-00.txt','vendor/three/three.module.min-01.txt'].map(read).join('');
const T=await import('data:text/javascript;base64,'+Buffer.from(vendor).toString('base64'));
const bundle=read('browser-results/bundle.mjs'),data=[JSON.parse(bundle.match(/const data=(\[.*?\]);/s)[1]).find(m=>m.name==='Monster')];
const start=bundle.indexOf('// Source-drawing correspondence map'),end=bundle.indexOf('let world=makeCollective',start);assert.ok(start>=0&&end>start);
const dec=(s,C)=>new C(Uint8Array.from(atob(s),x=>x.charCodeAt(0)).buffer),V=a=>new T.Vector3(...a),actors=[],scene=new T.Scene(),clayTexture=null,eyeSpecs={'Monster':[[13,14,15],[16,17,18]]};const $=()=>({add(){}});class Option{};
const point=new Function('T','data','dec','V','actors','scene','clayTexture','eyeSpecs','$','Option',bundle.slice(start,end)+';return monsterPoint')(T,data,dec,V,actors,scene,clayTexture,eyeSpecs,$,Option);
const a=actors[0],body=a.meshes[0],p=body.geometry.attributes.position,idx=body.geometry.index,bones=a.bones;
assert.equal(T.REVISION,'170');assert.equal(p.count,6440);assert.equal(a.meshes.length,19);assert.equal(a.eyes.length,2);assert.ok(bones.length>=30);
const base=dec(data[0].meshes[0].v,Float32Array),v=new T.Vector3(),w=new T.Vector3(),u=new T.Vector3();let origDegenerate=0,newDegenerate=0,minAreaRatio=Infinity,maxAreaRatio=0;
function area(arr,i,j,k){v.fromArray(arr,i*3);w.fromArray(arr,j*3);u.fromArray(arr,k*3);return w.sub(v).cross(u.sub(v)).length();}
for(let n=0;n<idx.count;n+=3){const i=idx.getX(n),j=idx.getX(n+1),k=idx.getX(n+2),before=area(base,i,j,k),after=area(p.array,i,j,k);if(before<1e-9){origDegenerate++;continue;}if(after<1e-9)newDegenerate++;minAreaRatio=Math.min(minAreaRatio,after/before);maxAreaRatio=Math.max(maxAreaRatio,after/before);}
assert.equal(newDegenerate,0);assert.ok(minAreaRatio>.05&&maxAreaRatio<8);assert.ok([...body.geometry.attributes.normal.array].every(Number.isFinite));
let minDet=Infinity;for(let x=-3.1;x<=3.3;x+=.05)for(let y=-2.1;y<=1.8;y+=.05){const h=1e-4,l=point([x-h,y,0]),r=point([x+h,y,0]),d=point([x,y-h,0]),t=point([x,y+h,0]);const det=((r[0]-l[0])*(t[1]-d[1])-(t[0]-d[0])*(r[1]-l[1]))/(4*h*h);minDet=Math.min(minDet,det);}assert.ok(minDet>.05);
let maxRest=0,minEdge=Infinity,maxEdge=0;for(let f=0;f<=24;f++){
 const phase=(f-1)*2*Math.PI/24;for(const b of bones){b.rotation.set(0,0,0);if(f&&/^(ear|spike)/.test(b.name))b.rotation.z=.045*Math.sin(phase+b.name.length);if(f&&b.name==='body')b.rotation.y=.06*Math.sin(phase);}
 a.root.updateMatrixWorld(true);body.skeleton.update();const deformed=new Float32Array(p.array.length);for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);body.applyBoneTransform(i,v);assert.ok(Number.isFinite(v.x+v.y+v.z));v.toArray(deformed,i*3);if(!f)maxRest=Math.max(maxRest,v.distanceTo(w.fromBufferAttribute(p,i)));}
 if(f)for(let n=0;n<idx.count;n+=3){const a=idx.getX(n),b=idx.getX(n+1),c=idx.getX(n+2);for(const [i,j] of [[a,b],[b,c],[c,a]]){const before=Math.hypot(p.getX(i)-p.getX(j),p.getY(i)-p.getY(j),p.getZ(i)-p.getZ(j));if(before<.005)continue;const after=Math.hypot(deformed[3*i]-deformed[3*j],deformed[3*i+1]-deformed[3*j+1],deformed[3*i+2]-deformed[3*j+2]);minEdge=Math.min(minEdge,after/before);maxEdge=Math.max(maxEdge,after/before);}}
}
assert.ok(maxRest<1e-5);assert.ok(minEdge>.2&&maxEdge<3);for(const {mesh} of a.mouthParts){assert.ok([...mesh.geometry.morphAttributes.position[0].array].every(Number.isFinite));}
console.log(JSON.stringify({vertices:p.count,bones:bones.length,origDegenerate,newDegenerate,minAreaRatio,maxAreaRatio,minDet,maxRest,minEdge,maxEdge,mouthMorphs:a.mouthParts.length},null,2));
