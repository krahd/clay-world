from pathlib import Path
from html import escape
import sys
root=Path(__file__).resolve().parent
lines=(root/'script.txt').read_text(encoding='utf-8').splitlines()
header=[]; body=[]
for line in lines:
    if not line.strip(): continue
    if line.startswith('@'):
        header.append(f'<p class="{"subtitle" if not header else "cast"}">{escape(line[1:])}</p>')
    elif line.startswith('[') and line.endswith(']'):
        body.append(f'<p class="direction">{escape(line[1:-1])}</p>')
    else:
        name,words=line.split('|',1)
        assert name in ('NORA','DIEGO','IRIS') and words
        body.append(f'<p class="speech"><span class="name">{name}</span> <span class="words">{escape(words)}</span></p>')
html=(root/'template.html').read_text(encoding='utf-8').replace('@@HEADER@@','\n'.join(header)).replace('@@BODY@@','\n'.join(body))
Path(sys.argv[1]).write_bytes(html.encode('utf-8'))
