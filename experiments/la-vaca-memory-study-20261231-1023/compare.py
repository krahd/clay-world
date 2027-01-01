"""Reproduce the single editorial subtraction from the exact Artist source."""
from pathlib import Path
import tempfile, subprocess, sys, hashlib, difflib
p=Path(__file__).resolve().parent
source=Path(sys.argv[1]).resolve()
original=(source/'obra.txt').read_text(encoding='utf-8')
old='—Había una piñata —dijo—. Vos no la querías romper.\n\n—¿Yo?\n\n—Te dieron el palo y no querías.\n\n'
assert original.count(old)==1
assert original.count(' La piñata no me la acuerdo.')==1
candidate=original.replace(old,'').replace(' La piñata no me la acuerdo.','')
(p/'candidate.txt').write_text(candidate,encoding='utf-8')
(p/'editorial.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),candidate.splitlines(True),fromfile='Artist/obra.txt',tofile='Laboratory/candidate.txt')),encoding='utf-8')
with tempfile.TemporaryDirectory() as tmp:
    d=Path(tmp)
    (d/'build.py').write_bytes((source/'build.py').read_bytes())
    (d/'obra.txt').write_text(original,encoding='utf-8')
    subprocess.run([sys.executable,'-B',str(d/'build.py')],check=True)
    assert (d/'preview.html').read_bytes()==(source/'preview.html').read_bytes(), 'Original build mismatch'
    (d/'obra.txt').write_text(candidate,encoding='utf-8')
    subprocess.run([sys.executable,'-B',str(d/'build.py')],check=True)
    (p/'candidate.html').write_bytes((d/'preview.html').read_bytes())
assert len(original.split())-len(candidate.split())==len(old.split())+len('La piñata no me la acuerdo.'.split())
print('Original build byte-identical. Only the two specified deletions. Removed words:',len(original.split())-len(candidate.split()))
for f in [source/'obra.txt',source/'preview.html',p/'candidate.txt',p/'candidate.html',p/'editorial.diff']:
    print(hashlib.sha256(f.read_bytes()).hexdigest(),f.name)
