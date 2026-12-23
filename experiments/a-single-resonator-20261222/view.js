(()=>{
const V=Voices,score=SCORE,stage=document.querySelector('#stage'),cv=document.querySelector('#overlay'),g=cv.getContext('2d'),radius=document.querySelector('#radius'),listen=document.querySelector('#listen'),reverse=document.querySelector('#reverse'),status=document.querySelector('#status');
let r=+radius.value, phase=0, direction=1, playing=false, ctx=null, master=null, analyser=null, buffers=[], timer=null, anchorTime=0, anchorPhase=0, scheduledTime=0, active=new Set(), flash=[], frame=0, starting=false;
const current=()=>playing?anchorPhase+direction*Math.max(0,ctx.currentTime-anchorTime)/score.period:phase;
function resize(){let d=Math.min(2,devicePixelRatio||1),b=stage.getBoundingClientRect();cv.width=Math.max(1,Math.round(b.width*d));cv.height=Math.max(1,Math.round(b.height*d));draw();}
function point(rr,t){return [cv.width/2+rr*cv.width/2*Math.cos(t),cv.height/2+rr*cv.height/2*Math.sin(t)]}
function draw(){
  cancelAnimationFrame(frame);
  g.clearRect(0,0,cv.width,cv.height);const p=current(),t=p*V.TAU,ws=V.weights(score,r,p),[x,y]=point(r,t),scale=cv.width/700;
  // The moving reader has no permanent inscription; only the actual carved marks produce pulses.
  g.save();g.globalCompositeOperation='screen';
  const grad=g.createRadialGradient(x,y,0,x,y,17*scale);grad.addColorStop(0,'rgba(255,229,177,.52)');grad.addColorStop(.28,'rgba(255,195,112,.20)');grad.addColorStop(1,'rgba(255,170,72,0)');g.fillStyle=grad;g.fillRect(x-17*scale,y-17*scale,34*scale,34*scale);g.restore();
  for(let i=0;i<ws.length;i++)if(ws[i]>.04){let [a,b]=point(V.ringRadius(score.rings[i],p),t);g.strokeStyle=`rgba(252,234,202,${.13+.43*ws[i]})`;g.lineWidth=1.3*scale;g.beginPath();g.arc(a,b,3.3*scale,0,V.TAU);g.stroke()}
  g.fillStyle='#fff1cd';g.beginPath();g.arc(x,y,2.4*scale,0,V.TAU);g.fill();
  if(ctx&&playing){const now=ctx.currentTime;flash=flash.filter(e=>now-e.time<.52);for(const e of flash){let age=now-e.time;if(age<0)continue;let [a,b]=point(V.ringRadius(score.rings[e.i],e.at),e.at*V.TAU),alpha=e.level*(1-age/.52);g.strokeStyle=`rgba(255,224,169,${alpha*.8})`;g.lineWidth=1.6*scale;g.beginPath();g.arc(a,b,(3+22*age)*scale,0,V.TAU);g.stroke()}}
  cv.dataset.phase=p.toFixed(5);cv.dataset.radius=r.toFixed(3);cv.dataset.playing=String(playing);cv.dataset.direction=String(direction);if(playing)frame=requestAnimationFrame(draw);
}
function initAudio(){
  if(ctx)return;const AC=window.AudioContext||window.webkitAudioContext;if(!AC)throw Error('Audio unavailable');ctx=new AC();master=ctx.createGain();master.gain.value=0;analyser=ctx.createAnalyser();analyser.fftSize=2048;master.connect(analyser);analyser.connect(ctx.destination);
  buffers=score.rings.map((ring,i)=>ring.events.map(([phase])=>{let samples=V.voice(ring,i,ctx.sampleRate,phase),b=ctx.createBuffer(1,samples.length,ctx.sampleRate);b.copyToChannel(samples,0);return b}));
}
function schedule(){
  if(!playing)return;const end=ctx.currentTime+.11,start=Math.max(scheduledTime,ctx.currentTime-.012);if(end<=start)return;
  const a=anchorPhase+direction*(start-anchorTime)/score.period,b=anchorPhase+direction*(end-anchorTime)/score.period;
  for(const e of V.crossings(score,a,b)){
    const w=V.weights(score,r,e.at)[e.i];if(w<.003)continue;
    const time=anchorTime+(e.at-anchorPhase)*score.period/direction,at=Math.max(ctx.currentTime,time),src=ctx.createBufferSource(),gain=ctx.createGain(),pan=ctx.createStereoPanner();
    src.buffer=buffers[e.i][e.j];gain.gain.value=e.amp*w*.48;pan.pan.value=.48*Math.cos(e.at*V.TAU);src.connect(gain);gain.connect(pan);pan.connect(master);active.add(src);src.onended=()=>{active.delete(src);src.disconnect();gain.disconnect();pan.disconnect()};src.start(at);flash.push({...e,time:at,level:w*e.amp});
  }
  scheduledTime=end;
}
function stopSources(){for(const s of active){try{s.stop(ctx.currentTime+.035)}catch{}}active.clear();flash=[]}
function stop(){if(!playing)return;phase=current();playing=false;clearInterval(timer);timer=null;cancelAnimationFrame(frame);master.gain.cancelScheduledValues(ctx.currentTime);master.gain.setTargetAtTime(0,ctx.currentTime,.008);stopSources();listen.textContent='Listen';status.textContent='Paused';draw()}
async function start(){if(playing||starting)return;starting=true;listen.disabled=true;try{initAudio();await ctx.resume();if(ctx.state!=='running')throw Error('Audio did not start');anchorTime=ctx.currentTime+.035;anchorPhase=phase;scheduledTime=anchorTime;playing=true;master.gain.cancelScheduledValues(ctx.currentTime);master.gain.setTargetAtTime(.55,ctx.currentTime,.015);timer=setInterval(schedule,25);schedule();listen.textContent='Pause';status.textContent='Reading the object';draw()}catch(e){status.textContent='Audio could not start in this browser.';listen.textContent='Listen';console.error(e)}finally{starting=false;listen.disabled=false}}
listen.addEventListener('click',()=>playing?stop():start());reverse.addEventListener('click',()=>{const was=playing;if(was)stop();direction*=-1;reverse.setAttribute('aria-pressed',String(direction<0));status.textContent=direction<0?'Reverse reading':'Forward reading';if(was)start();else draw()});
function setRadius(v){r=V.clamp(v,+radius.min,+radius.max);radius.value=r.toFixed(3);if(!playing)draw()}
radius.addEventListener('input',()=>setRadius(+radius.value));let pointer=null;
function choose(e){const b=stage.getBoundingClientRect(),xx=(e.clientX-b.left-b.width/2)/(b.width/2),yy=(e.clientY-b.top-b.height/2)/(b.height/2);setRadius(Math.hypot(xx,yy))}
stage.addEventListener('pointerdown',e=>{if(pointer!==null||e.button!==0)return;pointer=e.pointerId;stage.setPointerCapture(pointer);choose(e)});stage.addEventListener('pointermove',e=>{if(pointer===e.pointerId)choose(e)});for(const k of ['pointerup','pointercancel','lostpointercapture'])stage.addEventListener(k,e=>{if(e.pointerId===pointer)pointer=null});
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});window.addEventListener('pagehide',stop);new ResizeObserver(resize).observe(stage);resize();
// No telemetry. An audio level is exposed only as a local read-only DOM diagnostic for qualification.
Object.defineProperty(cv,'audioLevel',{get(){if(!analyser)return 0;const b=new Float32Array(analyser.fftSize);analyser.getFloatTimeDomainData(b);return Math.sqrt(b.reduce((s,v)=>s+v*v,0)/b.length)}});
})();
