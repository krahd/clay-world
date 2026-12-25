from pathlib import Path
import base64,sys,tempfile
from render import export
here=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as td:
    export(td)
    s=(here/'template.html').read_text(encoding='utf-8')
    for mode in ('with','against'):
        s=s.replace('__'+mode.upper()+'__',base64.b64encode((Path(td)/(mode+'.jpg')).read_bytes()).decode('ascii'))
    Path(sys.argv[1]).write_bytes(s.encode('utf-8'))
