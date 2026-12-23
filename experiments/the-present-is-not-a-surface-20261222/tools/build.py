from pathlib import Path
import base64,json,sys
root=Path(__file__).resolve().parents[1]
frames=sorted((root/'assets').glob('*.jpg'));assert len(frames)==72
s=(root/'index.template.html').read_text().replace('/*MODEL*/',(root/'model.js').read_text()).replace('/*VIEW*/',(root/'view.js').read_text()).replace('/*FRAMES*/',json.dumps(['data:image/jpeg;base64,'+base64.b64encode(p.read_bytes()).decode() for p in frames],separators=(',',':')))
Path(sys.argv[1]).write_text(s)
