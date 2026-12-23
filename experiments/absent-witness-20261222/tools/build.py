from pathlib import Path
import base64,json,sys
root=Path(__file__).resolve().parents[1]
data=['data:image/png;base64,'+base64.b64encode((root/'assets'/f'axis{i}.png').read_bytes()).decode() for i in range(2)]
Path(sys.argv[1]).write_text((root/'index.template.html').read_text().replace('/* ATLAS_DATA */',json.dumps(data,separators=(',',':'))))
