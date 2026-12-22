"""Inspect the actual locally downloadable Clay World image, not just a UI label."""
import base64,json,struct
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"browser-results";OUT.mkdir(exist_ok=True)
errors=[];network=[]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--disable-dev-shm-usage"])
    ctx=browser.new_context(viewport={"width":1280,"height":840},device_scale_factor=1,offline=True,accept_downloads=True)
    page=ctx.new_page()
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("request",lambda r:network.append(r.url) if r.url.startswith(("http://","https://")) else None)
    page.goto((ROOT/"dist/clay-world.html").as_uri(),wait_until="load",timeout=90000)
    page.wait_for_function("window.clayWorldProbe && window.clayWorldProbe.read().frame>=3",timeout=90000)
    page.locator("#photograph").click()
    page.wait_for_function("window.clayPhotoProbe && window.clayPhotoProbe.read().open && window.clayPhotoProbe.read().bytes>10000",timeout=40000)
    stats=page.evaluate("""()=>{
      const img=document.querySelector('#photoPreview');
      const canvas=document.createElement('canvas');canvas.width=96;canvas.height=72;
      const g=canvas.getContext('2d',{willReadFrequently:true});g.drawImage(img,0,0,96,72);
      const px=g.getImageData(0,0,96,72).data;const bins=new Set();let dark=0,bright=0;
      for(let i=0;i<px.length;i+=4){
        const r=px[i],v=px[i+1],b=px[i+2],a=px[i+3];
        bins.add((r>>4)*256+(v>>4)*16+(b>>4));
        if(r+v+b<35)dark++;if(r+v+b>180)bright++;
      }
      return {width:img.naturalWidth,height:img.naturalHeight,distinctColours:bins.size,dark,bright,pixels:px.length/4};
    }""")
    assert stats["width"]>=1000 and stats["height"]>=700,stats
    assert stats["distinctColours"]>75 and stats["bright"]>1000,("blank or flat postcard",stats)
    with page.expect_download(timeout=30000) as pending:
        page.locator("#photoSave").click()
    file=OUT/"24-photo-export.png"
    pending.value.save_as(str(file))
    b=file.read_bytes();assert b[:8]==b"\x89PNG\r\n\x1a\n" and len(b)>10000,(len(b),stats)
    w,h=struct.unpack('>II',b[16:24]);assert w==stats["width"] and h==stats["height"]
    page.locator("#photoClose").click()
    assert page.locator("#photoShelf").is_hidden()
    assert not errors,errors
    assert not network,network
    result={"status":"passed","pixels":stats,"pngBytes":len(b),"screens":["24-photo-export.png"],"errors":errors,"network":network}
    (OUT/"photo-result.json").write_text(json.dumps(result,indent=2))
    ctx.close();browser.close()
print("Clay World photo: actual PNG pixels, non-flat image and local download verified")
