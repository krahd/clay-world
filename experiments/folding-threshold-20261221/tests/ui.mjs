// API-double qualification of actual authored event handlers; not browser or WebGL QA.
import fs from 'node:fs';import assert from 'node:assert/strict';
import {mount} from '../src/app.mjs';
const T=await import('data:text/javascript;base64,'+fs.readFileSync(new URL('../vendor/three.module.min.js',import.meta.url)).toString('base64'));
class Element {
 constructor(id=''){this.id=id;this.listeners={};this.captured=new Set();this.children=[];this.dataset={};this.style={};this.attributes={};this.hidden=false;this.disabled=false;this.textContent='';}
 addEventListener(name,fn){(this.listeners[name]??=[]).push(fn)}
 emit(name,e={}){for(const f of this.listeners[name]??[])f(e)}
 click(){if(!this.disabled)this.emit('click')}
 append(e){this.children.push(e)}
 replaceChildren(...e){this.children=e}
 setAttribute(k,v){this.attributes[k]=v}
 querySelector(sel){const m=sel.match(/data-action="(.+)"/);return this.children.find(e=>e.dataset.action===m?.[1]);}
 getBoundingClientRect(){return {left:0,top:0,width:800,height:500}}
 setPointerCapture(id){this.captured.add(id)}
 hasPointerCapture(id){return this.captured.has(id)}
 releasePointerCapture(id){if(this.captured.delete(id))this.emit('lostpointercapture',{pointerId:id})}
 focus(){this.focused=true}
}
function environment(reduced=true){const doc=new Element('document'),win=new Element('window');const elems=Object.fromEntries(['stage','world','status','actions','room-title','fallback','moon-status','sound','motion','hint','fallback-moon','fallback-marks','fallback-friend','fallback-echo'].map(x=>[x,new Element(x)]));doc.getElementById=x=>elems[x];doc.createElement=()=>new Element();win.matchMedia=()=>({matches:reduced});win.ResizeObserver=class{observe(){}disconnect(){}};let timer=0;win.setTimeout=()=>++timer;win.clearTimeout=()=>{};const frames=new Map();win.requestAnimationFrame=f=>{const id=++timer;frames.set(id,f);return id};win.cancelAnimationFrame=id=>frames.delete(id);const tick=t=>{const pending=[...frames.values()];frames.clear();pending.forEach(f=>f(t));};let resumed;const osc=[];class AudioContext{constructor(){this.currentTime=0;this.state='suspended'}resume(){return new Promise(resolve=>{resumed=()=>{this.state='running';resolve()}})}close(){return Promise.resolve()}createOscillator(){const o={frequency:{},connect(){},disconnect(){},start(){osc.push(o)},stop(){}};return o}createGain(){return {gain:{setValueAtTime(){},exponentialRampToValueAtTime(){}},connect(){},disconnect(){}}}}win.AudioContext=AudioContext;return {doc,win,elems,osc,frames,tick,resume:()=>resumed?.(),click:id=>elems.actions.children.find(x=>x.dataset.action===id).click()};}
class RendererDouble{setPixelRatio(){}setSize(){}render(s,c){assert.equal(s.isScene,true);assert.equal(c.isCamera,true);s.updateMatrixWorld(true);}dispose(){}}
let e=environment();let p=mount({...T,WebGLRenderer:RendererDouble},e.doc,e.win);assert.equal(e.elems.world.hidden,false);assert.equal(e.elems['moon-status'].textContent,'Round moon · No notes yet');
// use actual renderer-facing pointer handlers and actual geometry projection to select visible objects.
function at(id){for(const m of p.play.view.all){if(m.userData.action!==id)continue;const v=m.getWorldPosition(new T.Vector3()).project(p.play.view.camera);if(p.play.pick([v.x,v.y])===id)return {clientX:(v.x+1)*400,clientY:(1-v.y)*250,button:0,pointerId:1,pointerType:'touch'};}throw Error('no pointer target '+id);}
function tap(id){const a=at(id);e.elems.world.emit('pointerdown',a);e.elems.world.emit('pointerup',a);}
const a=at('shape');e.elems.world.emit('pointerdown',a);e.elems.world.emit('pointerup',{...a,clientX:a.clientX+40});assert.equal(p.play.state.shape,0);tap('shape');assert.equal(p.play.state.shape,1);tap('go1');assert.equal(p.play.state.room,1);assert.equal(e.elems['room-title'].textContent,'The singing throat');e.elems.sound.click();tap('note2');assert.deepEqual(p.play.state.notes,[2]);tap('go2');e.resume();await Promise.resolve();await Promise.resolve();assert.equal(e.osc.length,0,'stale suspended audio must not play after travel');
e.click('go1');assert.equal(e.elems['room-title'].focused,true);e.click('note0');e.click('note1');assert.deepEqual(p.play.state.notes,[2,0,1]);e.click('go2');e.click('reveal');assert.equal(p.play.state.angle,1);assert.equal(e.elems['fallback-echo'].style.transform,'none');assert.match(e.elems['fallback-echo'].textContent,/Skate.*2 of 6 directions/);e.click('undo');assert.equal(p.play.state.angle,0);e.click('go0');assert.equal(p.play.state.shape,1);e.win.emit('pagehide',{persisted:true});e.win.emit('pageshow');e.click('shape');assert.equal(p.play.state.shape,2);e.win.emit('pagehide',{persisted:false});
console.log('Pointer down/up, rejection of drag, direct doorway, keyboard-equivalent buttons, delayed audio cancellation, focus, undo, page restoration: passed.');
e=environment();p=mount({...T,WebGLRenderer:class{constructor(){throw Error('no GL')}}},e.doc,e.win);assert.equal(e.elems.fallback.hidden,false);assert.equal(e.elems.world.hidden,true);e.click('go2');e.click('reveal');assert.equal(p.play.state.room,2);assert.equal(e.elems['fallback-echo'].hidden,false);e.click('go1');e.click('note1');assert.deepEqual(p.play.state.notes,[1]);assert.equal(e.elems['fallback-marks'].children[0].textContent,'Middle');e.click('go0');assert.deepEqual(p.play.state.notes,[1]);e.win.emit('pagehide',{persisted:false});console.log('WebGL unavailable: accessible equivalent journey preserves object and note: passed.');

// Non-reduced motion: the outgoing room is retained until the material seam;
// buttons and canvas can interrupt without stale actions or retained geometry.
e=environment(false);let shown=[];class TraceRenderer extends RendererDouble{render(s,c){super.render(s,c);shown.push(s);}}
p=mount({...T,WebGLRenderer:TraceRenderer},e.doc,e.win);let source=p.play.view,sourceRest=source.moonRig.position.clone();e.click('go1');assert.equal(p.play.previousView,source);assert.equal(shown.at(-1),source.scene);assert.ok(e.frames.size);e.tick(0);e.tick(340);assert.ok(source.moonRig.position.distanceTo(sourceRest)>.2);assert.equal(shown.at(-1),source.scene);e.click('go2');assert.equal(p.play.state.room,2);assert.notEqual(p.play.previousView,source);e.tick(400);e.tick(1025);assert.equal(p.play.previousView,null);assert.equal(shown.at(-1),p.play.view.scene);assert.ok(e.frames.size);e.tick(1650);assert.equal(e.frames.size,0);const landed=p.play.view.moonRig.position.clone();p.play.view.settle();assert.ok(landed.equals(p.play.view.moonRig.position));assert.equal(p.play.view.camera.zoom,1);
e.click('go1');const point=at('go0');e.elems.world.emit('pointerdown',point);assert.equal(e.frames.size,0);assert.equal(p.play.previousView,null);e.elems.world.emit('pointerup',point);assert.equal(p.play.state.room,1,'skip tap cannot select a hidden room object');tap('go0');assert.equal(p.play.state.room,0);e.win.emit('pagehide',{persisted:false});assert.equal(p.play.previousView,null);assert.equal(e.frames.size,0);console.log('Normal-motion two-room passage, midpoint release, interruption, canvas skip, next tap and settled transform: passed.');
// Mixed input: a press belongs to the scene that existed at pointerdown.
e=environment(false);p=mount({...T,WebGLRenderer:RendererDouble},e.doc,e.win);
let start=at('shape');e.elems.world.emit('pointerdown',start);e.click('shape');
assert.equal(p.play.state.shape,1);e.elems.world.emit('pointerup',start);
assert.equal(p.play.state.shape,1,'stale pointer must not edit a new scene');
start=at('shape');e.elems.world.emit('pointerdown',start);
e.elems.world.emit('pointermove',{...start,clientX:start.clientX+45});e.elems.world.emit('pointermove',start);e.elems.world.emit('pointerup',start);
assert.equal(p.play.state.shape,1,'drag away and back is not a tap');
start=at('shape');e.elems.world.emit('pointerdown',start);e.elems.world.emit('pointercancel',{pointerId:2});e.elems.world.emit('pointerleave',{pointerId:2});e.elems.world.emit('pointerup',start);
assert.equal(p.play.state.shape,2,'unrelated pointer cannot cancel the primary tap');
start=at('shape');e.elems.world.emit('pointerdown',{...start,isPrimary:false});e.elems.world.emit('pointerup',start);
assert.equal(p.play.state.shape,2,'secondary pointer is not a new primary tap');
start=at('shape');e.elems.world.emit('pointerdown',start);e.elems.world.emit('pointerup',{...start,button:2});
assert.equal(p.play.state.shape,2,'secondary button release must not edit');
tap('go1');assert.equal(e.elems['room-title'].focused,true,'physical door also moves focus to the new room');e.win.emit('pagehide',{persisted:false});
console.log('Mixed input, drag excursion, pointer identity, button identity and physical doorway focus: passed.');

// Context loss does not discard the state or permanently abandon a recoverable renderer.
let renders=0,disposals=0,fail=false;
class RestorableRenderer extends RendererDouble{render(s,c){if(fail)throw Error('render failure');renders++;super.render(s,c);}dispose(){disposals++;}}
e=environment(false);p=mount({...T,WebGLRenderer:RestorableRenderer},e.doc,e.win);e.click('shape');e.click('go1');e.click('note2');
let prevented=false;e.elems.world.emit('webglcontextlost',{preventDefault(){prevented=true;}});assert.ok(prevented);assert.equal(disposals,0);assert.equal(e.elems.world.hidden,true);assert.equal(e.elems.fallback.hidden,false);assert.equal(e.frames.size,0);
let lostRenders=renders;e.click('note0');e.click('go2');e.click('reveal');assert.equal(renders,lostRenders,'no rendering while context is lost');assert.deepEqual(p.play.state.notes,[2,0]);assert.equal(p.play.state.angle,1);
e.elems.world.emit('webglcontextrestored');assert.equal(e.elems.world.hidden,false);assert.equal(e.elems.fallback.hidden,true);assert.ok(renders>lostRenders);assert.equal(p.play.state.shape,1);assert.deepEqual(p.play.state.notes,[2,0]);
e.elems.world.emit('webglcontextlost',{preventDefault(){}});fail=true;e.elems.world.emit('webglcontextrestored');assert.equal(e.elems.world.hidden,true);assert.equal(e.elems.fallback.hidden,false);e.click('undo');assert.equal(p.play.state.angle,0);
fail=false;e.elems.world.emit('webglcontextrestored');assert.equal(e.elems.world.hidden,false);e.win.emit('pagehide',{persisted:false});assert.equal(disposals,1);let endRenders=renders;e.elems.world.emit('webglcontextrestored');assert.equal(renders,endRenders,'destroyed page must not restore');
console.log('Context loss, state edits during loss, successful/failed restoration and disposal: passed.');
// Synchronous renderer failure mid-arrival must cancel the animation loop.
e=environment(false);p=mount({...T,WebGLRenderer:RestorableRenderer},e.doc,e.win);e.click('go1');e.tick(0);assert.ok(e.frames.size);fail=true;e.tick(340);assert.equal(e.frames.size,0);assert.equal(e.elems.fallback.hidden,false);e.click('note1');assert.deepEqual(p.play.state.notes,[1]);assert.equal(e.frames.size,0);fail=false;e.win.emit('pagehide',{persisted:false});console.log('Mid-frame rendering failure stops animation and preserves controls: passed.');
// Direct manipulation deliberately changes the previous drag contract only for
// the physical moon: live preview is not a history edit, release is one edit.
e=environment(false);p=mount({...T,WebGLRenderer:RendererDouble},e.doc,e.win);
let mouldStart=at('shape');e.elems.world.emit('pointerdown',mouldStart);let pull={...mouldStart,clientY:mouldStart.clientY-95};e.elems.world.emit('pointermove',pull);
assert.equal(p.play.state.shape,0);assert.equal(p.play.state.history.length,0);assert.ok(p.play.view.moon.scale.y>1.25);e.elems.world.emit('pointerup',pull);
assert.equal(p.play.state.shape,2);assert.equal(p.play.state.history.length,1);e.click('undo');assert.equal(p.play.state.shape,0);
mouldStart=at('shape');e.elems.world.emit('pointerdown',mouldStart);pull={...mouldStart,clientX:mouldStart.clientX+95};e.elems.world.emit('pointermove',pull);assert.ok(p.play.view.moon.scale.y<.7);e.elems.world.emit('pointercancel',{pointerId:2});assert.ok(p.play.view.moon.scale.y<.7);e.elems.world.emit('pointerup',pull);assert.equal(p.play.state.shape,1);assert.equal(p.play.state.history.length,1);
mouldStart=at('shape');e.elems.world.emit('pointerdown',mouldStart);pull={...mouldStart,clientY:mouldStart.clientY-95};e.elems.world.emit('pointermove',pull);assert.ok(p.play.view.moon.scale.y>.9);e.elems.world.emit('pointercancel',{pointerId:1});assert.equal(p.play.state.shape,1);assert.equal(p.play.view.moon.scale.y,.59);assert.equal(p.play.state.history.length,1);
mouldStart=at('shape');e.elems.world.emit('pointerdown',mouldStart);e.elems.world.emit('pointermove',{...mouldStart,clientY:mouldStart.clientY-95});e.click('go1');e.elems.world.emit('pointerup',mouldStart);assert.equal(p.play.state.room,1);assert.equal(p.play.state.shape,1);assert.equal(p.play.state.history.length,1);e.click('go2');assert.equal(p.play.state.shape,1);assert.match(e.elems['fallback-echo'].textContent,/Skate/);e.win.emit('pagehide',{persisted:false});
console.log('Direct clay preview, one-edit release, undo, unrelated cancellation, actual cancellation, interruption by doorway, and night consequence: passed.');

// Crossing a diagonal cannot snap the moon and Dog between opposite forms.
e=environment(false);p=mount({...T,WebGLRenderer:RendererDouble},e.doc,e.win);
const diagonal=at('shape');e.elems.world.emit('pointerdown',diagonal);
const near={...diagonal,clientX:diagonal.clientX+100,clientY:diagonal.clientY-84.99};
e.elems.world.emit('pointermove',near);
const moonBefore=p.play.view.moon.scale.clone(),dogBefore=p.play.view.friend.scale.clone();
const across={...near,clientY:diagonal.clientY-85};e.elems.world.emit('pointermove',across);
assert.ok(p.play.view.moon.scale.distanceTo(moonBefore)<.001,'moon must deform continuously across diagonal');
assert.ok(p.play.view.friend.scale.distanceTo(dogBefore)<.001,'Dog must mirror the same continuous gesture');
assert.equal(p.play.state.history.length,0);e.elems.world.emit('pointerup',across);
assert.equal(p.play.state.shape,0);assert.equal(p.play.state.history.length,0,'neutral diagonal must not add an edit');
e.win.emit('pagehide',{persisted:false});console.log('Continuous diagonal moulding and mirrored Dog, neutral release without history: passed.');

// The moon is a held object, not a hover target. Mouse drags must survive
// leaving the canvas; loss of capture must instead roll back transient clay.
e=environment(false);p=mount({...T,WebGLRenderer:RendererDouble},e.doc,e.win);
const world=e.elems.world, held=at('shape');
world.emit('pointerdown',{...held,pointerType:'mouse'});
assert.ok(world.hasPointerCapture(1),'moon press must capture the physical pointer');
world.emit('pointermove',{...held,clientY:held.clientY-90,pointerType:'mouse'});
assert.ok(p.play.view.moon.scale.y>1.25);
world.emit('pointerleave',{pointerId:1});
assert.ok(p.play.view.moon.scale.y>1.25,'captured movement does not cancel at the stage boundary');
world.emit('pointerup',{...held,clientY:-40,pointerType:'mouse'});
assert.equal(p.play.state.shape,2);assert.equal(p.play.state.history.length,1);
assert.equal(world.hasPointerCapture(1),false);
e.click('undo');const heldAgain=at('shape');world.emit('pointerdown',heldAgain);
world.emit('pointermove',{...heldAgain,clientX:heldAgain.clientX+95});
world.releasePointerCapture(1);
assert.equal(p.play.state.shape,0);assert.equal(p.play.view.moon.scale.y,1);assert.equal(p.play.state.history.length,0);
world.emit('pointerup',heldAgain);assert.equal(p.play.state.shape,0,'lost capture cannot commit a later release');
for(const interrupt of [()=>e.click('go1'),()=>e.elems.motion.click(),()=>e.win.emit('blur'),()=>e.win.emit('pageshow'),()=>world.emit('webglcontextlost',{preventDefault(){}})]){
 if(p.play.state.room!==0){e.click('go0');e.tick(1000);e.tick(2250);}
 const a=at('shape');world.emit('pointerdown',a);assert.ok(world.hasPointerCapture(1));
 interrupt();assert.equal(world.hasPointerCapture(1),false,'state interruption releases the physical pointer');
 world.emit('pointerup',a);assert.equal(p.play.state.shape,0);
}
e.win.emit('pagehide',{persisted:false});
console.log('Held moon boundary release, lost capture rollback and capture release on mixed-input interruptions: passed.');

// Failed capture (e.g. a pointer already cancelled by the browser) preserves
// the previous boundary-cancel behaviour. A missing mouse release is not a tap.
e=environment(false);p=mount({...T,WebGLRenderer:RendererDouble},e.doc,e.win);
const wc=e.elems.world, a0=at('shape');wc.setPointerCapture=()=>{throw Error('pointer no longer active');};
wc.emit('pointerdown',a0);wc.emit('pointermove',{...a0,clientY:a0.clientY-100});wc.emit('pointerleave',{pointerId:1});
assert.equal(p.play.view.moon.scale.y,1);wc.emit('pointerup',a0);assert.equal(p.play.state.history.length,0);
wc.setPointerCapture=Element.prototype.setPointerCapture;wc.emit('pointerdown',{...a0,pointerType:'mouse'});
wc.emit('pointermove',{...a0,pointerType:'mouse',buttons:1,clientY:a0.clientY-100});
wc.emit('pointermove',{...a0,pointerType:'mouse',buttons:0});assert.equal(wc.hasPointerCapture(1),false);assert.equal(p.play.view.moon.scale.y,1);
wc.emit('pointerup',a0);assert.equal(p.play.state.history.length,0);tap('shape');assert.equal(p.play.state.shape,1);
e.win.emit('pagehide',{persisted:false});console.log('Capture failure, missing mouse release and subsequent fresh tap: passed.');
