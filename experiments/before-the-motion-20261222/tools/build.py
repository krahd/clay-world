from pathlib import Path
import base64,json,sys
root=Path(__file__).resolve().parents[1]
files={'wall':('wall.jpg','jpeg'),'weight':('weight.png','png'),'shadow':('shadow.png','png')}
assets={k:'data:image/'+typ+';base64,'+base64.b64encode((root/'assets'/fn).read_bytes()).decode('ascii') for k,(fn,typ) in files.items()}
s=(root/'template.html').read_text().replace('/*ASSETS*/','const ASSET_DATA='+json.dumps(assets,separators=(',',':'))+';').replace('/*MODEL*/',(root/'model.js').read_text()).replace('/*VIEW*/',(root/'view.js').read_text())
Path(sys.argv[1]).write_text(s)
