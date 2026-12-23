// Native Three.js scene math and ray occlusion tests, not browser rendering.
import fs from 'node:fs';import assert from 'node:assert/strict';
import {initial,dispatch} from '../src/model.mjs';import {makeScene} from '../src/scene.mjs';
const T=await import('data:text/javascript;base64,'+fs.readFileSync(new URL('../vendor/three.module.min.js',import.meta.url)).toString('base64'));
const belongs=(o,g)=>{for(;o;o=o.parent)if(o===g)return true;return false;};
const ray=new T.Raycaster(),pt=new T.Vector3();
function cast(view,x,y,objects){ray.setFromCamera(new T.Vector2(x,y),view.camera);ray.near=view.camera.near;ray.far=view.camera.far;return ray.intersectObjects(objects,false)[0]?.object;}
function bounds(view){const b=[Infinity,Infinity,-Infinity,-Infinity];view.moonRig.traverse(o=>{if(!o.isMesh)return;const p=o.geometry.attributes.position;for(let i=0;i<p.count;i++){pt.fromBufferAttribute(p,i).applyMatrix4(o.matrixWorld).project(view.camera);b[0]=Math.min(b[0],pt.x);b[1]=Math.min(b[1],pt.y);b[2]=Math.max(b[2],pt.x);b[3]=Math.max(b[3],pt.y);}});return b;}
let frames=0,paired=0,visibleSamples=0,totalSamples=0,worst=1,worstFrame=null,cornerChecks=0;const notes=[0,1,2];
for(const aspect of [.72,1.6,2.2])for(let from=0;from<3;from++)for(let to=0;to<3;to++)if(from!==to)for(let shape=0;shape<3;shape++){
 const s={...initial(),room:from,shape,notes,angle:2};const next=dispatch(s,'go'+to).state,old=makeScene(T,s,aspect),incoming=makeScene(T,next,aspect);const initialState=JSON.stringify(s);const restCam=old.camera.position.clone(),restMoon=old.moonRig.position.clone(),restScale=old.moon.scale.clone();const moonMeshes=old.all.filter(m=>belongs(m,old.moonRig));
 for(let i=0;i<=20;i++){
  const phase=i/20;assert.equal(old.passage(to,phase),true);assert.equal(old.camera.zoom>=1,true);assert.ok(old.moon.scale.equals(restScale));
  const b=bounds(old),center=old.moonRig.getWorldPosition(new T.Vector3()).project(old.camera);assert.ok(b.every(x=>Number.isFinite(x)&&Math.abs(x)<=1),`clipped silhouette ${JSON.stringify({aspect,from,to,shape,phase,b})}`);
  assert.ok(belongs(cast(old,center.x,center.y,old.all),old.moonRig),`occluded centre ${JSON.stringify({aspect,from,to,shape,phase})}`);
  let visible=0,total=0;for(const fx of [.15,.5,.85])for(const fy of [.15,.5,.85]){const x=b[0]+(b[2]-b[0])*fx,y=b[1]+(b[3]-b[1])*fy;if(!cast(old,x,y,moonMeshes))continue;total++;if(belongs(cast(old,x,y,old.all),old.moonRig))visible++;}
  assert.ok(total>0);visibleSamples+=visible;totalSamples+=total;if(visible/total<worst){worst=visible/total;worstFrame={aspect,from,to,shape,phase,visible,total};}frames++;
 }
 // Match cut: same signed moon silhouette and glyphs at both sides of the shared aperture.
 incoming.passage(from,1);const a=bounds(old),b=bounds(incoming);for(let i=0;i<4;i++)assert.ok(Math.abs(a[i]-b[i])<1e-10,`midpoint mismatch ${a} vs ${b}`);
 for(const view of [old,incoming])for(const x of [-.95,.95])for(const y of [-.95,.95]){const object=cast(view,x,y,view.all);assert.equal(object?.material?.color?.getHexString(),'242132',`foreign seam edge ${JSON.stringify({aspect,from,to,shape,x,y})}`);cornerChecks++;}
 old.settle();assert.ok(old.camera.position.equals(restCam));assert.ok(old.moonRig.position.equals(restMoon));assert.ok(old.moon.scale.equals(restScale));assert.equal(old.camera.zoom,1);assert.equal(old.gates[to].position.z,0);assert.equal(old.gates[to].scale.x,1);assert.equal(JSON.stringify(s),initialState);assert.deepEqual(next.notes,notes);assert.equal(next.shape,shape);paired++;old.dispose();incoming.dispose();
}
assert.ok(visibleSamples/totalSamples>.98,'excessive sampled moon occlusion');assert.ok(worst>=.7,'one frame obscures too much of the sampled silhouette');
console.log(JSON.stringify({frames,paired,cornerChecks,visibleSamples,totalSamples,worst,worstFrame},null,2));
