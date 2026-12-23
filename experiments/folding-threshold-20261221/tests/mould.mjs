import fs from 'node:fs';import assert from 'node:assert/strict';
import {initial,dispatch,mouldValue,mouldShape,MOULD_VALUE} from '../src/model.mjs';import {makeScene,shapeScale} from '../src/scene.mjs';
const T=await import('data:text/javascript;base64,'+fs.readFileSync(new URL('../vendor/three.module.min.js',import.meta.url)).toString('base64'));
let gestures=0,previews=0;for(const w of [220,320,500,1200])for(let shape=0;shape<3;shape++)for(const dx of [-200,-60,0,60,200])for(const dy of [-200,-60,0,60,200]){const q=mouldValue(shape,dx,dy,w);assert.ok(q>=-1&&q<=1);const target=mouldShape(q);assert.ok([0,1,2].includes(target));const s={...initial(),shape};const next=dispatch(s,'mould'+target).state;assert.equal(next.shape,target);assert.equal(next.history.length,target===shape?0:1);assert.equal(dispatch(next,'undo').state.shape,shape);assert.equal(dispatch({...s,room:1},'mould'+target).effect,null);gestures++;}
for(let shape=0;shape<3;shape++){
 const s={...initial(),shape,notes:[0,1,2]},v=makeScene(T,s,.72),old=JSON.stringify(s);const rest=v.moonRig.position.clone(),bottom=rest.y-.68*v.moon.scale.y;
 for(let i=0;i<=20;i++){const q=i/10-1;assert.ok(v.previewMould(q));assert.ok(Math.abs((v.moonRig.position.y-.68*v.moon.scale.y)-bottom)<1e-9);assert.equal(JSON.stringify(s),old);v.restPerformance();v.settle();assert.ok(v.moonRig.position.equals(rest));assert.deepEqual(v.moon.scale.toArray(),shapeScale[shape]);previews++;}
 v.dispose();
}
// A continuous material must not snap from flat to tall when the pointer
// crosses the old horizontal/vertical direction boundary by a fraction of a pixel.
// The cardinal gestures keep their original sensitivity; diagonal gestures blend.
const clamp=v=>Math.max(-1,Math.min(1,v));
let neighbourPairs=0,largestChange=0,axisCases=0;
for(const w of [220,320,500,1200])for(let shape=0;shape<3;shape++){
 const unit=Math.max(42,Math.min(110,w*.18)),base=MOULD_VALUE[shape];
 for(const d of [0,.01,1,18,42,90,200]){
  assert.ok(Math.abs(mouldValue(shape,d,0,w)-clamp(base-d/unit))<1e-12);
  assert.ok(Math.abs(mouldValue(shape,-d,0,w)-clamp(base-d/unit))<1e-12);
  assert.ok(Math.abs(mouldValue(shape,0,d,w)-clamp(base-d/unit))<1e-12);
  assert.ok(Math.abs(mouldValue(shape,0,-d,w)-clamp(base+d/unit))<1e-12);
  assert.ok(Math.abs(mouldValue(shape,d,-d,w)-base)<1e-12);axisCases+=5;
 }
 for(let dx=-120;dx<=120;dx+=3)for(let dy=-120;dy<=120;dy+=3){
  const a=mouldValue(shape,dx,dy,w);
  for(const [x,y] of [[dx+.01,dy],[dx,dy+.01]]){
   const delta=Math.abs(mouldValue(shape,x,y,w)-a);largestChange=Math.max(largestChange,delta);
   assert.ok(delta<=2*.01/unit+1e-12,`discontinuous mould at ${shape},${w},${dx},${dy}: ${delta}`);neighbourPairs++;
  }
 }
}
const a=mouldValue(0,100,-84.99,500),b=mouldValue(0,100,-85,500);
assert.equal(mouldShape(a),mouldShape(b));assert.ok(Math.abs(a-b)<.001);
console.log(JSON.stringify({gestureDispatchUndoCases:gestures,continuousPreviewsRestored:previews,axisCases,neighbourPairs,largestChange,diagonalRegression:[a,b]},null,2));
