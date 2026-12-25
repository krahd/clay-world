from html.parser import HTMLParser
from pathlib import Path
import sys
class Story(HTMLParser):
    def __init__(self): super().__init__(); self.active=False; self.paragraphs=[]
    def handle_starttag(self,tag,attrs):
        if tag=='p': self.active=True; self.paragraphs.append('')
        assert tag not in {'script','iframe','img','link','audio','video'}
    def handle_endtag(self,tag):
        if tag=='p': self.active=False
    def handle_data(self,data):
        if self.active: self.paragraphs[-1]+=data
p=Story(); p.feed(Path(sys.argv[1]).read_text(encoding='utf-8'))
expected=Path(__file__).with_name('story.txt').read_text(encoding='utf-8').strip().split('\n\n')
assert p.paragraphs==expected
assert all(p.paragraphs)
print(f'Exact text: {len(expected)} paragraphs; {len(" ".join(expected).split())} whitespace-delimited words. No external media or scripts.')
