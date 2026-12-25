from pathlib import Path
from html import escape
import sys
root=Path(__file__).resolve().parent
parts=(root/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
title,*paras=parts
body='\n'.join('<p>'+escape(p)+'</p>' for p in paras)
html=(root/'template.html').read_text(encoding='utf-8').replace('@@TITLE@@',escape(title)).replace('@@BODY@@',body)
Path(sys.argv[1]).write_bytes(html.encode('utf-8'))
