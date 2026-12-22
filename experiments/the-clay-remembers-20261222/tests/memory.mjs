import assert from 'node:assert/strict';import fs from 'node:fs';
import {initial,advance,roll,change,undo,height,slope,tick,X,Z,LIMIT,STEP,MAX_PRINTS,MAX_SPEED} from '../src/model.mjs';
import {makeRoom} from '../src/scene.mjs';
const T=await import('data:text/javascript;base64,'+fs.readFileSync(new URL('../vendor/three.module.min.js',import.meta.url)).toString('base64'));
// A contact that has not separated cannot be fabricated by a shape edit or a push.
const contact=initial();contact.ball={x:0,z:.45,vx:0,vz:0};contact.friends[1].x=0;contact.friends[1].z=.12;contact.friends[1].contact=true;contact.prints=[{kind:1,x:0,z:.45}];
const marks=structuredClone(contact.prints);change(contact,2,.4);assert.deepEqual(contact.prints,marks);assert.ok(contact.friends[1].contact);undo(contact);assert.deepEqual(contact.prints,marks);roll(contact,1);assert.deepEqual(contact.prints,marks);tick(contact);assert.ok(!contact.events.includes(1));
// Separation, not an editing flag, is the re-arm condition. A real return may reply.
contact.ball.x=2.8;contact.ball.z=1;contact.ball.vx=0;contact.ball.vz=0;tick(contact);assert.equal(contact.friends[1].contact,false);
contact.ball.x=contact.friends[1].x;contact.ball.z=contact.friends[1].z+.55;contact.ball.vx=1;contact.ball.vz=0;contact.friends[1].cool=0;tick(contact);assert.ok(contact.events.includes(1));
// All six retained impressions genuinely deform the same height field, with
// a smooth saturation bound and matching analytical derivative.
const p=Array.from({length:MAX_PRINTS},(_,i)=>({kind:i%3,x:.12*i-.3,z:.08*i-.2}));let derivativeCases=0;
for(let x=-3;x<=3;x+=.25)for(let z=-1.75;z<=1.75;z+=.25){const land=[.25,-.7,.4],e=1e-5;const h=height(land,x,z,p),base=height(land,x,z);assert.ok(base-h>=-1e-12&&base-h<=.46+1e-12);const [dx,dz]=slope(land,x,z,p);assert.ok(Math.abs(dx-(height(land,x+e,z,p)-height(land,x-e,z,p))/(2*e))<2e-7);assert.ok(Math.abs(dz-(height(land,x,z+e,p)-height(land,x,z-e,p))/(2*e))<2e-7);derivativeCases++;}
const geometry=initial(),view=makeRoom(T,geometry,1.5);const attr=view.floor.geometry.attributes.position;const before=Array.from(attr.array);geometry.prints=p;view.update(geometry);assert.ok(attr.array.some((v,i)=>v!==before[i]));for(let i=0;i<attr.count;i++)assert.ok(Math.abs(attr.getY(i)-height(geometry.land,attr.getX(i),attr.getZ(i),p))<2e-6);assert.ok(Math.abs(view.pearl.position.y-height(geometry.land,geometry.ball.x,geometry.ball.z,p)-.3)<1e-6);const mark=view.marks.geometry.attributes.position;let nonzero=0;for(let i=0;i<mark.count;i++){const x=mark.getX(i),y=mark.getY(i),z=mark.getZ(i);if(x||y||z){assert.ok(Math.abs(y-height(geometry.land,x,z,p)-.035)<2e-6);nonzero++;}}assert.ok(nonzero>500);view.dispose();
// Matched counterfactual: same full state, same push, same actor latches;
// erase only the surface memory from one copy. Do not reset the performance.
let matched=0,differentReplies=0,differentEndpoints=0,allFriends=0,maxDisplacement=0,meanDisplacement=0,stopped=0,maxEvents=0;const examples=[];
for(const a of [-LIMIT,0,LIMIT])for(const b of [-LIMIT,0,LIMIT])for(const c of [-LIMIT,0,LIMIT]){
 const s=initial();s.land=[a,b,c];const observed=new Set(advance(s,12));
 for(let i=0;i<4;i++){
  const dir=i%2?1:-1;if(s.prints.length){const yes=structuredClone(s),no=structuredClone(s);no.prints=[];roll(yes,dir);roll(no,dir);const y=advance(yes,3),n=advance(no,3);const d=Math.hypot(yes.ball.x-no.ball.x,yes.ball.z-no.ball.z);matched++;if(y.join()!==n.join())differentReplies++;if(d>.25)differentEndpoints++;maxDisplacement=Math.max(maxDisplacement,d);meanDisplacement+=d;if(d>1&&examples.length<3)examples.push({land:[a,b,c],cycle:i,marks:s.prints.length,dir,displacement:d,withMemory:y,withoutMemory:n});}
  const old=structuredClone(s.prints);roll(s,dir);assert.deepEqual(s.prints,old);for(const e of advance(s,8))observed.add(e);assert.ok(s.prints.length<=MAX_PRINTS);assert.ok(s.trail.length<=128);
 }
 if(observed.size===3)allFriends++;
 const events=advance(s,30);maxEvents=Math.max(maxEvents,events.length);assert.ok(events.length<20);if(Math.hypot(s.ball.vx,s.ball.vz)<.12)stopped++;
}
assert.ok(matched>=90&&differentEndpoints>=30&&differentReplies>=8);assert.ok(allFriends>=12);assert.equal(stopped,27);
// Repeat the Overseer's 30 terrain-only interventions, and add matched
// directional push trials: comparing causal effects, not scoring play value.
let shapeOnly=0,shapeDisplacement=0,pushReplies=0,pushDisplacement=0;const byStart=[];
for(const t of [0,1,3,6,12]){const start=initial();advance(start,t);let sr=0,sd=0,pr=0,pd=0;
 for(let i=0;i<3;i++)for(const d of [-.45,.45]){const a=structuredClone(start),b=structuredClone(start);change(a,i,a.land[i]+d);let y=advance(a,3),n=advance(b,3);if(y.join()!==n.join())sr++;if(Math.hypot(a.ball.x-b.ball.x,a.ball.z-b.ball.z)>.25)sd++;
  for(const dir of [-1,1]){const a=structuredClone(start),b=structuredClone(start);change(a,i,a.land[i]+d);roll(a,dir);roll(b,dir);const y=advance(a,3),n=advance(b,3);if(y.join()!==n.join())pr++;if(Math.hypot(a.ball.x-b.ball.x,a.ball.z-b.ball.z)>.25)pd++;}}
 shapeOnly+=sr;shapeDisplacement+=sd;pushReplies+=pr;pushDisplacement+=pd;byStart.push({t,shapeReplies:sr,shapeEndpoints:sd,pushReplies:pr,pushEndpoints:pd});
}
assert.ok(pushDisplacement>=30&&pushReplies>=8);
console.log(JSON.stringify({derivativeCases,matchedMemoryTrials:matched,memoryChangesReplyOrder:differentReplies,memoryMovesEndpointOverQuarterUnit:differentEndpoints,meanDisplacement:meanDisplacement/matched,maxDisplacement,allFriendsAfterFourPushes:allFriends,settledAfterThirtySeconds:stopped,maxLateReplyEvents:maxEvents,shapeOnly:{trials:30,differentReplies:shapeOnly,differentEndpoints:shapeDisplacement},matchedShapeAndPush:{trials:60,differentReplies:pushReplies,differentEndpoints:pushDisplacement},byStart,examples},null,2));
