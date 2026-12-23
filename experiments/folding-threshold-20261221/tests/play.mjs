import fs from 'node:fs';import assert from 'node:assert/strict';import {createHash} from 'node:crypto';
import {initial,dispatch,actions,ROOMS} from '../src/model.mjs';import {createPlay} from '../src/controller.mjs';
const raw=fs.readFileSync(new URL('../vendor/three.module.min.js',import.meta.url));assert.equal(createHash('sha256').update(raw).digest('hex'),'08fd7545d13d2c7fb65ab691530a802dafefd638596501854f267d0fb13c39e7');
const T=await import('data:text/javascript;base64,'+raw.toString('base64'));assert.equal(T.REVISION,'170');
let n=0;for(let start=0;start<3;start++)for(let shape=0;shape<3;shape++)for(let a=0;a<3;a++)for(let b=0;b<3;b++)for(let c=0;c<3;c++){
 let s={...initial(),room:start,shape,notes:[a,b,c],angle:3};for(let target=0;target<3;target++){if(start===target)continue;const q=dispatch(s,'go'+target).state;assert.equal(q.room,target);assert.equal(q.shape,shape);assert.deepEqual(q.notes,[a,b,c]);assert.equal(q.angle,3);assert.equal(dispatch(q,'go'+start).state.room,start);n++;}
}
console.log('Reversible room travel / carried shape + notes + angle:',n);
let s=initial();for(const id of ['shape','go1','note2','note0','note1','note0','go2','reveal'])s=dispatch(s,id).state;assert.deepEqual(s.notes,[0,1,0]);assert.equal(s.shape,1);assert.equal(s.angle,1);s=dispatch(s,'undo').state;assert.equal(s.angle,0);assert.deepEqual(s.notes,[0,1,0]);s=dispatch(s,'undo').state;assert.deepEqual(s.notes,[2,0,1]);assert.equal(s.room,2);assert.equal(dispatch(s,'shape').state,s);for(let i=0;i<100;i++){s=dispatch(s,'reveal').state;assert.ok(s.history.length<=32);}console.log('Bounded reversible edits; no required sequence, wrong-room actions rejected');
// Actual Three raycasts at multiple orientations against all visible scene surfaces, including occluders.
const counts=[];for(const aspect of [1.6,.72]){
 const play=createPlay(T,aspect);for(let room=0;room<3;room++){
  if(room!==play.state.room)play.act('go'+room);const view=play.view, available=play.actions.filter(([id])=>id!=='undo').map(([id])=>id);const hitCounts=Object.fromEntries(available.map(id=>[id,0]));const points={};
  // The same pointer picking path as app.mjs, using ray-tested projected mesh centres and a viewport grid.
  for(const m of view.all){if(!m.userData.action)continue;const pos=m.getWorldPosition(new T.Vector3()).project(view.camera);if(Math.abs(pos.x)>1||Math.abs(pos.y)>1)continue;const id=play.pick([pos.x,pos.y]);if(id){hitCounts[id]++;points[id]=[pos.x,pos.y];}}
  for(let y=0;y<24;y++)for(let x=0;x<32;x++){const ndc=[(x+.5)/16-1,(y+.5)/12-1];const id=play.pick(ndc);if(id){hitCounts[id]++;points[id]=ndc;}}
  for(const id of available)assert.ok(hitCounts[id]>0,`no visible target ${id} in room ${room} at ${aspect}: ${JSON.stringify(hitCounts)}`);
  const next=(room+1)%3;assert.equal(play.pick(points['go'+next]),'go'+next);play.act(play.pick(points['go'+next]));assert.equal(play.state.room,next);
  counts.push({aspect,room,hitCounts});
 }
 play.dispose();
}
console.log(JSON.stringify(counts,null,2));
// Complete journey through actual scene controller including shape + note imprint + projected constellation, no score.
const play=createPlay(T,1.6);play.act('shape');play.act('go1');for(const n of [2,0,1])play.act('note'+n);play.act('go2');const before=play.view.scene.getObjectsByProperty('isMesh',true).length;play.act('reveal');assert.equal(play.state.angle,1);assert.equal(play.state.shape,1);assert.deepEqual(play.state.notes,[2,0,1]);assert.equal(play.view.scene.getObjectsByProperty('isMesh',true).length,before);play.act('go0');assert.deepEqual(play.state.notes,[2,0,1]);assert.equal(play.state.shape,1);play.dispose();console.log('Complete shape–song–constellation–return journey passed through actual Three scene controller.');
// Six directions, three shapes: the real mesh rig arrives from the reciprocal doorway,
// keeps its shape and glyphs, settles exactly, and can be interrupted without state changes.
import {makeScene} from '../src/scene.mjs';
let arrivalCases=0;
for(let from=0;from<3;from++)for(let to=0;to<3;to++)if(from!==to)for(let shape=0;shape<3;shape++){
 const st={...initial(),room:to,shape,notes:[2,0,1],angle:4};const v=makeScene(T,st,1.6),rest=v.moonRig.position.clone(),scale=v.moon.scale.clone(),old=JSON.stringify(st);assert.equal(v.arrive(from,0),true);const start=v.moonRig.position.clone();assert.ok(start.distanceTo(rest)>1);assert.equal(v.moonRig.scale.x,.68);assert.ok(Math.sign(start.x)===Math.sign(v.entries[from].position.x));
 v.arrive(from,.5);assert.ok(v.moonRig.position.distanceTo(rest)>.2);assert.ok(v.moonRig.position.y>(start.y+rest.y)/2);assert.ok(v.moon.scale.equals(scale));v.arrive(from,1);assert.ok(v.moonRig.position.distanceTo(rest)<1e-12);assert.equal(v.moonRig.scale.x,1);
 v.arrive(from,.35);v.settle();assert.ok(v.moonRig.position.equals(rest));assert.ok(v.moon.scale.equals(scale));assert.equal(JSON.stringify(st),old);v.dispose();arrivalCases++;
}
console.log('Reciprocal-door arrival, shape identity and exact interruption/settling:',arrivalCases,'cases');
