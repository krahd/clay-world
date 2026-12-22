"""Native Chromium Web Audio regression; camera and flower UI fixtures only.
The baseline is the exact audio excerpt from scene blob 689f90bfed6837269d559d9b10aed271f303066d.
"""
from pathlib import Path
from array import array
import base64, json, math, os, sys
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
FIXTURE=r'''async ({code, events, sampleRate, muteAt, restoreAt, reenableAt}) => {
 // Native audio graph throughout. A vector fixture only supplies the known
 // camera geometry; no renderer, acoustic model or oscillator is mocked.
 class Vec { constructor(x=0,y=0,z=0){Object.assign(this,{x,y,z})} sub(v){this.x-=v.x;this.y-=v.y;this.z-=v.z;return this} setFromMatrixColumn(){this.x=1;this.y=this.z=0;return this} dot(v){return this.x*v.x+this.y*v.y+this.z*v.z} length(){return Math.hypot(this.x,this.y,this.z)} }
 const ctx=new OfflineAudioContext(2,Math.ceil(1.4*sampleRate),sampleRate), checkbox={checked:true};
 const T={Vector3:Vec}, camera={position:new Vec(),matrixWorld:null}, $=()=>checkbox;
 // Offline contexts have no real-time 'running' state during pre-scheduling.
 // Forward every Web Audio API to the real context, provide only the timeline
 // at which the game's functions would have been invoked. Native time at each
 // suspension is used after initial scheduling.
 const audioFacade=new Proxy(ctx,{get(t,k){if(k==='state')return 'running';if(k==='resume')return ()=>Promise.resolve();const v=t[k];return typeof v==='function'?v.bind(t):v}});
 const actors=[{m:{name:'Flower'},meshes:[]}],world={time:0,manual:{index:0}};const api=new Function('T','camera','$','ctx','actors','world',code+'\naudio=ctx;return {resonantNote:typeof queueResonance!=="undefined"?queueResonance:resonantNote,flush:()=>{if(typeof flushResonances!=="undefined")flushResonances();},note,petal:pluckFlowerPetal,mute:()=>{ $("sound").checked=false; $("sound").onchange();},enable:()=>{$("sound").checked=true;$("sound").onchange();},restore:()=>{if(typeof silenceSound!=="undefined")silenceSound();}};')(T,camera,$,audioFacade,actors,world);
 function emit(e){if(e.note!==undefined)api.note(e.note);else if(e.petal!==undefined)api.petal(e.petal);else api.resonantNote(e);}
 for(const e of events.filter(e=>!e.at))emit(e);api.flush();
 const later=events.filter(e=>e.at>0).map(e=>e.at).concat([muteAt,restoreAt,reenableAt].filter(x=>x!=null));
 const times=[...new Set(later)].sort((a,b)=>a-b);
 const tasks=times.map(at=>ctx.suspend(at).then(()=>{if(at===muteAt)api.mute();if(at===restoreAt)api.restore();if(at===reenableAt)api.enable();for(const e of events.filter(e=>e.at===at))emit(e);api.flush();return ctx.resume();}));
 const buffer=await ctx.startRendering();await Promise.all(tasks);
 const ch=[buffer.getChannelData(0),buffer.getChannelData(1)];
 function stats(start,end){let peak=0,sq=0,n=0,clip=0;for(const a of ch)for(let i=Math.round(start*sampleRate);i<Math.min(a.length,Math.round(end*sampleRate));i++){const v=a[i];peak=Math.max(peak,Math.abs(v));sq+=v*v;n++;if(Math.abs(v)>1)clip++;}return {peak,rms:Math.sqrt(sq/n),clip};}
 // Retain both complete float sample streams for exact numerical comparison.
 const encode=a=>{const b=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let s='';for(let i=0;i<b.length;i+=8192)s+=String.fromCharCode(...b.subarray(i,i+8192));return btoa(s)};
 return {full:stats(0,1.4),before:stats(0,.085),tail:stats(.16,.30),late:stats(.32,.48),channels:ch.map(encode)};
}'''
def extract(s):
 start=s.index('function claySoundOutput(ctx)') if 'function claySoundOutput(ctx)' in s else s.index('let audio=null,lastNote=-10;')
 return s[start:s.index('function bloomInstrumentFrame',start)]
def hit(i=0,at=0):return dict(tone=i%5,x=0,y=0,z=0,energy=1,at=at)
plans={'note':dict(events=[{'note':0}]),'resonance':dict(events=[hit()]),'petal':dict(events=[{'petal':4}]),'mixed':dict(events=[hit(),{'note':0},{'petal':4}]),'burst':dict(events=[hit() for _ in range(96)]),'flower-burst':dict(events=[{'petal':4} for _ in range(64)]),'overlap':dict(events=[hit(i,k*.012) for k in range(8) for i in range(48)]+[{'petal':4,'at':.024} for _ in range(32)]),'mute':dict(events=[hit(),{'petal':4}],muteAt=.1,reenableAt=.2),'restore':dict(events=[hit(),{'petal':4}],restoreAt=.1),'restore-new':dict(events=[hit(),{'petal':4},{'petal':7,'at':.3}],restoreAt=.1)}
results={};sources=[(ROOT/'tests/audio-output-baseline.js').read_text(),extract((ROOT/'src/scene.js').read_text())]
with sync_playwright() as p:
 b=p.chromium.launch(**({'executable_path':os.environ['CLAY_CHROMIUM']} if os.environ.get('CLAY_CHROMIUM') else {}));page=b.new_context(offline=True).new_page()
 for rate in [44100,48000]:
  for name,opts in plans.items():
   a,c=[page.evaluate(FIXTURE,dict(code=s,sampleRate=rate,**opts)) for s in sources]
   x,y=[[array('f',base64.b64decode(v)) for v in r.pop('channels')] for r in (a,c)]
   if sys.byteorder!='little':
    for ch in x+y:ch.byteswap()
   err=max(abs(v-w) for ca,cb in zip(x,y) for v,w in zip(ca,cb));assert all(math.isfinite(v) for ch in y for v in ch) and c['full']['peak']<=.951 and c['full']['clip']==0,(name,c)
   if name in ('note','resonance','petal','mixed'):assert err<2e-6,(name,err)
   if name in ('burst','flower-burst','overlap'):assert a['full']['clip']>0,(name,a)
   if name in ('mute','restore','restore-new'):assert c['tail']['peak']==0 and a['tail']['peak']>0,(name,a,c)
   if name=='restore-new':assert c['late']['peak']>.01
   results[f'{rate}-{name}']=dict(base=a,candidate=c,max_abs_sample_difference=err)
   print(rate,name,round(a['full']['peak'],4),round(c['full']['peak'],4),a['full']['clip'],c['full']['clip'],flush=True)
 b.close()
(ROOT/'browser-results').mkdir(exist_ok=True)
(ROOT/'browser-results'/'audio-output.json').write_text(json.dumps(results,indent=2)+'\n')
