"""Real browser verification of tactile melodic flower petals."""
import base64, json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"browser-results"
OUT.mkdir(exist_ok=True)
errors=[]
network=[]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--disable-dev-shm-usage"])
    context=browser.new_context(viewport={"width":1280,"height":840},device_scale_factor=1,offline=True)
    page=context.new_page()
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("request",lambda r:network.append(r.url) if r.url.startswith(("http://","https://")) else None)
    page.goto((ROOT/"dist/clay-world.html").as_uri(),wait_until="load",timeout=90000)
    page.wait_for_function("window.clayFlowerProbe && window.clayWorldProbe.read().frame>3",timeout=90000)
    page.locator("#focus").select_option("5")
    page.locator("canvas").focus()
    assert page.evaluate("window.clayFlowerProbe.read().petals")==10
    page.keyboard.press("1")
    page.wait_for_function("window.clayFlowerProbe.read().touches===1",timeout=15000)
    assert page.evaluate("window.clayFlowerProbe.read().lastPetal")==0
    page.keyboard.press("0")
    page.wait_for_function("window.clayFlowerProbe.read().touches===2",timeout=15000)
    assert page.evaluate("window.clayFlowerProbe.read().lastPetal")==9
    candidates=page.evaluate("window.clayFlowerProbe.targets()")
    assert len(candidates)==10
    touched=False
    for i,p in enumerate(candidates):
        if not p["inside"]:continue
        page.mouse.click(p["x"],p["y"])
        page.wait_for_timeout(250)
        if page.evaluate("window.clayFlowerProbe.read().touches")>2:
            assert page.evaluate("window.clayFlowerProbe.read().lastPetal")==i
            touched=True
            break
    assert touched,"Could not directly play a rendered petal"
    # Capture the real renderer once, without relying on compositor timing or
    # on the separate user-facing postcard preview's image onload event.
    page.evaluate("window.clayFreezeFrames=true")
    try:
        uri=page.evaluate("window.clayCaptureFrame()")
        assert isinstance(uri,str) and uri.startswith("data:image/png;base64,")
        png=base64.b64decode(uri.split(",",1)[1],validate=True)
        assert len(png)>2048 and png[:8]==b"\x89PNG\r\n\x1a\n"
        (OUT/"17-petal-instrument.png").write_bytes(png)
    finally:
        page.evaluate("window.clayFreezeFrames=false")
    assert not errors,errors
    assert not network,network
    (OUT/"petal-instrument-result.json").write_text(json.dumps({"status":"passed","probe":page.evaluate("window.clayFlowerProbe.read()"),"screens":["17-petal-instrument.png"],"errors":errors,"network":network},indent=2))
    context.close();browser.close()
print("Flower instrument interactions: pass")
