"""Validate the generated standalone drawing and optional exact SVG edition."""
from pathlib import Path
from xml.etree import ElementTree as ET
import sys, re, hashlib
h=Path(sys.argv[1]).read_text(encoding='utf-8')
s=re.search(r'<svg\b.*?</svg>',h,re.S).group()
if len(sys.argv)>2: assert s==Path(sys.argv[2]).read_text(encoding='utf-8')
root=ET.fromstring(s)
assert root.attrib['viewBox']=='0 0 1200 900'
ids=[e.attrib['id'] for e in root.iter() if 'id' in e.attrib]
assert len(set(ids))==len(ids)
for e in root.iter():
    assert e.tag.rsplit('}',1)[-1] not in {'script','image','foreignObject'}
    for k,v in e.attrib.items():
        assert not k.startswith('on') and 'href' not in k
        for ref in re.findall(r'url\(#([^)]*)\)',v): assert ref in ids
assert len(list(root.iter()))>1000
assert '<script' not in h and '<link' not in h and '<iframe' not in h
print('PASS: well-formed SVG, unique IDs, resolved local references, no active or external content, exact embedded SVG.')
print('HTML SHA256',hashlib.sha256(h.encode()).hexdigest())
print('SVG SHA256',hashlib.sha256(s.encode()).hexdigest())
