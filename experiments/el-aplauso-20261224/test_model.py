from html.parser import HTMLParser
from pathlib import Path
from build import render
class Reader(HTMLParser):
    def __init__(self): super().__init__(); self.paragraphs=[]; self.active=False
    def handle_starttag(self,tag,attrs):
        if tag=='p': self.active=True; self.paragraphs.append('')
        if tag=='html': assert dict(attrs)['lang']=='es'
    def handle_endtag(self,tag):
        if tag=='p': self.active=False
    def handle_data(self,data):
        if self.active: self.paragraphs[-1]+=data
r=Reader(); html=render(); r.feed(html)
expected=Path(__file__).with_name('story.txt').read_text().strip().split('\n\n')
assert r.paragraphs==expected
assert render()==html
assert r.paragraphs[-1].endswith('levantó las dos manos, pero no las juntó.')
assert '{{STORY}}' not in html
print(f'{len(expected)} paragraphs, {len(" ".join(expected).split())} whitespace-delimited tokens; exact text and deterministic build verified')
