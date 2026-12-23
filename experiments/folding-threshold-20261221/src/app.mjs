import {createPlay} from './controller.mjs';
import {PITCH,NOTES,SHAPES,NIGHT_ANIMALS,NIGHT_VERBS,mouldValue,mouldShape} from './model.mjs';
// THREE is supplied by the offline packager. No external fetches, storage or audio input.
export function mount(T,doc=document,win=window){
 const $=id=>doc.getElementById(id), stage=$('stage'),canvas=$('world'),status=$('status'),controls=$('actions'),title=$('room-title'),fallback=$('fallback'),summary=$('moon-status'),soundButton=$('sound'),motionButton=$('motion');
 let renderer=null,nativeReady=false,play,context=null,voices=new Set(),sound=false,reduced=win.matchMedia('(prefers-reduced-motion: reduce)').matches,anim=0,poseTimer=0,pointer=null,room=-1,disposed=false,audioEpoch=0,arriving=false;
 function cancelSound(){audioEpoch++;for(const v of voices){try{v.stop();}catch{}}voices.clear();}
 function sing(notes){if(!sound||!notes?.length)return;try{context??=new (win.AudioContext||win.webkitAudioContext)();const ctx=context;cancelSound();const epoch=audioEpoch;const playNotes=()=>{if(!sound||disposed||epoch!==audioEpoch)return;notes.slice(0,3).forEach((n,i)=>{const o=ctx.createOscillator(),g=ctx.createGain(),now=ctx.currentTime+.03+i*.20;o.type='sine';o.frequency.value=PITCH[n];g.gain.setValueAtTime(.0001,now);g.gain.exponentialRampToValueAtTime(.075,now+.028);g.gain.exponentialRampToValueAtTime(.0001,now+.42);o.connect(g);g.connect(ctx.destination);voices.add(o);o.onended=()=>{voices.delete(o);o.disconnect();g.disconnect();};o.start(now);o.stop(now+.45);});};if(ctx.state==='suspended')ctx.resume().then(playNotes).catch(()=>{});else playNotes();}catch{status.textContent='Sound is unavailable. The clay still shows each note.';}}
 // Clear first: releasePointerCapture may itself dispatch lostpointercapture.
 function detachPointer(){const old=pointer;pointer=null;if(old){try{if(canvas.hasPointerCapture(old.pid))canvas.releasePointerCapture(old.pid);}catch{}}return old;}
 function fallbackView(message){nativeReady=false;canvas.hidden=true;fallback.hidden=false;status.textContent=message;}
 function render(view=play.view){if(!nativeReady||disposed)return false;try{renderer.render(view.scene,view.camera);return true;}catch{detachPointer();stopPose();fallbackView('The 3D view stopped. Your clay is still here.');return false;}}
 function stopPose(){if(anim)win.cancelAnimationFrame(anim);anim=0;arriving=false;if(poseTimer)win.clearTimeout(poseTimer);poseTimer=0;if(play){play.releasePrevious();play.view.restPerformance();play.view.settle();}}
 function pose(effect){stopPose();if(!effect.pose){render();return;}const view=play.view;let start=null;const set=(phase,k)=>view.perform(effect,phase,k);if(reduced){set(.25,1);if(!render())return;poseTimer=win.setTimeout(()=>{if(play.view===view){stopPose();render();}},550);return;}
 const tick=t=>{if(disposed||play.view!==view)return;start??=t;const elapsed=t-start;if(elapsed>=1000){stopPose();render();return;}set(elapsed/1000,Math.sin(Math.PI*elapsed/1000));if(!render())return;anim=win.requestAnimationFrame(tick);};anim=win.requestAnimationFrame(tick);}
 // Both tableaux are retained only for one reversible crossing. A shared
 // clay throat hides the spatial fold; reduced motion changes rooms immediately.
 function arrival(from){const view=play.view,old=play.previousView,to=play.state.room;
  if(reduced||!nativeReady||!old){stopPose();render();return;}arriving=true;
  if(!old.passage(to,0)||!render(old))return;
  let start=null;const tick=t=>{if(disposed||play.view!==view||!arriving)return;start??=t;const p=Math.min(1,(t-start)/1250);
   if(p<.5){old.passage(to,p*2);if(!render(old))return;}
   else{play.releasePrevious();view.passage(from,(1-p)*2);if(!render(view))return;}
   if(p>=1){stopPose();render();return;}anim=win.requestAnimationFrame(tick);
  };anim=win.requestAnimationFrame(tick);
 }
 function updateFallback(){const s=play.state;fallback.dataset.room=String(s.room);$('fallback-moon').dataset.shape=String(s.shape);$('fallback-marks').replaceChildren(...s.notes.map(n=>{const el=doc.createElement('span');el.className='mark mark'+n;el.textContent=NOTES[n];return el;}));$('fallback-friend').textContent=play.room.friend;$('fallback-echo').hidden=s.room!==2;$('fallback-echo').style.transform='none';$('fallback-echo').dataset.shape=String(s.shape);$('fallback-echo').textContent=`${NIGHT_ANIMALS[s.shape]} ${NIGHT_VERBS[s.shape]}. Lantern: ${s.angle+1} of 6 directions.`;}
 function update(){if(room!==play.state.room){room=play.state.room;title.textContent=play.room.title;$('hint').textContent=play.room.hint;controls.replaceChildren();for(const [id,label] of play.actions){const b=doc.createElement('button');b.type='button';b.dataset.action=id;b.className=id.startsWith('go')?'door':id==='undo'?'undo':'object';b.textContent=label;b.addEventListener('click',()=>doAction(id));controls.append(b);}}summary.textContent=play.description;const undo=controls.querySelector('[data-action="undo"]');if(undo)undo.disabled=!play.state.history.length;updateFallback();}
 function effect(e,travelled){status.textContent=e.message;if(travelled){detachPointer();cancelSound();}sing(e.notes);}
 function doAction(id){if(disposed)return null;detachPointer();const before=play.state.room;stopPose();const e=play.act(id,nativeReady&&!reduced);update();if(before!==play.state.room){arrival(before);title.focus({preventScroll:true});}else{render();if(e&&nativeReady)pose(e);}return e;}
 const size=()=>{const rect=stage.getBoundingClientRect();return [Math.max(1,rect.width),Math.max(1,rect.height)];};
 const [w,h]=size();play=createPlay(T,w/h,effect);
 try{renderer=new T.WebGLRenderer({canvas,antialias:true,alpha:false});renderer.setPixelRatio(Math.min(win.devicePixelRatio||1,2));renderer.setSize(w,h,false);renderer.outputColorSpace=T.SRGBColorSpace;renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.0;nativeReady=true;if(render()){fallback.hidden=true;canvas.hidden=false;}}catch(e){renderer?.dispose();renderer=null;fallbackView('3D is unavailable here. The clay and the room controls still work.');}
 function resize(){if(disposed)return;detachPointer();stopPose();const [w,h]=size();play.resize(w/h);if(nativeReady)renderer.setSize(w,h,false);render();}
 const observer=new win.ResizeObserver(resize);observer.observe(stage);
 function coords(e){const r=canvas.getBoundingClientRect();return [2*(e.clientX-r.left)/r.width-1,1-2*(e.clientY-r.top)/r.height];}
 canvas.addEventListener('pointerdown',e=>{if(!nativeReady||pointer||e.button!==0||e.isPrimary===false)return;if(arriving){stopPose();render();return;}const id=play.pick(coords(e));if(id){pointer={pid:e.pointerId,x:e.clientX,y:e.clientY,id,moulding:false,shape:play.state.shape};if(id==='shape'){try{canvas.setPointerCapture(e.pointerId);}catch{}}}});
 canvas.addEventListener('pointerup',e=>{if(pointer?.pid!==e.pointerId)return;const old=detachPointer();if(old.moulding){if(e.button===0){const [w,h]=size(),q=mouldValue(old.shape,e.clientX-old.x,e.clientY-old.y,Math.min(w,h));doAction('mould'+mouldShape(q));}else{stopPose();render();}return;}if(e.button===0&&Math.hypot(e.clientX-old.x,e.clientY-old.y)<=18&&play.pick(coords(e))===old.id)doAction(old.id);});
 const clearPointer=()=>{const frozen=detachPointer()?.moulding;if(frozen){stopPose();render();}};const cancelPointer=e=>{if(pointer?.pid===e.pointerId)clearPointer();};canvas.addEventListener('pointercancel',cancelPointer);canvas.addEventListener('lostpointercapture',cancelPointer);canvas.addEventListener('pointerleave',e=>{if(!canvas.hasPointerCapture?.(e.pointerId))cancelPointer(e);});
 canvas.addEventListener('pointermove',e=>{
  if(pointer?.pid===e.pointerId&&e.pointerType==='mouse'&&typeof e.buttons==='number'&&!(e.buttons&1))clearPointer();
  if(pointer?.pid===e.pointerId){const dx=e.clientX-pointer.x,dy=e.clientY-pointer.y;if(pointer.id==='shape'&&play.state.room===0&&(pointer.moulding||Math.hypot(dx,dy)>18)){
   if(!pointer.moulding){stopPose();pointer.moulding=true;}
   const [w,h]=size();play.view.previewMould(mouldValue(pointer.shape,dx,dy,Math.min(w,h)));render();
  }else if(Math.hypot(dx,dy)>18)clearPointer();}
  if(nativeReady&&e.pointerType==='mouse')canvas.style.cursor=arriving?'pointer':pointer?.moulding?'grabbing':play.pick(coords(e))?'pointer':'default';
 });
 // Three.js owns the context-restoration machinery. Do not dispose the renderer
 // on loss: its restoration listener must remain attached while controls stay usable.
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();if(disposed)return;detachPointer();stopPose();fallbackView('The 3D view stopped. Your clay is still here.');});
 canvas.addEventListener('webglcontextrestored',()=>{if(disposed||!renderer||nativeReady)return;try{const [w,h]=size();play.resize(w/h);renderer.setSize(w,h,false);nativeReady=true;if(render()){canvas.hidden=false;fallback.hidden=true;status.textContent='The 3D room is back. Your clay is unchanged.';}}catch{fallbackView('The 3D room is still unavailable. Your clay is unchanged.');}});
 soundButton.addEventListener('click',()=>{sound=!sound;soundButton.textContent=sound?'Sound on':'Sound off';soundButton.setAttribute('aria-pressed',String(sound));if(!sound)cancelSound();});
 const motionLabel=()=>{motionButton.textContent=reduced?'Motion still':'Motion gentle';motionButton.setAttribute('aria-pressed',String(reduced));};
 motionButton.addEventListener('click',()=>{reduced=!reduced;detachPointer();stopPose();render();motionLabel();});motionLabel();
 win.addEventListener('blur',clearPointer);
 const hidden=()=>{if(doc.hidden){clearPointer();stopPose();cancelSound();render();}};doc.addEventListener('visibilitychange',hidden);
 win.addEventListener('pagehide',e=>{clearPointer();stopPose();cancelSound();if(e.persisted)return;disposed=true;observer.disconnect();context?.close().catch(()=>{});play.dispose();renderer?.dispose();});win.addEventListener('pageshow',()=>{if(!disposed)resize();});
 update();return {play,doAction};
}
