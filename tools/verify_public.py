"""Compare canonical main with actual responses from Pages after publication."""
import hashlib
import json
import subprocess
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

base = 'https://krahd.github.io/clay-world/'
sha = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()


def fetch(path):
    with urllib.request.urlopen(base + path + '?revision=' + sha, timeout=45) as r:
        return r.read()


for attempt in range(20):
    build = json.loads(fetch('build.json'))
    manifest = json.loads(fetch('gallery/manifest.json'))
    if build['source_sha'] == manifest['source_sha'] == sha:
        break
    time.sleep(15)
else:
    raise SystemExit('Pages has not served ' + sha)

home = fetch('').decode()
archive = fetch('gallery/').decode()
assert all('class="placeholder"' not in page for page in (home, archive)), 'Missing gallery images'
browser = fetch('gallery/browse/').decode()
data = browser.split('<script type="application/json" id="data">', 1)[1].split('</script>', 1)[0]
rows = json.loads(data)
targets = {row['slug']: row['href'] for row in rows}
assert hashlib.sha256(fetch('current/')).hexdigest() == build['sha256']
selection = json.loads(Path('studio/selection.json').read_text())
assert build['selection'] == build['displayed'] == selection
assert ('Artist’s selection' in home) == bool(selection)
entries = {e['slug']: e for e in manifest['entries']}
assert len(entries) == len(manifest['entries']) == len(rows)
assert targets.keys() == entries.keys()
for item in json.loads(Path('experiments/gallery.json').read_text()):
    assert entries[item['slug']]['sha256'] == item['sha256']


def check(e):
    href = e.get('preview_href', e['slug'] + '/')
    try:
        assert e['publication'] == 'available', 'preview unavailable'
        assert f'href="gallery/browse/?work={e["slug"]}"' in home, 'missing browser link'
        assert targets[e['slug']] == '../' + href, 'wrong browser target'
        digest = hashlib.sha256(fetch('gallery/' + href)).hexdigest()
        assert digest == e.get('served_sha256', e['sha256']), 'preview hash mismatch'
        thumb = 'gallery/thumbnails/' + digest + '.jpg'
        assert f'src="{thumb}"' in home, 'missing screenshot link'
        assert f'src="thumbnails/{digest}.jpg"' in archive, 'missing archive screenshot'
        image = fetch(thumb)
        assert image.startswith(b'\xff\xd8') and image.endswith(b'\xff\xd9'), 'invalid screenshot'
    except Exception as error:
        print('Check failed', href, repr(error))
        return False
    return True


with ThreadPoolExecutor(4) as workers:
    passed = sum(workers.map(check, entries.values()))
print(sha, passed, 'of', len(entries), 'gallery URLs and screenshots verified')
assert passed == len(entries)
