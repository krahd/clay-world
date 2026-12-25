from pathlib import Path
from html import escape
import sys,textwrap
root=Path(__file__).resolve().parents[1]
rows=(root/'notices.txt').read_text().splitlines()
# Single immutable field. The aperture is a physical cut in the typeset record,
# not a generated second picture. No private or historical records are used.
assert len(rows)==48
lines=textwrap.wrap('   '.join(rows),width=128,replace_whitespace=False,break_long_words=False,break_on_hyphens=False)
height=31+19*len(lines)
text='\n'.join(f'<text x="24" y="{29+i*19}" xml:space="preserve">{escape(line)}</text>' for i,line in enumerate(lines))
svg=f'''<svg id="plate" viewBox="0 0 1200 {height}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true"><defs><clipPath id="cut"><path d="M0 0H1200V{height}H0Z M410 136H790V{height}H410Z" clip-rule="evenodd"/></clipPath></defs><rect width="1200" height="{height}" fill="#eee8da"/><g clip-path="url(#cut)" fill="#332e28" font-family="monospace" font-size="14.5">{text}</g></svg>'''

page=(root/'template.html').read_text().replace('@@PLATE@@',svg).replace('@@TRANSCRIPT@@',''.join('<li>'+escape(line)+'</li>' for line in rows))
out=Path(sys.argv[1]);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(page,encoding='utf-8')
