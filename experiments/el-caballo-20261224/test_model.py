from html.parser import HTMLParser
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, sys
root=Path(__file__).resolve().parent
class Reader(HTMLParser):
    def __init__(self):
        super().__init__(); self.paras=[]; self.current=None
    def handle_starttag(self, tag, attrs):
        if tag=='p': self.current=[]
    def handle_data(self, data):
        if self.current is not None: self.current.append(data)
    def handle_endtag(self, tag):
        if tag=='p': self.paras.append(''.join(self.current)); self.current=None
with TemporaryDirectory() as d:
    a,b=(Path(d)/n for n in ('a.html','b.html'))
    for output in (a,b): subprocess.run([sys.executable,str(root/'build.py'),str(output)],check=True)
    assert a.read_bytes()==b.read_bytes()
    p=Reader(); p.feed(a.read_text(encoding='utf-8'))
    expected=(root/'story.txt').read_text(encoding='utf-8').strip().split('\n\n')
    assert p.paras==expected
    print(f'Exact text: {len(expected)} paragraphs; {sum(len(x.split()) for x in expected)} whitespace-delimited words; reproducible HTML.')
