'use strict';
const Q=Quiet, N=SPEC.size, field=Uint8Array.from(atob(FIELD_DATA),c=>c.charCodeAt(0)), cv=document.querySelector('canvas'), ctx=cv.getContext('2d'), im=ctx.createImageData(N,N), data=im.data;
const marker=document.querySelector('.cursor'), begin=document.querySelector('#begin'), mute=document.querySelector('#mute'), status=document.querySelector('#status');
let time=0, amp=Q.target(0,null), playing=false, muted=false, held=null, pos=[.5,.5], pointer=null, keyHeld=false, audio=null, master, analyser, gains=[], last=performance.now(), lastRender=0;
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
function contact(){return held?Q.sample(field,N,...held):null;}
function showMarker(){marker.style.left=pos[0]*100+'%';marker.style.top=pos[1]*100+'%';marker.classList.toggle('held',!!held);cv.dataset.held=String(!!held);}
function render(){
  const w=amp.map(a=>a*a), sum=w.reduce((a,b)=>a+b,0), norm=Math.max(.025,sum);
  for(let k=0,j=0;k<field.length;k+=Q.stride,j+=4){
    const alpha=field[k];data[j+3]=alpha;if(!alpha)continue;
    let e=0;for(let i=0;i<Q.count;i++){const s=(field[k+4+i]-128)/126;e+=w[i]*s*s;}
    e/=norm;
    // Pigment collects where the same modal energy is weak. Not a fluid or dust simulation.
    const grain=field[k+11]/255, density=Math.exp(-e*22), dust=Q.clamp((density-(.16+.65*grain))*2.6,0,1)*Math.min(1,Math.sqrt(sum)*2.4)*(.20+.80*field[k+12]/255);
    const glint=(grain-.5)*14, d=dust*(.66+.24*grain);
    data[j]=field[k+1]*(1-d)+(217+glint)*d;
    data[j+1]=field[k+2]*(1-d)+(187+glint)*d;
    data[j+2]=field[k+3]*(1-d)+(155+glint)*d;
  }
  ctx.putImageData(im,0,0);cv.dataset.playing=String(playing);cv.dataset.held=String(!!held);cv.dataset.time=time.toFixed(4);cv.dataset.energy=Q.energy(amp).toFixed(7);cv.dataset.amplitudes=JSON.stringify(amp);sampleAudio();
}
function sampleAudio(){cv.audioLevel=0;
  if(analyser){const a=new Float32Array(512);analyser.getFloatTimeDomainData(a);cv.audioLevel=Math.sqrt(a.reduce((s,v)=>s+v*v,0)/a.length);}
}
async function initAudio(){if(audio)return;const A=window.AudioContext||window.webkitAudioContext;if(!A)throw Error('Web Audio unavailable');audio=new A();master=audio.createGain();master.gain.value=0;analyser=audio.createAnalyser();analyser.fftSize=512;master.connect(analyser);analyser.connect(audio.destination);
 for(let i=0;i<Q.count;i++){const o=audio.createOscillator(),g=audio.createGain(),p=audio.createStereoPanner();o.frequency.value=SPEC.modes[i].frequency;g.gain.value=0;p.pan.value=.22*Math.sin(i*2.1);o.connect(g);g.connect(p);p.connect(master);o.start();gains.push(g);}}
function audioUpdate(){if(!audio)return;const t=audio.currentTime;master.gain.setTargetAtTime(playing&&!muted?.35:0,t,.07);gains.forEach((g,i)=>g.gain.setTargetAtTime(amp[i]*.19,t,.055));}
function frame(now){const dt=Math.min(.1,Math.max(0,(now-last)/1000));last=now;if(playing){time+=dt;amp=Q.step(amp,time,contact(),dt);audioUpdate();}if(now-lastRender>(reduce?100:42)){if(playing)render();else sampleAudio();lastRender=now;}requestAnimationFrame(frame);}
begin.onclick=async()=>{if(playing){playing=false;begin.textContent='Continue';status.textContent='Still.';begin.setAttribute('aria-pressed','false');audioUpdate();render();return;}begin.disabled=true;try{await initAudio();await audio.resume();}catch(e){muted=true;mute.setAttribute('aria-pressed','true');mute.textContent='Unmute';status.textContent='Audio unavailable; visual work continues.';}begin.disabled=false;playing=true;begin.textContent='Still';begin.setAttribute('aria-pressed','true');if(!muted)status.textContent='Hold a point on the surface.';audioUpdate();};
mute.onclick=()=>{muted=!muted;mute.setAttribute('aria-pressed',String(muted));mute.textContent=muted?'Unmute':'Mute';audioUpdate();};
function point(e){const b=cv.getBoundingClientRect();return [Q.clamp((e.clientX-b.left)/b.width,0,1),Q.clamp((e.clientY-b.top)/b.height,0,1)];}
cv.addEventListener('pointerdown',e=>{if(pointer!==null)return;pos=point(e);if(!Q.sample(field,N,...pos))return;e.preventDefault();keyHeld=false;held=pos.slice();pointer=e.pointerId;cv.setPointerCapture(pointer);showMarker();});
cv.addEventListener('pointermove',e=>{if(pointer!==e.pointerId)return;pos=point(e);held=Q.sample(field,N,...pos)?pos.slice():null;showMarker();});
function release(e){if(e.pointerId!==pointer)return;pointer=null;held=null;showMarker();}for(const type of ['pointerup','pointercancel','lostpointercapture'])cv.addEventListener(type,release);
cv.addEventListener('keydown',e=>{let d={ArrowLeft:[-.035,0],ArrowRight:[.035,0],ArrowUp:[0,-.035],ArrowDown:[0,.035]}[e.key];if(d){e.preventDefault();pos=pos.map((x,i)=>Q.clamp(x+d[i],.04,.96));if(keyHeld)held=Q.sample(field,N,...pos)?pos.slice():null;}else if(e.code==='Space'){e.preventDefault();if(e.repeat)return;keyHeld=!keyHeld;held=keyHeld&&Q.sample(field,N,...pos)?pos.slice():null;}showMarker();});
function clear(){held=null;keyHeld=false;pointer=null;showMarker();}cv.addEventListener('blur',clear);window.addEventListener('blur',clear);document.addEventListener('visibilitychange',()=>{if(document.hidden){clear();if(playing){playing=false;begin.textContent='Continue';begin.setAttribute('aria-pressed','false');audioUpdate();}}});
showMarker();render();requestAnimationFrame(frame);
