"""Real user taps on the sculpted inhabitants, with source-fidelity camera framing."""
import base64,json
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/"browser-results";OUT.mkdir(exist_ok=True)
errors=[];network=[]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--disable-dev-shm-usage"])
    context=browser.new_context(viewport={"width":1280,"height":840},device_scale_factor=1,offline=True)
    page=context.new_page()
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("request",lambda r:network.append(r.url) if r.url.startswith(("http://","https://")) else None)
    page.goto((ROOT/"dist/clay-world.html").as_uri(),wait_until="load",timeout=90000)
    page.wait_for_function("window.clayCreatureProbe && window.clayWorldProbe.read().frame>=3",timeout=90000)
    page.locator("#focus").select_option("1")
    page.locator("#reset").click()
    page.wait_for_timeout(150)
    point=page.evaluate("window.clayCreatureProbe.targets()[1]")
    page.mouse.click(point["x"],point["y"])
    page.wait_for_function("window.clayCreatureProbe.read().inspections>=1",timeout=20000)
    first=page.evaluate("window.clayCreatureProbe.read()")
    assert first["selected"]==1,first
    assert page.locator("#focus").input_value()=="1"
    page.evaluate("window.clayFreezeFrames=true")
    try:
        png=page.evaluate("window.clayCaptureFrame()")
        b=base64.b64decode(png.split(",",1)[1],validate=True)
        assert len(b)>2048 and b[:8]==b"\x89PNG\r\n\x1a\n"
        (OUT/"25-touched-egg-portrait.png").write_bytes(b)
    finally:
        page.evaluate("window.clayFreezeFrames=false")
    # Repeated touch on the figure's actual projection is intentional possession.
    point=page.evaluate("window.clayCreatureProbe.targets()[1]")
    # The first touch updated the camera. Begin a fresh pair at that new
    # position; no JavaScript is allowed to set game state.
    page.mouse.click(point["x"],point["y"])
    page.mouse.click(point["x"],point["y"])
    page.wait_for_function("window.clayWorldProbe.read().manual.index===1",timeout=20000)
    assert page.evaluate("window.clayCreatureProbe.read().inhabitations")>0
    page.locator("#inhabit").click()
    assert page.evaluate("window.clayWorldProbe.read().manual.index")==-1
    assert not network,network
    assert not errors,errors
    (OUT/"encounters-result.json").write_text(json.dumps({"status":"passed","first":first,"screens":["25-touched-egg-portrait.png"],"network":network,"errors":errors},indent=2))
    context.close();browser.close()
print("Clay World inhabited sculpture interactions: actual raycast, camera, and repeated touch pass")
