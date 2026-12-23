from playwright.sync_api import sync_playwright
from pathlib import Path
import json,sys,base64,wave,math
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
html=html.replace('</script>','''\nwindow.labAudio=async(linked,held,drive)=>{const rate=24000,duration=drive?18:8,offline=new OfflineAudioContext(2,rate*duration,rate),g=audioGraph(offline),m=create(linked,drive);if(!drive)impulse(m,0);for(let i=1;i<=duration*120;i++){m.held[0]=held&&i>=4*120&&i<11*120;tick(m);g.set(m,i*DT,true);}const buffer=await offline.startRendering();const inter=new Int16Array(buffer.length*2);let peak=0,energy=[0,0];for(let j=0;j<buffer.length;j++)for(let c=0;c<2;c++){const v=buffer.getChannelData(c)[j];peak=Math.max(peak,Math.abs(v));if(j>=4*rate&&j<Math.min(duration,11)*rate)energy[c]+=v*v;inter[2*j+c]=Math.round(Math.max(-1,Math.min(1,v))*32767);}const bytes=new Uint8Array(inter.buffer);let text='';for(let i=0;i<bytes.length;i+=8192)text+=String.fromCharCode(...bytes.subarray(i,i+8192));return {pcm:btoa(text),peak,heldRms:energy.map(v=>Math.sqrt(v/((Math.min(duration,11)-4)*rate))),rate,duration};};\n</script>''',1)
results={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True);page=b.new_page(offline=True,reduced_motion='reduce');errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html,wait_until='load');page.wait_for_function('typeof window.labAudio==="function"')
 for name,linked,held,drive in [('linked',True,False,True),('linked-held',True,True,True),('uncoupled-held',False,True,True),('single-linked',True,False,False),('single-uncoupled',False,False,False)]:
  r=page.evaluate('([linked,held,drive])=>window.labAudio(linked,held,drive)',[linked,held,drive]);pcm=base64.b64decode(r.pop('pcm'));assert len(pcm)==r['rate']*r['duration']*4;assert .001<r['peak']<.95;assert all(math.isfinite(v) for v in r['heldRms'])
  with wave.open(str(out/f'{name}.wav'),'wb') as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(r['rate']);w.writeframes(pcm)
  results[name]=r
 assert not errors,errors;b.close()
(out/'audio.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
