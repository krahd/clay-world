from pathlib import Path
from html import escape
import sys
root=Path(__file__).resolve().parent
rows=[line.split('\t') for line in (root/'poema.tsv').read_text(encoding='utf-8').splitlines()]
assert len(rows)==15 and all(len(row)==2 and all(row) for row in rows)
pairs='\n'.join('<div class="pair"><p>'+escape(a)+'</p><p>'+escape(b)+'</p></div>' for a,b in rows)
Path(sys.argv[1]).write_text((root/'template.html').read_text(encoding='utf-8').replace('@@PAIRS@@',pairs),encoding='utf-8')
