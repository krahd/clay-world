from pathlib import Path
from html import escape
import sys
root = Path(__file__).resolve().parents[1]
page = (root / 'template.html').read_text(encoding='utf-8')
for day in ('monday', 'wednesday'):
    paragraphs = (root / (day + '.txt')).read_text(encoding='utf-8').strip().split('\n\n')
    assert all(p.strip() and '\n' not in p for p in paragraphs)
    page = page.replace('__' + day.upper() + '__', '\n'.join('<p>' + escape(p) + '</p>' for p in paragraphs))
Path(sys.argv[1]).write_bytes(page.encode('utf-8'))
