from pathlib import Path
import io,base64,sys
from render import pair
root=Path(__file__).resolve().parents[1]
first,second,*_=pair()
def encode(im):
    f=io.BytesIO();im.save(f,format='PNG',compress_level=9);return base64.b64encode(f.getvalue()).decode('ascii')
s=(root/'template.html').read_text().replace('@@FIRST@@',encode(first)).replace('@@SECOND@@',encode(second))
out=Path(sys.argv[1]);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(s,encoding='utf-8')
