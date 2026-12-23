from pathlib import Path
import base64,json,sys
root=Path(__file__).resolve().parents[1]
assets=['data:image/jpeg;base64,'+base64.b64encode((root/'assets'/f'{i:03}.jpg').read_bytes()).decode('ascii') for i in range(144)]
s=(root/'template.html').read_text().replace('/*ASSETS*/','const ASSET_DATA='+json.dumps(assets,separators=(',',':'))+';').replace('/*MODEL*/',(root/'model.js').read_text()).replace('/*VIEW*/',(root/'view.js').read_text())
Path(sys.argv[1]).write_text(s)
