from pathlib import Path
from tempfile import TemporaryDirectory
import base64,sys
from render import render
here=Path(__file__).resolve().parent
with TemporaryDirectory() as temp:
    p=Path(temp); html=(here/'template.html').read_text()
    for side in ('face','reverse'):
        file=p/(side+'.png');render(side=='reverse').save(file,compress_level=9)
        html=html.replace('@@'+side.upper()+'@@','data:image/png;base64,'+base64.b64encode(file.read_bytes()).decode())
    assert '@@' not in html
    Path(sys.argv[1]).write_text(html,encoding='utf-8')
