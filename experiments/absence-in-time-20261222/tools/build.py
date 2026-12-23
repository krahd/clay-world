"""Rebuild the immutable uniform-time gallery preview without external packages."""
from pathlib import Path
import base64, hashlib, json, sys
src = Path(__file__).resolve().parents[1] / 'src'
expected = json.loads((src / 'frames.sha256.json').read_text())
names = [f'{i:03d}.jpg' for i in range(81)]
assert sorted(expected) == names
assert sorted(p.name for p in (src / 'frames').glob('*.jpg')) == names
frames = []
for name in names:
    data = (src / 'frames' / name).read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected[name], name
    frames.append('data:image/jpeg;base64,' + base64.b64encode(data).decode())
times = json.loads((src / 'timing.json').read_text())['uniform']
assert len(times) == 81 and times[0] == 3 and times[-1] == 15
assert all(a < b for a, b in zip(times, times[1:]))
text = (src / 'index.html').read_text().replace('/*FRAMES*/[]', json.dumps(frames, separators=(',', ':'))).replace('/*TIMES*/[]', json.dumps(times, separators=(',', ':'))).replace('/*APP*/', (src / 'app.js').read_text())
Path(sys.argv[1]).write_text(text)
