from pathlib import Path
from html import escape
import sys

root = Path(__file__).resolve().parent
lines = (root / 'obra.txt').read_text(encoding='utf-8').splitlines()
parts = []
for line in lines:
    if not line.strip():
        continue
    if line.startswith('# '):
        parts.append(f'<h1>{escape(line[2:])}</h1>')
    elif line.startswith('@'):
        parts.append(f'<h2>{escape(line[1:])}</h2>')
    elif line.startswith('!'):
        parts.append(f'<p class="stage">{escape(line[1:])}</p>')
    elif '|' in line:
        who, words = line.split('|', 1)
        assert who in {'MARTA', 'NELSON'}
        parts.append(f'<p class="speech"><span class="speaker">{escape(who)}</span> <span>{escape(words)}</span></p>')
    else:
        parts.append(f'<p class="intro">{escape(line)}</p>')
page = (root / 'template.html').read_text(encoding='utf-8').replace('<!--WORK-->', '\n'.join(parts))
out = Path(sys.argv[1]); out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(page, encoding='utf-8')
