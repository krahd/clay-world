// Actual authored input handlers with real Three CPU scene and API doubles.
// Does not claim DOM layout, native pointer capture, WebGL or sound playback.
import assert from 'node:assert/strict';import fs from 'node:fs';import {mountRoom} from '../src/app.mjs';import {makeRoom} from '../src/scene.mjs';import {initial,height,impressionDescription} from '../src/model.mjs';
const real=await import('data:text/javascript;base64,'+fs.readFileSync(new URL('../vendor/three.module.min.js',import.meta.url)).toString('base64'));
class Target{
 constructor(){this.listeners=new Map();this.attrs={};this.dataset={};this.style={setProperty:(k,v)=>this[k]=v};this.clientWidth=900;this.clientHeight=600;this.cap=null;this.hidden=false;this.writes=[];this._textContent='';}
 get textContent(){return this._textContent;} set textContent(v){this._textContent=v;this.writes.push(v);}
 addEventListener(n,f){if(!this.listeners.has(n))this.listeners.set(n,[]);this.listeners.get(n).push(f);} emit(n,e={}){for(const f of this.listeners.get(n)||[])f({preventDefault(){},...e});} setAttribute(k,v){this.attrs[k]=v;} getBoundingClientRect(){return {left:0,top:0,width:900,height:600};} setPointerCapture(id){this.cap=id;} hasPointerCapture(id){return this.cap===id;} releasePointerCapture(id){this.cap=null;this.emit('lostpointercapture',{pointerId:id});}
}
function harness(fail=false,still=true){const doc=new Target(),win=new Target(),els=new Map(),frames=new Map();let id=0,draws=0;doc.getElementById=k=>{if(!els.has(k))els.set(k,new Target());return els.get(k);};win.matchMedia=()=>({matches:still});win.requestAnimationFrame=f=>{frames.set(++id,f);return id;};win.cancelAnimationFrame=i=>frames.delete(i);win.devicePixelRatio=1;const T={...real,WebGLRenderer:class{constructor(){if(fail)throw Error('no webgl');}setSize(){}setPixelRatio(){}render(){draws++;}dispose(){}}};const app=mountRoom(T,doc,win);return {app,doc,win,els,draw(now=1000){const todo=[...frames.values()];frames.clear();for(const f of todo)f(now);},get draws(){return draws;}};}
const h=harness(),s=h.app.state,c=h.els.get('world'),v=makeRoom(real,initial(),1.5);const px=new real.Vector3(-2.35,height(s.land,-2.35,1.3),1.3).project(v.camera);v.dispose();const x=(px.x+1)*450,y=(1-px.y)*300;
const evt=(delta=0,extra={})=>({pointerId:7,isPrimary:true,pointerType:'touch',clientX:x,clientY:y+delta,button:0,buttons:1,...extra});
const before=[...s.land];c.emit('pointerdown',evt());assert.equal(c.cap,7);c.emit('pointermove',evt(-110));assert.ok(s.land[0]>before[0]);assert.equal(s.history.length,0);h.draw();assert.ok(h.draws>0);c.emit('pointercancel',evt());assert.deepEqual(s.land,before);assert.equal(c.cap,null);
c.emit('pointerdown',evt());c.emit('pointermove',evt(-95));c.emit('pointerup',evt(-95));assert.equal(s.history.length,1);assert.ok(s.land[0]>before[0]);assert.equal(c.cap,null);assert.ok(s.time>1.7);
h.els.get('undo').emit('click');assert.deepEqual(s.land,before);assert.equal(s.history.length,0);
// Keyboard and touch-equivalent buttons alter the exact same model.
h.els.get('down2').emit('click');assert.equal(s.land[2],before[2]-.45);h.els.get('up2').emit('click');assert.ok(Math.abs(s.land[2]-before[2])<1e-8);
const oldTime=s.time;h.els.get('roll').emit('click');assert.ok(s.time>oldTime+1.7);
// Lost capture/blur/visibility and mixed input restore preview without committing.
for(const mode of ['lostpointercapture','blur','visibilitychange']){const old=[...s.land],n=s.history.length;c.emit('pointerdown',evt());c.emit('pointermove',evt(90));if(mode==='blur')h.win.emit(mode);else if(mode==='visibilitychange')h.doc.emit(mode);else c.emit(mode,evt());assert.deepEqual(s.land,old);assert.equal(s.history.length,n);}
// Context loss routes to accessible controls, preserving committed clay.
c.emit('webglcontextlost');assert.equal(c.hidden,true);assert.equal(h.els.get('fallback').hidden,false);assert.equal(h.els.get('controls').open,true);h.els.get('up1').emit('click');assert.ok(s.land[1]>before[1]);h.app.dispose();
const f=harness(true);assert.equal(f.els.get('fallback').hidden,false);assert.equal(f.els.get('controls').open,true);f.els.get('down0').emit('click');assert.ok(f.app.state.land[0]<before[0]);f.draw();assert.equal(f.draws,0);f.app.dispose();
console.log('Controller: capture/preview/commit/undo, cancellation, buttons, still motion, context loss and no-WebGL fallback passed. API doubles; no native browser qualification.');

// Actual authored controller, same retained impressions in still and flowing,
// flat and native API-double paths. Readout never erases them on a gesture.
for(const fail of [true,false]){
 const k=harness(fail),state=k.app.state,el=k.els.get('impressions');
 assert.equal(el.textContent,'No impressions yet.');
 k.els.get('roll').emit('click');assert.ok(state.prints.length>0);
 assert.equal(el.textContent,impressionDescription(state));
 const writes=el.writes.length;k.draw();k.draw(1030);assert.equal(el.writes.length,writes,'no repeated live announcements on idle redraw');
 const marks=structuredClone(state.prints);
 if(!fail){const c=k.els.get('world');c.emit('pointerdown',evt());c.emit('pointermove',evt(-85));c.emit('pointercancel',evt());assert.deepEqual(state.prints,marks);assert.equal(el.writes.length,writes);c.emit('webglcontextlost');assert.equal(el.textContent,impressionDescription(state));}
 k.els.get('roll-right').emit('click');assert.ok(state.prints.length>0);assert.equal(el.textContent,impressionDescription(state));k.app.dispose();
}
const flow=harness(true,false),fs0=flow.app.state,im=flow.els.get('impressions');
flow.draw(1000);for(let n=1;n<=250;n++)flow.draw(1000+60*n);
assert.ok(fs0.prints.length>0);assert.equal(im.textContent,impressionDescription(fs0));
assert.ok(im.writes.length<=fs0.prints.length+1);
const retained=structuredClone(fs0.prints),writes=im.writes.length;
flow.els.get('roll').emit('click');assert.deepEqual(fs0.prints,retained);assert.equal(im.writes.length,writes);
flow.els.get('roll-right').emit('click');assert.ok(fs0.ball.vx>0);assert.deepEqual(fs0.prints,retained);flow.app.dispose();
// Direct pearl drag selects the same horizontal push as the buttons; cancellation is inert.
const drag=harness(false,false),ds=drag.app.state,dc=drag.els.get('world'),dv=makeRoom(real,ds,1.5),dp=dv.pearl.position.clone().project(dv.camera);dv.dispose();
const dx=(dp.x+1)*450,dy=(1-dp.y)*300,pe=(x=0)=>({pointerId:19,isPrimary:true,pointerType:'touch',clientX:dx+x,clientY:dy,button:0,buttons:1});
const saved=structuredClone(ds);dc.emit('pointerdown',pe());assert.equal(dc.cap,19);dc.emit('pointermove',pe(65));dc.emit('pointercancel',pe(65));assert.deepEqual(ds,saved);
dc.emit('pointerdown',pe());dc.emit('pointermove',pe(65));dc.emit('pointerup',pe(65));assert.ok(ds.ball.vx>0);dc.emit('pointerdown',pe());dc.emit('pointermove',pe(-65));dc.emit('pointerup',pe(-65));assert.ok(ds.ball.vx<0);drag.app.dispose();
console.log('Retained impressions: still/flowing and flat/native API-double paths, live-region deduplication, directional push and cancelled drag passed.');
