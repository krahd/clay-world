"""Render the actual canvas at fixed time samples, not reimplemented artwork.
Usage: python render.py ORIGINAL.html OUTPUT.mp4 [fps]
Requires Playwright, Chromium, ffmpeg. No network access.
"""
import sys, subprocess, base64, time
from pathlib import Path
from playwright.sync_api import sync_playwright
source=Path(sys.argv[1]); target=Path(sys.argv[2]); fps=int(sys.argv[3]) if len(sys.argv)>3 else 24
assert fps%2==0
n=int(49.5*fps)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage'])
 page=b.new_page(); page.set_default_timeout(10000)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(source.read_text())
 page.evaluate('''()=>{window.labScreen=document.createElement('canvas');labScreen.width=960;labScreen.height=600;window.labCtx=labScreen.getContext('2d')}''')
 proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-framerate',str(fps),'-c:v','mjpeg','-i','pipe:0','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
 start=time.monotonic()
 try:
  for i in range(n):
   data=page.evaluate('''t=>{draw(t);labCtx.drawImage(document.querySelector('canvas'),0,0,960,600);return labScreen.toDataURL('image/jpeg',.96).split(',')[1]}''',i/fps)
   proc.stdin.write(base64.b64decode(data))
   if i%240==0: print(f'{source.name} frame {i}/{n}: {time.monotonic()-start:.1f}s',flush=True)
  proc.stdin.close(); assert proc.wait(timeout=30)==0
  assert not errors,errors
  print(f'{n} frames rendered in {time.monotonic()-start:.1f}s',flush=True)
 finally:
  if proc.poll() is None: proc.kill();proc.wait()
  b.close()
