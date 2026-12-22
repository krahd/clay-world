"""Offline real-Chromium smoke test and evidence capture. No simulation shortcuts."""
import base64, json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"browser-results"
OUT.mkdir(exist_ok=True)
errors=[]
network=[]
screens=[]
def require(ok,message):
    if not ok:
        raise AssertionError(message)
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=["--use-angle=swiftshader","--enable-unsafe-swiftshader","--disable-dev-shm-usage"])
    context=browser.new_context(viewport={"width":1440,"height":1000},device_scale_factor=1,offline=True,accept_downloads=True)
    page=context.new_page()
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("console",lambda m:errors.append(m.text) if m.type=="error" else None)
    page.on("request",lambda r:network.append(r.url) if r.url.startswith(("http://","https://")) else None)
    def read():
        return page.evaluate("window.clayWorldProbe.read()")
    def menu(opened):
        if (page.locator("#settings").get_attribute("open") is not None) != opened:
            page.locator("#settings > summary").click()
    def screenshot(name):
        file=OUT/(name+".png")
        page.evaluate("window.clayFreezeFrames=true")
        try:
            uri=page.evaluate("window.clayCaptureFrame()")
            require(isinstance(uri,str) and uri.startswith("data:image/png;base64,"),"WebGL frame not PNG")
            png=base64.b64decode(uri.split(",",1)[1],validate=True)
            require(len(png)>2048 and png[:8]==b"\x89PNG\r\n\x1a\n","Invalid WebGL frame")
            file.write_bytes(png)
        finally:
            page.evaluate("window.clayFreezeFrames=false")
        screens.append(file.name)
    try:
        page.goto((ROOT/"dist/clay-world.html").as_uri(),wait_until="load",timeout=90000)
        page.wait_for_function("window.clayWorldProbe && window.clayWorldProbe.read().frame >= 3",timeout=90000)
        probe=read()
        require(probe["revision"]=="170","wrong native runtime")
        require(len(probe["agents"])==6,"six inhabitants missing")
        require(probe["drawCalls"]>10 and probe["triangles"]>10000,"nontrivial render missing")
        require(probe["staticBatch"]["removedDrawObjects"]>=300,"static batching did not reduce scene objects")
        require(probe["drawCalls"]<350,"initial view draw calls above static batch budget")
        require(page.locator("#error").is_hidden(),"visible renderer error")
        menu(True)
        page.locator("#director").uncheck()
        menu(False)
        page.locator("#reset").click()
        page.wait_for_timeout(500)
        screenshot("01-overview")
        # Photograph a genuinely rendered WebGL frame and save it locally.
        page.locator("#photograph").click()
        page.wait_for_function("window.clayPhotoProbe && window.clayPhotoProbe.read().open && window.clayPhotoProbe.read().bytes>10000",timeout=30000)
        picture=page.evaluate("window.clayPhotoProbe.read()")
        require(picture["width"]>=1000 and picture["height"]>=700,"captured canvas is empty")
        screenshot("14-postcard")
        with page.expect_download(timeout=25000) as download_info:
            page.locator("#photoSave").click()
        require(download_info.value.suggested_filename.endswith(".png"),"postcard PNG not downloaded")
        page.locator("#photoClose").click()
        require(page.locator("#photoShelf").is_hidden(),"postcard panel remained open")
        # Verify that the exact user-provided material plates reach native WebGL.
        page.wait_for_function("window.clayMaterialProbe && window.clayMaterialProbe.read().status==='active'",timeout=25000)
        materials=page.evaluate("window.clayMaterialProbe.read()")
        require(materials["materials"]>20 and len(materials["types"])>=3,"tactile maps not assigned")
        page.locator("#play").click()
        screenshot("11-materials-on")
        menu(True)
        page.locator("#tactile").uncheck()
        menu(False)
        require(page.evaluate("window.clayMaterialProbe.read().status")=="disabled","could not restore plain materials")
        screenshot("12-materials-off")
        menu(True)
        page.locator("#tactile").check()
        menu(False)
        require(page.evaluate("window.clayMaterialProbe.read().status")=="active","tactile maps failed to return")
        page.locator("#play").click()
        # A real perspective camera must frame the actual edge, not merely a central character.
        rect=page.locator("canvas").bounding_box()
        rim=page.evaluate("Array.from({length:32},(_,i)=>window.clayWorldProbe.screen(8.8*Math.cos(i*Math.PI/16),-.5,8.8*Math.sin(i*Math.PI/16)))")
        require(all(rect["x"]<=q["x"]<=rect["x"]+rect["width"] and rect["y"]<=q["y"]<=rect["y"]+rect["height"] for q in rim),"island rim clipped")
        require(page.locator("#panel").is_hidden(),"activity panel obscures default presentation")
        page.locator("#sound").check()
        page.wait_for_function("window.clayWorldProbe.read().audioState==='running'",timeout=15000)
        p1=read()["pieces"][1]
        serial=max([q["serial"] for q in read()["strikes"]]+[0])
        point=page.evaluate("p=>window.clayWorldProbe.screen(p.x,p.y,p.z)",p1)
        page.mouse.click(point["x"],point["y"])
        page.wait_for_function("n=>window.clayWorldProbe.read().strikes.some(q=>q.serial>n&&q.piece===1&&q.author===-1)",arg=serial,timeout=20000)
        # The raycast strike must also activate a real peripheral listening sculpture.
        heard=page.wait_for_function("""n=>{const s=window.clayWorldProbe.read(),h=s.strikes.find(q=>q.serial>n&&q.piece===1&&q.author===-1&&q.hop===0);
            return h&&s.listening.some(v=>v.serials.includes(h.serial)&&v.emissive>.06&&v.ringVisible)}""",arg=serial,timeout=25000)
        screenshot("08-listening-vessels")
        # Approach a real free object with ordinary camera-relative keyboard input.
        # The autonomous dog may have wandered far from its spawn during the earlier tests.
        page.locator("#focus").select_option("0")
        page.locator("#inhabit").click()
        require(read()["manual"]["index"]==0,"inhabit before carry failed")
        import math
        for _ in range(16):
            state=read()
            dog=state["agents"][0]
            piece=min((q for q in state["pieces"] if q["holder"]<0),
                      key=lambda q:math.hypot(q["x"]-dog["x"],q["z"]-dog["z"]))
            dx,dz=piece["x"]-dog["x"],piece["z"]-dog["z"]
            distance=math.hypot(dx,dz)
            if distance<1.55:
                break
            pos,target=state["camera"]["position"],state["camera"]["target"]
            fx,fz=target[0]-pos[0],target[2]-pos[2]
            norm=math.hypot(fx,fz)
            fx,fz=fx/norm,fz/norm
            u,v=(-fz*dx+fx*dz)/distance,(fx*dx+fz*dz)/distance
            keys=[]
            if abs(u)>.35: keys.append("KeyD" if u>0 else "KeyA")
            if abs(v)>.35: keys.append("KeyW" if v>0 else "KeyS")
            for key in keys: page.keyboard.down(key)
            try:
                page.wait_for_function("""p=>{const a=window.clayWorldProbe.read().agents[0];return Math.hypot(a.x-p.x,a.z-p.z)>.35}""",arg=dog,timeout=25000)
            finally:
                for key in keys: page.keyboard.up(key)
        else:
            raise AssertionError("could not approach a resonator with player movement")
        page.locator("#grip").click()
        page.wait_for_function("window.clayWorldProbe.read().pieces.some(p=>p.holder===0)",timeout=20000)
        screenshot("05-carry")
        page.locator("#toss").click()
        page.wait_for_function("window.clayWorldProbe.read().pieces.some(p=>p.holder===-1&&p.y>p.r+.1)",timeout=20000)
        page.locator("#play").click()
        screenshot("06-toss")
        page.locator("#inhabit").click()
        page.locator("#focus").select_option("-1")
        page.locator("#reset").click()
        page.locator("#play").click()
        page.locator("#sound").uncheck()
        menu(True)
        page.locator("#compare").click()
        menu(False)
        require(page.locator("#ref").is_visible(),"reference toggle failed")
        require(page.locator("#ref").evaluate("(img)=>img.complete && img.naturalWidth>0"),"reference image not decoded")
        require(page.locator("#ref").evaluate("(img)=>img.naturalWidth===2732 && img.naturalHeight===2048"),"original drawing wrong dimensions")
        screenshot("02-reference")
        menu(True)
        page.locator("#compare").click()
        menu(False)
        menu(True)
        page.locator("#materialCompare").click()
        menu(False)
        require(page.locator("#materialRefImage").is_visible(),"material study panel hidden")
        require(page.locator("#materialRefImage").evaluate("(img)=>img.complete && img.naturalWidth>0"),"material study image not decoded")
        require(page.locator("#materialRefImage").evaluate("(img)=>img.naturalWidth===768 && img.naturalHeight===768"),"reference must be four 384x384 texture plates")
        screenshot("13-material-study")
        menu(True)
        page.locator("#materialCompare").click()
        menu(False)
        page.locator("#festivalCall").click()
        page.wait_for_function("window.clayWorldProbe.read().beacon !== null")
        page.locator("#inspectToggle").click()
        # Focus UI is not a test backdoor. Freeze animation so the camera framing is reproducible.
        page.locator("#play").click()
        page.locator("#inspectToggle").click()
        for i in range(6):
            page.locator("#focus").select_option(str(i))
            page.wait_for_timeout(300)
            screenshot(f"character-{i}")
        # Inhabit and move a character via real browser input, then release it.
        page.locator("#focus").select_option("0")
        page.locator("#inhabit").click()
        require(read()["manual"]["index"]==0,"inhabit button failed")
        page.locator("#play").click()
        page.locator("canvas").click(position={"x":20,"y":20})
        initial=read()["agents"][0]
        page.keyboard.down("KeyD")
        page.wait_for_function("""p=>Math.hypot(window.clayWorldProbe.read().agents[0].x-p.x,window.clayWorldProbe.read().agents[0].z-p.z)>.12""",arg=initial,timeout=45000)
        page.keyboard.up("KeyD")
        page.locator("#gesture").click()
        screenshot("04-embodied-play")
        page.locator("#inhabit").click()
        require(read()["manual"]["index"]==-1,"release failed")
        page.locator("#play").click()
        # A genuine save/restore through the browser controls.
        menu(True)
        with page.expect_download(timeout=30000) as pending:
            page.locator("#saveHistory").click()
        saved=OUT/"saved-history.json"
        pending.value.save_as(str(saved))
        history=json.loads(saved.read_text())
        require(history["version"]==2 and history["tick"]>=0,"invalid history export")
        page.locator("#historyFile").set_input_files(str(saved))
        menu(False)
        page.wait_for_timeout(500)
        require(abs(read()["time"]-history["tick"]/60)<0.001,"history restore mismatch")
        require(not network,"network requests: "+repr(network))
        require(not errors,"browser errors: "+repr(errors))
        # Portrait viewport is a real responsive UI, not a resized desktop image.
        page.locator("#focus").select_option("-1")
        menu(True)
        page.locator("#follow").uncheck()
        menu(False)
        page.set_viewport_size({"width":760,"height":1000})
        page.locator("#reset").click()
        page.wait_for_timeout(500)
        screenshot("03-portrait")
        rect=page.locator("canvas").bounding_box()
        rim=page.evaluate("Array.from({length:32},(_,i)=>window.clayWorldProbe.screen(8.8*Math.cos(i*Math.PI/16),-.5,8.8*Math.sin(i*Math.PI/16)))")
        require(all(rect["x"]<=q["x"]<=rect["x"]+rect["width"] and rect["y"]<=q["y"]<=rect["y"]+rect["height"] for q in rim),"portrait rim clipped")
        require(not network and not errors,"final browser errors or network requests")
        # A new world: create a resonant pair using only embodiment, keys and grip.
        # The probe is read-only; it is used for navigation and evidence, not mutation.
        page.set_viewport_size({"width":1440,"height":1000})
        page.reload(wait_until="load",timeout=90000)
        page.wait_for_function("window.clayWorldProbe && window.clayWorldProbe.read().frame>=3",timeout=90000)
        menu(True)
        page.locator("#director").uncheck()
        menu(False)
        page.locator("#sound").check()
        page.locator("#focus").select_option("0")
        page.locator("#inhabit").click()
        def approach(goal,tolerance):
            for _ in range(48):
                state=read()
                dog=state["agents"][0]
                tx,tz=goal(state)
                dx,dz=tx-dog["x"],tz-dog["z"]
                distance=math.hypot(dx,dz)
                if distance<tolerance:
                    return
                pos,target=state["camera"]["position"],state["camera"]["target"]
                fx,fz=target[0]-pos[0],target[2]-pos[2]
                norm=math.hypot(fx,fz)
                fx,fz=fx/norm,fz/norm
                u,v=(-fz*dx+fx*dz)/distance,(fx*dx+fz*dz)/distance
                keys=[]
                if abs(u)>.35: keys.append("KeyD" if u>0 else "KeyA")
                if abs(v)>.35: keys.append("KeyW" if v>0 else "KeyS")
                for key in keys: page.keyboard.down(key)
                try:
                    page.wait_for_function("""p=>{const a=window.clayWorldProbe.read().agents[0];return Math.hypot(a.x-p.x,a.z-p.z)>.28}""",arg=dog,timeout=25000)
                finally:
                    for key in keys: page.keyboard.up(key)
            raise AssertionError("could not navigate to acoustic arrangement")
        def nearest(s):
            a=s["agents"][0]
            return min((q for q in s["pieces"] if q["holder"]<0),
                       key=lambda q:math.hypot(q["x"]-a["x"],q["z"]-a["z"]))
        approach(lambda s:(nearest(s)["x"],nearest(s)["z"]),1.25)
        page.locator("#grip").click()
        page.wait_for_function("window.clayWorldProbe.read().pieces.some(p=>p.holder===0)",timeout=20000)
        held=next(q for q in read()["pieces"] if q["holder"]==0)
        before=held.copy()
        # All initial pairs are more than coupling distance apart. Prefer a central neighbour.
        other=next(q for q in read()["pieces"] if q["id"]==(4 if held["id"]!=4 else 1))
        direction=1 if other["x"]<2 else -1
        approach(lambda s:(other["x"]+direction*1.05,other["z"]),.48)
        page.locator("#grip").click()
        page.wait_for_function("""ids=>{const s=window.clayWorldProbe.read(),a=s.pieces[ids[0]],b=s.pieces[ids[1]];
            return a.holder<0 && a.y<=a.r+.02 && Math.hypot(a.x-b.x,a.z-b.z)<2.3}""",
            arg=[held["id"],other["id"]],timeout=25000)
        page.locator("#inhabit").click()
        page.locator("#focus").select_option("-1")
        page.locator("#reset").click()
        moved=read()["pieces"][held["id"]]
        require(math.hypot(moved["x"]-before["x"],moved["z"]-before["z"])>.5,"arrangement did not move the held resonator")
        # Let release/impact transients settle, then strike the moved object via raycast.
        page.wait_for_function("id=>{const s=window.clayWorldProbe.read();return s.time-s.pieces[id].lastStrike>.2}",arg=held["id"],timeout=30000)
        serial=max([q["serial"] for q in read()["strikes"]]+[0])
        point=page.evaluate("p=>window.clayWorldProbe.screen(p.x,p.y,p.z)",read()["pieces"][held["id"]])
        page.mouse.click(point["x"],point["y"])
        page.wait_for_function("""args=>{const hits=window.clayWorldProbe.read().strikes;
            return hits.some(h=>h.serial>args[0]&&h.piece===args[1]&&h.author===-1&&h.hop===0&&
              hits.some(e=>e.root===h.serial&&e.piece===args[2]&&e.hop>0&&e.time>h.time&&e.energy<h.energy))}""",
            arg=[serial,held["id"],other["id"]],timeout=30000)
        page.locator("#play").click()
        screenshot("07-acoustic-arrangement")
        # Touch an actual persistent ceramic impression through raycast, not probe mutation.
        page.wait_for_function("window.clayWorldProbe.read().fossils.length>0",timeout=20000)
        voice=max([v["serial"] for v in read()["voices"]]+[0])
        voiced=None
        for fossil in reversed(read()["fossils"]):
            point=page.evaluate("p=>window.clayWorldProbe.screen(p.x,.14,p.z)",fossil)
            page.mouse.click(point["x"],point["y"])
            page.wait_for_timeout(250)
            if any(v["serial"]>voice and v["fossil"]==fossil["id"] for v in read()["voices"]):
                voiced=fossil
                break
        require(voiced is not None,"could not touch any actual acoustic fossil")
        voices=[v for v in read()["voices"] if v["serial"]>voice and v["fossil"]==voiced["id"]]
        require([v["tone"] for v in voices]==voiced["tones"],"fossil replayed different pitches")
        require(read()["audioState"]=="running","fossil audio context not running")
        screenshot("09-sound-fossil")
        root=voices[0]["serial"]
        require(any(q["root"]==root for q in read()["listeningMemory"]["pending"]),"voiced fossil did not create a local invitation")
        page.locator("#play").click()
        page.wait_for_function("root=>window.clayWorldProbe.read().listeningMemory.responses.some(r=>r.root===root)",arg=root,timeout=120000)
        page.locator("#play").click()
        response=next(r for r in read()["listeningMemory"]["responses"] if r["root"]==root)
        reply=[v for v in read()["voices"] if v.get("responseTo")==root]
        require(len(reply)==2 and all(v["author"]==response["listener"] for v in reply),"answer lacks causal inhabitant identity")
        require([v["tone"] for v in reply]==voiced["tones"],"answer did not remember original interval")
        screenshot("10-acoustic-answer")
        require(not network and not errors,"acoustic browser errors or network requests")
        print(json.dumps({"status":"passed","probe":read(),"screens":screens,"network":network,"errors":errors},indent=2))
        (OUT/"result.json").write_text(json.dumps({"status":"passed","probe":read(),"screens":screens,"network":network,"errors":errors},indent=2))
    except Exception as exc:
        try:
            failure_probe=read()
        except Exception:
            failure_probe=None
        (OUT/"result.json").write_text(json.dumps({"status":"failed","error":str(exc),"probe":failure_probe,"errors":errors,"network":network,"screens":screens},indent=2))
        try:
            screenshot("failure")
        except Exception:
            pass
        raise
    finally:
        context.close()
        browser.close()
