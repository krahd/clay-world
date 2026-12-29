from pathlib import Path
from html.parser import HTMLParser
import sys
class Reading(HTMLParser):
    def __init__(self): super().__init__(); self.tag=None; self.parts=[]
    def handle_starttag(self,tag,attrs):
        if tag in ('h1','p'): self.tag=tag; self.parts.append('')
        assert tag not in ('script','iframe','img','video','audio','form','link')
    def handle_endtag(self,tag):
        if tag==self.tag:self.tag=None
    def handle_data(self,s):
        if self.tag:self.parts[-1]+=s
r=Reading();r.feed(Path(sys.argv[1]).read_text(encoding='utf-8'))
expected=(Path(__file__).parent/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
assert r.parts==expected
print(f'Exact text preserved: {len(expected)-1} paragraphs; {sum(len(x.split()) for x in expected[1:])} words')
