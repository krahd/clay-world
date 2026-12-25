from pathlib import Path
from html import escape
import sys
root = Path(__file__).resolve().parent
paragraphs = (root / 'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
assert all(p and '\n' not in p for p in paragraphs)
template = (root / 'template.html').read_text(encoding='utf-8')
assert template.count('@@STORY@@') == 1
Path(sys.argv[1]).write_bytes(template.replace('@@STORY@@', '\n'.join('<p>' + escape(p) + '</p>' for p in paragraphs)).encode('utf-8'))
