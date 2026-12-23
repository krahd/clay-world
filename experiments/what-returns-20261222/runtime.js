'use strict';
const M=Phrase, buttons=[...document.querySelectorAll('[data-pitch]')], status=document.querySelector('#status');
let ctx=null,bus=null,meter=null,notes=[],origin=null,phase='idle',generation=0,timers=[],voices=new Set(),audit=[],busy=false;
function show(p,message){phase=p;status.textContent=message;for(const b of buttons)b.setAttribute('aria-disabled',String(!['idle','capture'].includes(p)));}
function later(fn,ms,g){let id=setTimeout(()=>{if(g===generation)fn()},ms);timers.push(id);}
function cancel(){generation++;for(const t of timers)clearTimeout(t);timers=[];for(const s of voices){try{s.stop()}catch{}}voices.clear();notes=[];origin=null;audit=[];show('idle','Before the first note.');}
function setup(){if(ctx)return;const A=window.AudioContext||window.webkitAudioContext;if(!A)throw Error('No Web Audio');ctx=new A();bus=ctx.createGain();bus.gain.value=M.masterGain;meter=ctx.createAnalyser();meter.fftSize=2048;bus.connect(meter);meter.connect(ctx.destination);ctx.addEventListener('statechange',()=>{if(ctx.state!=='running'&&phase!=='idle')cancel()});}
function play(p,side,t){
  const s=ctx.createBufferSource(),raw=M.sound(p,side,ctx.sampleRate),buf=ctx.createBuffer(1,raw.length,ctx.sampleRate);buf.copyToChannel(raw,0);s.buffer=buf;
  const pan=ctx.createStereoPanner();pan.pan.value=side?.78:-.74;s.connect(pan);pan.connect(bus);voices.add(s);
  const rec={pitch:p,side,t,ended:false};audit.push(rec);s.onended=()=>{rec.ended=true;voices.delete(s);s.disconnect();pan.disconnect();};s.start(t);
}
function schedule(g){
  if(!notes.length)return cancel();show('between','Between the two openings.');
  const r=M.reply(notes);for(const e of r)play(e.pitch,1,origin+e.t);
  const now=ctx.currentTime;later(()=>show('return','The phrase is returning.'),Math.max(0,origin+r[0].t-now)*1000,g);
  const end=origin+r.at(-1).t+2.1;
  later(()=>{timers=[];notes=[];origin=null;show('idle','The phrase has returned. Begin another, or leave it there.');},Math.max(0,end-now+.08)*1000,g);
}
async function strike(p){
  if(busy||!['idle','capture'].includes(phase))return;const g=generation;
  try{busy=true;setup();if(ctx.state!=='running')await ctx.resume();if(g!==generation||document.hidden)return;
    const t=ctx.currentTime+.025;
    if(phase==='idle'){notes=[];audit=[];origin=t;show('capture','The first opening.');later(()=>schedule(g),Math.max(0,origin+M.capture-ctx.currentTime)*1000,g);}
    const dt=t-origin;if(M.add(notes,p,dt)){play(p,0,t);if(notes.length===M.maxNotes)status.textContent='The first opening has received the phrase.';}
  }catch(e){cancel();status.textContent='Sound is unavailable. Try again.';}finally{busy=false;}
}
for(const b of buttons)b.addEventListener('click',()=>strike(Number(b.dataset.pitch)));
document.addEventListener('keydown',e=>{if(e.repeat||e.altKey||e.ctrlKey||e.metaKey||e.shiftKey)return;let n='1234'.indexOf(e.key);if(e.key.length===1&&n>=0){e.preventDefault();strike(M.tones[n]);}});
document.querySelector('#reset').addEventListener('click',cancel);document.addEventListener('visibilitychange',()=>{if(document.hidden)cancel();});
// Read-only diagnostics for automated qualification; no telemetry or persistence.
window.art={snapshot:()=>({phase,notes:notes.map(x=>({...x})),events:audit.map(x=>({...x})),voices:voices.size,state:ctx?.state,now:ctx?.currentTime}),rms:()=>{if(!meter)return 0;let a=new Float32Array(meter.fftSize);meter.getFloatTimeDomainData(a);return Math.sqrt(a.reduce((v,x)=>v+x*x,0)/a.length);}};
