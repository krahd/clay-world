from pathlib import Path
from html import escape
import sys
here=Path(__file__).resolve().parent
paragraphs=(here/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
body='\n'.join('<hr>' if p=='§' else '<p>'+escape(p).replace('\n','<br>')+'</p>' for p in paragraphs)
assert (here/'template.html').read_text().count('__STORY__')==1
Path(sys.argv[1]).write_text((here/'template.html').read_text(encoding='utf-8').replace('__STORY__',body),encoding='utf-8')
