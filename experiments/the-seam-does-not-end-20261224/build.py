from pathlib import Path
import sys,base64,io
from weave import plate,drawdown

def uri(im):
    b=io.BytesIO();im.save(b,format='PNG',compress_level=9)
    return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode('ascii')

def build():
    t=Path(__file__).with_name('template.html').read_text()
    for k,v in [('FACE',plate()),('BACK',plate(True)),('DRAFT',drawdown())]:t=t.replace('@@'+k+'@@',uri(v))
    return t.encode()
if __name__=='__main__':Path(sys.argv[1]).write_bytes(build())
