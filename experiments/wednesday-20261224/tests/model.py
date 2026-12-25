from pathlib import Path
from html.parser import HTMLParser
from hashlib import sha256
import tempfile, subprocess, sys
root = Path(__file__).resolve().parents[1]
class StoryParser(HTMLParser):
    def __init__(self): super().__init__(); self.sections=[]; self.p=None
    def handle_starttag(self, tag, attrs):
        if tag == 'section': self.sections.append([])
        if tag == 'p': self.p=''
    def handle_data(self, data):
        if self.p is not None: self.p += data
    def handle_endtag(self, tag):
        if tag == 'p': self.sections[-1].append(self.p); self.p=None
with tempfile.TemporaryDirectory() as d:
    a,b = Path(d)/'a.html',Path(d)/'b.html'
    for p in (a,b): subprocess.run([sys.executable,str(root/'tools/build.py'),str(p)],check=True)
    assert a.read_bytes()==b.read_bytes()
    parsed=StoryParser(); parsed.feed(a.read_text(encoding='utf-8'))
    expected=[(root/(day+'.txt')).read_text(encoding='utf-8').strip().split('\n\n') for day in ('monday','wednesday')]
    assert parsed.sections==expected
    assert sha256((root/'monday.txt').read_bytes()).hexdigest()=='d4bd963da6ece8c45975e28c202ac9bf9b468cba638ca0255170b7c5b189d102'
    assert '<script' not in a.read_text()
    print('Exact Monday source retained; both chapters round-trip; deterministic HTML:',sha256(a.read_bytes()).hexdigest())
    print('Paragraphs:',*[len(x) for x in expected], 'words:',*[sum(len(p.split()) for p in x) for x in expected])
