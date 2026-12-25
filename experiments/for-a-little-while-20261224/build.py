from pathlib import Path
import sys
root=Path(__file__).resolve().parent
out=Path(sys.argv[1])
template=(root/'template.html').read_text(encoding='utf-8')
assert template.count('/*FILM*/')==1
out.write_text(template.replace('/*FILM*/',(root/'film.js').read_text(encoding='utf-8')),encoding='utf-8')
