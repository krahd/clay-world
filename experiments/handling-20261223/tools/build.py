from pathlib import Path
import sys,tempfile,base64,json
from render import frames
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
    d=Path(d); frames(d)
    images=['data:image/jpeg;base64,'+base64.b64encode((d/f'{i:02}.jpg').read_bytes()).decode('ascii') for i in range(25)]
    Path(sys.argv[1]).write_text((root/'template.html').read_text().replace('__FRAMES__',json.dumps(images,separators=(',',':'))),encoding='utf-8')
