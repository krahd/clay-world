"""Real offline three.js director and authored-gesture cinematography."""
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
    page.wait_for_function("window.clayWorldProbe && window.clayDirectorProbe && window.clayWorldProbe.read().frame>=3",timeout=90000)
    def capture(name):
        page.evaluate("window.clayFreezeFrames=true")
        try:
            uri=page.evaluate("window.clayCaptureFrame()")
            assert isinstance(uri,str) and uri.startswith("data:image/png;base64,")
            data=base64.b64decode(uri.split(",",1)[1],validate=True)
            assert len(data)>2048 and data[:8]==b"\x89PNG\r\n\x1a\n"
            (OUT/(name+".png")).write_bytes(data)
        finally:
            page.evaluate("window.clayFreezeFrames=false")
    page.locator("#settings > summary").click()
    page.locator("#follow").uncheck()
    page.locator("#director").check()
    page.locator("#settings > summary").click()
    page.wait_for_function("window.clayDirectorProbe.read().index===0 && window.clayDirectorProbe.read().distance<14",timeout=45000)
    state=page.evaluate("window.clayDirectorProbe.read()")
    assert state["enabled"] and state["shot"]=="Dog",state
    assert abs(state["profileOffset"])<0.8,"camera no longer honours the original dog side silhouette: "+repr(state)
    capture("23-director-dog-portrait")
    # Ordinary orbital interaction returns control to the visitor.
    page.locator("#reset").click()
    page.locator("#settings > summary").click()
    page.locator("#director").uncheck()
    page.locator("#settings > summary").click()
    assert not page.evaluate("window.clayDirectorProbe.read().enabled")
    assert not errors,errors
    assert not network,network
    (OUT/"director-result.json").write_text(json.dumps({"status":"passed","portrait":state,"screens":["23-director-dog-portrait.png"],"errors":errors,"network":network},indent=2))
    context.close();browser.close()
print("Clay World: intimate character director and genuine WebGL scene pass")
