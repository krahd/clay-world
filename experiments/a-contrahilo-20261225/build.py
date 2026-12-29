from pathlib import Path
import sys
root=Path(__file__).resolve().parent
out=Path(sys.argv[1]) if len(sys.argv)>1 else root/'preview.html'
template=(root/'template.html').read_text(encoding='utf-8')
assert template.count('/*__ARTWORK__*/')==1
out.write_text(template.replace('/*__ARTWORK__*/',(root/'artwork.js').read_text(encoding='utf-8')),encoding='utf-8')
