/** Native r170 Orange figure rest geometry and articulated rig. */
import fs from 'node:fs';import assert from 'node:assert/strict';
const root=new URL('../',import.meta.url),read=p=>fs.readFileSync(new URL(p,root),'utf8');
const vendor=['vendor/three/three.module.min-00.txt','vendor/three/three.module.min-01.txt'].map(read).join('');
const T=await import('data:text/javascript;base64,'+Buffer.from(vendor).toString('base64'));
const bundle=read('browser-results/bundle.mjs'),data=[JSON.parse(bundle.match(/const data=(\[.*?\]);/s)[1]).find(m=>m.name==='Orange figure')];
const start=bundle.indexOf('// Source-drawing correspondence map'),end=bundle.indexOf('let world=makeCollective',start);assert.ok(start>=0&&end>start);
const dec=(s,C)=>new C(Uint8Array.from(atob(s),x=>x.charCodeAt(0)).buffer),V=a=>new T.Vector3(...a),actors=[],scene=new T.Scene(),clayTexture=null,eyeSpecs={'Orange figure':[[2,3,4],[5,6,7]]};const $=()=>({add(){}});class Option{};
const point=new Function('T','data','dec','V','actors','scene','clayTexture','eyeSpecs','$','Option',bundle.slice(start,end)+';return orangePoint')(T,data,dec,V,actors,scene,clayTexture,eyeSpecs,$,Option);
const a=actors[0],bones=a.bones;assert.equal(T.REVISION,'170');assert.equal(a.meshes[0].geometry.attributes.position.count,2851);assert.equal(a.meshes.length,12);assert.equal(a.eyes.length,2);assert.equal(bones.length,10);
const v=new T.Vector3(),w=new T.Vector3(),u=new T.Vector3();let newDegenerate=0,minAreaRatio=Infinity,maxAreaRatio=0,maxRest=0,minEdge=Infinity,maxEdge=0;
function area(arr,i,j,k){v.fromArray(arr,i*3);w.fromArray(arr,j*3);u.fromArray(arr,k*3);return w.sub(v).cross(u.sub(v)).length();}
for(let m=0;m<a.meshes.length;m++){
 const mesh=a.meshes[m],p=mesh.geometry.attributes.position,idx=mesh.geometry.index,base=dec(data[0].meshes[m].v,Float32Array);
 assert.ok([...mesh.geometry.attributes.normal.array].every(Number.isFinite));
 for(let n=0;n<idx.count;n+=3){const i=idx.getX(n),j=idx.getX(n+1),k=idx.getX(n+2),before=area(base,i,j,k),after=area(p.array,i,j,k);if(before<1e-9)continue;if(after<1e-9)newDegenerate++;minAreaRatio=Math.min(minAreaRatio,after/before);maxAreaRatio=Math.max(maxAreaRatio,after/before);}
}
assert.equal(newDegenerate,0);assert.ok(minAreaRatio>.03&&maxAreaRatio<8);
let minDet=Infinity;for(let x=-1.2;x<=1.4;x+=.035)for(let y=-.1;y<=3.35;y+=.035){const h=1e-4,l=point([x-h,y,0]),r=point([x+h,y,0]),d=point([x,y-h,0]),t=point([x,y+h,0]);const det=((r[0]-l[0])*(t[1]-d[1])-(t[0]-d[0])*(r[1]-l[1]))/(4*h*h);minDet=Math.min(minDet,det);}assert.ok(minDet>.05);
for(let f=0;f<=24;f++){
 const phase=(f-1)*2*Math.PI/24;for(const b of bones){b.rotation.set(0,0,0);if(f&&b.name.startsWith('arm')){const k=b.name.includes('_')?+b.name.split('_')[1]:0;b.rotation.z=[.34,.18,.09][k]*Math.sin(phase+(b.name.includes('-')?0:2)+k*.6);}if(f&&b.name==='head')b.rotation.y=.06*Math.sin(phase);}
 a.root.updateMatrixWorld(true);a.meshes[0].skeleton.update();for(const mesh of a.meshes){const p=mesh.geometry.attributes.position,idx=mesh.geometry.index,deformed=new Float32Array(p.array.length);
 for(let i=0;i<p.count;i++){v.fromBufferAttribute(p,i);mesh.applyBoneTransform(i,v);assert.ok(Number.isFinite(v.x+v.y+v.z));v.toArray(deformed,i*3);if(!f)maxRest=Math.max(maxRest,v.distanceTo(w.fromBufferAttribute(p,i)));}
 if(f)for(let n=0;n<idx.count;n+=3){const a=idx.getX(n),b=idx.getX(n+1),c=idx.getX(n+2);for(const [i,j] of [[a,b],[b,c],[c,a]]){const before=Math.hypot(p.getX(i)-p.getX(j),p.getY(i)-p.getY(j),p.getZ(i)-p.getZ(j));if(before<.005)continue;const after=Math.hypot(deformed[3*i]-deformed[3*j],deformed[3*i+1]-deformed[3*j+1],deformed[3*i+2]-deformed[3*j+2]);minEdge=Math.min(minEdge,after/before);maxEdge=Math.max(maxEdge,after/before);}}
 }}
assert.ok(maxRest<1e-5);assert.ok(minEdge>.2&&maxEdge<3);
console.log(JSON.stringify({vertices:a.meshes.reduce((n,m)=>n+m.geometry.attributes.position.count,0),bones:bones.length,newDegenerate,minAreaRatio,maxAreaRatio,minDet,maxRest,minEdge,maxEdge,footprint:a.footprint},null,2));
