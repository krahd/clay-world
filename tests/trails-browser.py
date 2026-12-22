"""Qualify source-derived, finite calligraphic traces with genuine embodied gestures."""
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
    page.wait_for_function("window.clayWorldProbe && window.clayTrailProbe && window.clayWorldProbe.read().frame>=3",timeout=90000)
    def read():
        return page.evaluate("window.clayTrailProbe.read()")
    def menu(opened):
        if (page.locator("#settings").get_attribute("open") is not None)!=opened:
            page.locator("#settings > summary").click()
    def capture(name):
        page.evaluate("window.clayFreezeFrames=true")
        try:
            uri=page.evaluate("window.clayCaptureFrame()")
            assert isinstance(uri,str) and uri.startswith("data:image/png;base64,")
            png=base64.b64decode(uri.split(",",1)[1],validate=True)
            assert len(png)>2048 and png[:8]==b"\x89PNG\r\n\x1a\n"
            (OUT/(name+".png")).write_bytes(png)
        finally:
            page.evaluate("window.clayFreezeFrames=false")
    assert read()["enabled"] and read()["capacity"]==216
    page.locator("#focus").select_option("0")
    page.locator("#inhabit").click()
    page.locator("#gesture").click()
    page.wait_for_function("window.clayTrailProbe.read().stamps>=1",timeout=12000)
    assert read()["live"]>=1,read()
    page.wait_for_timeout(400)
    capture("20-gestural-trace")
    # A real user can hide traces without destroying agent movement or gestures.
    menu(True)
    page.locator("#traces").uncheck()
    menu(False)
    before=read()["stamps"]
    page.locator("#gesture").click()
    assert read()["stamps"]==before and not read()["enabled"]
    menu(True)
    page.locator("#traces").check()
    page.locator("#speed").focus()
    page.keyboard.press("End")
    assert page.locator("#speed").input_value()=="2"
    menu(False)
    page.locator("#gesture").click()
    assert read()["enabled"] and read()["stamps"]>before,read()
    # Movement creates additional marks under ordinary camera-relative keys.
    prior=read()["stamps"]
    page.locator("canvas").focus()
    page.keyboard.down("KeyD")
    try:
        page.wait_for_function("n=>window.clayTrailProbe.read().stamps>n",arg=prior,timeout=45000)
    finally:
        page.keyboard.up("KeyD")
    assert read()["live"]<=read()["capacity"] and read()["perCharacter"][5]==0,read()
    capture("21-movement-traces")
    assert not errors,errors
    assert not network,network
    (OUT/"traces-result.json").write_text(json.dumps({"status":"passed","probe":read(),"screens":["20-gestural-trace.png","21-movement-traces.png"],"errors":errors,"network":network},indent=2))
    context.close();browser.close()
print("Character handwriting: embodied gesture, toggle, movement and actual WebGL captures passed")
