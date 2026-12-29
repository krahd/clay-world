from pathlib import Path
from html.parser import HTMLParser
import sys

class Check(HTMLParser):
    def __init__(self):
        super().__init__(); self.speeches=0; self.stages=0; self.speakers=[]; self.speaker=False
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        assert tag not in ('script','iframe','img','audio','video','link')
        assert not any(k in a for k in ('src','href'))
        if a.get('class')=='speech': self.speeches+=1
        if a.get('class')=='stage': self.stages+=1
        if a.get('class')=='speaker': self.speaker=True
    def handle_endtag(self, tag):
        if tag=='span': self.speaker=False
    def handle_data(self,data):
        if self.speaker: self.speakers.append(data)
source=Path(__file__).with_name('obra.txt').read_text(encoding='utf-8').splitlines()
page=Path(sys.argv[1]).read_text(encoding='utf-8')
p=Check();p.feed(page)
assert p.speakers==[s.split('|',1)[0] for s in source if '|' in s]
assert p.speeches==sum('|' in s for s in source)
assert p.stages==sum(s.startswith('!') for s in source)
assert '<html lang="es">' in page and '<h1>El cilindro</h1>' in page
print(f'{p.speeches} speeches, {p.stages} stage directions; source and HTML speaker sequence match.')
