from pathlib import Path
from html import escape
import sys
root=Path(__file__).resolve().parent
text=(root/'story.txt').read_text(encoding='utf-8').strip()
paragraphs='\n'.join('<p>'+escape(p.replace('\n',' '))+'</p>' for p in text.split('\n\n'))
page=(root/'template.html').read_text(encoding='utf-8').replace('<!--STORY-->',paragraphs)
Path(sys.argv[1]).write_text(page,encoding='utf-8')
