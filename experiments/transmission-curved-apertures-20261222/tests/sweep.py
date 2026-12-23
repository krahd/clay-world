from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,math
html=Path(sys.argv[1]).read_text();out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
# Test-only hooks expose exact geometry pose and CPU ray validation; production HTML unmodified.
html=html.replace('draw();requestAnimationFrame(loop);\n\n</script>', '''draw();requestAnimationFrame(loop);
window.labPose=(a,b)=>{state.front=a;state.rear=b;draw();return Number(host.dataset.light);};
window.labValidate=()=>{let hits=0,agreement=0,ray=new THREE.Raycaster(),mask=fallback.lightMask,w=flat.width,h=flat.height;for(let y=17;y<h;y+=17)for(let x=13;x<w;x+=17){ray.setFromCamera(new THREE.Vector2((x+.5)*2/w-1,1-(y+.5)*2/h),camera);let r=ray.intersectObjects([front,rear,backing]);let lit=r.length&&r[0].object===backing?1:0;hits++;agreement+=Number(lit===mask[y*w+x]);}return {hits,agreement};};
</script>''')
assert 'window.labPose' in html
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True)
 ctx=b.new_context(viewport={'width':1100,'height':850},offline=True,reduced_motion='reduce');page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html,wait_until='load',timeout=20000);page.wait_for_function('typeof window.labPose==="function"');assert page.locator('#surface').get_attribute('data-renderer')=='software'
 values=[]
 for i in range(36):
  a=i*math.tau/36;n=page.evaluate('a=>labPose(a,0)',a);values.append({'angle':a,'litPixels':n})
 lo=min(values,key=lambda d:d['litPixels']);hi=max(values,key=lambda d:d['litPixels']);valid=[]
 for label,d in [('minimum',lo),('maximum',hi)]:
  n=page.evaluate('a=>labPose(a,0)',d['angle']);assert n==d['litPixels'];page.screenshot(path=out/f'{label}.png');valid.append(page.evaluate('labValidate()'))
 assert all(v['agreement']/v['hits']>.995 for v in valid),valid
 assert not errors,errors
 r={'sweep':values,'min':lo,'max':hi,'rayChecks':valid,'errors':errors};(out/'sweep.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:r[k] for k in ['min','max','rayChecks']}));b.close()
