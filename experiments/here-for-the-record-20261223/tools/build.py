from pathlib import Path
from html import escape
import json,sys
root=Path(__file__).resolve().parents[1]
work=json.loads((root/'work.json').read_text())
sections=[]
for n,opening in enumerate(work['openings'],1):
    lines=[]
    for speaker,words in opening['spoken']:
        lang='es' if speaker=='WITNESS' else 'en'
        lines.append(f'<div data-speaker="{escape(speaker)}"><dt>{escape(speaker)}</dt><dd lang="{lang}">{escape(words)}</dd></div>')
    prose=''.join('<p>'+escape(x)+'</p>' for x in opening['prose'])
    sections.append(f'<section aria-labelledby="opening-{n}"><h2 class="page-number" id="opening-{n}">{n:02d}</h2><dl class="transcript" aria-label="Spoken record">'+''.join(lines)+'</dl><div class="narrative" aria-label="Interpreter’s account">'+prose+'</div></section>')
html=(root/'template.html').read_text().replace('__OPENINGS__','\n'.join(sections))
Path(sys.argv[1]).write_text(html,encoding='utf-8')
