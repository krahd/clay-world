// Actual authored input handlers with real Three CPU scene and API doubles.
// Does not claim DOM layout, native pointer capture, WebGL or sound playback.
import assert from 'node:assert/strict';import fs from 'node:fs';import {mountRoom} from '../src/app.mjs';import {makeRoom} from '../src/scene.mjs';import {initial,height} from '../src/model.mjs';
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

// The model's finite ordered impressions must be legible without sound or a GPU.
// Still motion can contain several replies in a single action; do not retain only the last.
for(const fail of [true,false]){
 const k=harness(fail),state=k.app.state,el=k.els.get('impressions');
 assert.ok(el,'persistent impressions must exist in both presentation modes');
 assert.equal(el.textContent,'No impressions yet.');
 k.els.get('roll').emit('click');assert.deepEqual(state.prints.map(p=>p.kind),[0,1]);
 assert.equal(el.textContent,'Impressions: Dog’s pawprint; Flower’s blossom.');
 const writes=el.writes.length;k.draw();k.draw(1030);assert.equal(el.writes.length,writes,'no repeated live announcements on idle redraw');
 if(!fail){const c=k.els.get('world');c.emit('pointerdown',evt());c.emit('pointermove',evt(-85));c.emit('pointercancel',evt());assert.deepEqual(state.prints.map(p=>p.kind),[0,1]);assert.equal(el.writes.length,writes,'cancellation does not erase or repeat impressions');c.emit('webglcontextlost');assert.equal(el.textContent,'Impressions: Dog’s pawprint; Flower’s blossom.');}
 k.app.dispose();
}
// In flowing flat mode, preserve every reply even if several happen inside the
// old 1.3-second announcement throttle. Avoid announcing per simulation tick.
const flow=harness(true,false),fs0=flow.app.state,im=flow.els.get('impressions');
flow.draw(1000);for(let n=1;n<=250;n++)flow.draw(1000+60*n);
assert.deepEqual(fs0.prints.map(p=>p.kind),[1,0,2]);
assert.equal(im.textContent,'Impressions: Flower’s blossom; Dog’s pawprint; Monster’s grooves.');
assert.deepEqual(im.writes,['No impressions yet.','Impressions: Flower’s blossom.','Impressions: Flower’s blossom; Dog’s pawprint.','Impressions: Flower’s blossom; Dog’s pawprint; Monster’s grooves.']);
flow.els.get('roll').emit('click');assert.equal(im.textContent,'No impressions yet.');assert.equal(fs0.prints.length,0);
flow.app.dispose();
console.log('Persistent impressions: same ordered causal evidence in still/flowing, flat/native API-double paths; cancellation, context loss, phrase reset and announcement deduplication passed.');
