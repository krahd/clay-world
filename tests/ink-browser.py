"""Real offline pointer-play, undo and save/restore for living clay drawings."""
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
    context=browser.new_context(viewport={"width":1280,"height":840},device_scale_factor=1,offline=True,accept_downloads=True)
    page=context.new_page()
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("request",lambda r:network.append(r.url) if r.url.startswith(("http://","https://")) else None)
    page.goto((ROOT/"dist/clay-world.html").as_uri(),wait_until="load",timeout=90000)
    page.wait_for_function("window.clayWorldProbe && window.clayInkProbe && window.clayWorldProbe.read().frame>2",timeout=90000)
    def menu(value):
        if (page.locator("#settings").get_attribute("open") is not None)!=value:
            page.locator("#settings > summary").click()
    def draw():
        a=page.evaluate("window.clayWorldProbe.screen(-1.05,.085,.7)")
        b=page.evaluate("window.clayWorldProbe.screen(1.15,.085,1.0)")
        page.mouse.move(a["x"],a["y"])
        page.mouse.down()
        for i in range(1,18):
            u=i/17
            page.mouse.move(a["x"]+(b["x"]-a["x"])*u,a["y"]+(b["y"]-a["y"])*u)
        page.mouse.up()
    def count():
        return page.evaluate("window.clayInkProbe.read()")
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
    page.locator("#inkToggle").click()
    assert count()["active"]
    draw()
    assert count()["count"]==1 and count()["points"]>=3,count()
    capture("15-living-ink")
    menu(True)
    page.locator("#undoInk").click()
    assert count()["count"]==0
    menu(False)
    draw()
    assert count()["count"]==1
    menu(True)
    with page.expect_download(timeout=30000) as pending:
        page.locator("#saveHistory").click()
    saved=OUT/"living-ink-history.json"
    pending.value.save_as(str(saved))
    history=json.loads(saved.read_text())
    assert history["clayInk"]["version"]==1
    assert len(history["clayInk"]["strokes"])==1
    page.locator("#clearInk").click()
    assert count()["count"]==0
    page.locator("#historyFile").set_input_files(str(saved))
    page.wait_for_function("window.clayInkProbe.read().count===1",timeout=20000)
    assert count()["count"]==1
    capture("16-living-ink-restored")
    menu(False)
    page.locator("#inkToggle").click()
    assert not count()["active"]
    # A real click on the visible 3D clay stroke produces a response.
    target=page.evaluate("window.clayInkProbe.targets()[0]")
    page.mouse.click(target["x"],target["y"])
    page.wait_for_function("window.clayInkProbe.read().played>0",timeout=15000)
    capture("18-resonant-ink")
    # Older version-1 saved colours remain importable after improved contrast.
    history["clayInk"]["strokes"][0]["color"]=0xb59078
    legacy=OUT/"living-ink-legacy.json"
    legacy.write_text(json.dumps(history))
    menu(True)
    page.locator("#clearInk").click()
    page.locator("#historyFile").set_input_files(str(legacy))
    page.wait_for_function("window.clayInkProbe.read().count===1",timeout=20000)
    menu(False)
    # A closed gesture becomes a physical, living sculpture in the same world.
    page.locator("#inkToggle").click()
    assert count()["active"]
    circle=page.evaluate("""Array.from({length:33},(_,i)=>{
        const a=i*Math.PI*2/32;
        return window.clayWorldProbe.screen(.45+.68*Math.cos(a),.085,1.4+.68*Math.sin(a));
    })""")
    page.mouse.move(circle[0]["x"],circle[0]["y"])
    page.mouse.down()
    for point in circle[1:]:
        page.mouse.move(point["x"],point["y"])
    page.mouse.up()
    page.locator("#inkToggle").click()
    page.wait_for_function("window.clayInkProbe.read().sprouts===1",timeout=25000)
    assert count()["loops"]==1 and count()["count"]==2,count()
    knotling_signature=page.evaluate("window.clayInkProbe.sproutSignature()")
    assert len(knotling_signature)==1,knotling_signature
    # Ordinary wheel zoom makes the small ceramic organism legible in evidence.
    for _ in range(5):
        page.mouse.wheel(0,-370)
        page.wait_for_timeout(100)
    page.wait_for_timeout(1300)
    capture("19-grown-listening-sculpture")
    menu(True)
    page.locator("#inspectInk").click()
    menu(False)
    page.wait_for_timeout(300)
    capture("22-close-looking-knotling")
    page.locator("#reset").click()
    menu(True)
    with page.expect_download(timeout=30000) as pending:
        page.locator("#saveHistory").click()
    garden=OUT/"living-ink-garden-history.json"
    pending.value.save_as(str(garden))
    savedGarden=json.loads(garden.read_text())
    assert sum(bool(mark["loop"]) for mark in savedGarden["clayInk"]["strokes"])==1
    page.locator("#clearInk").click()
    assert count()["sprouts"]==0
    page.locator("#historyFile").set_input_files(str(garden))
    page.wait_for_function("window.clayInkProbe.read().sprouts===1",timeout=25000)
    assert count()["count"]==2,count()
    assert page.evaluate("window.clayInkProbe.sproutSignature()")==knotling_signature,"restored sculpture geometry differs from authored drawing"
    page.locator("#undoInk").click()
    assert count()["count"]==1 and count()["sprouts"]==0,count()
    menu(False)
    assert not errors,errors
    assert not network,network
    (OUT/"ink-result.json").write_text(json.dumps({"status":"passed","probe":count(),"screens":["15-living-ink.png","16-living-ink-restored.png","18-resonant-ink.png","19-grown-listening-sculpture.png","22-close-looking-knotling.png"],"network":network,"errors":errors},indent=2))
    context.close()
    browser.close()
print("Living ink pointer-play and persistence: pass")
