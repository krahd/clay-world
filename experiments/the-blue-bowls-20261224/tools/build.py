from pathlib import Path
from html import escape
import sys
root=Path(__file__).resolve().parents[1]
text=(root/'story.txt').read_text(encoding='utf-8').strip()
paragraphs=text.split('\n\n')
assert all(p.strip() for p in paragraphs)
template=(root/'template.html').read_text(encoding='utf-8')
assert template.count('__STORY__')==1
Path(sys.argv[1]).write_text(template.replace('__STORY__','\n'.join('<p>'+escape(p)+'</p>' for p in paragraphs)),encoding='utf-8')
