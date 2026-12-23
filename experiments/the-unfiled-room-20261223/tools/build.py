from pathlib import Path
import base64,json,sys
p=Path(__file__).resolve().parents[1]
plates=[]
for name,alt in [('01-doorway.jpg','An empty tiled room seen from the landing through a half-open wooden door.'),('02-floor.jpg','A screw on the tiled floor in window light.'),('03-key.jpg','A key in the lock on the inside face of the door.'),('04-landing.jpg','The nearly closed door viewed from the landing.')]:
    plates.append({'src':'data:image/jpeg;base64,'+base64.b64encode((p/'assets'/name).read_bytes()).decode(),'alt':alt})
html=(p/'template.html').read_text().replace('/*MODEL*/',(p/'model.cjs').read_text()).replace('/*PLATES*/[]',json.dumps(plates,separators=(',',':')))
out=Path(sys.argv[1]);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(html,encoding='utf-8')
