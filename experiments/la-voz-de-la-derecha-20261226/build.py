from pathlib import Path
from html import escape
import sys
root=Path(__file__).resolve().parent
parts=root.joinpath('story.txt').read_text(encoding='utf-8').strip().split('\n\n')
body='\n'.join('<p>'+escape(p)+'</p>' for p in parts[1:])
page=root.joinpath('template.html').read_text(encoding='utf-8').replace('@@TITLE@@',escape(parts[0])).replace('@@STORY@@',body)
Path(sys.argv[1]).write_text(page,encoding='utf-8')
