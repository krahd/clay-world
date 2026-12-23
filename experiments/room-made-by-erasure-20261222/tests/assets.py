from pathlib import Path
from PIL import Image
import hashlib
root=Path(__file__).resolve().parents[1]
files=sorted((root/'assets').glob('*.jpg'))
assert [p.name for p in files]==[f'{i:03}.jpg' for i in range(144)]
hashes=set()
for p in files:
 with Image.open(p) as im:
  assert im.size==(960,680) and im.mode=='RGB';im.load()
 hashes.add(hashlib.sha256(p.read_bytes()).hexdigest())
assert len(hashes)==144
print('PASS: 144 distinct, decodable 960x680 RGB frames')
