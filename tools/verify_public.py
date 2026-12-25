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
assert hashlib.sha256(fetch('current/')).hexdigest() == build['sha256']
entries = {e['slug']: e for e in manifest['entries']}
for item in json.loads(Path('experiments/gallery.json').read_text()):
    assert entries[item['slug']]['sha256'] == item['sha256']


def check(e):
    href = e.get('preview_href', e['slug'] + '/')
    try:
        assert e['publication'] == 'available' and href in home
        digest = hashlib.sha256(fetch('gallery/' + href)).hexdigest()
        assert digest == e.get('actual_sha256', e['sha256'])
    except Exception as error:
        print('Check failed', href, repr(error))
        return False
    return True


with ThreadPoolExecutor(4) as workers:
    passed = sum(workers.map(check, entries.values()))
print(sha, passed, 'of', len(entries), 'gallery URLs verified')
assert passed == len(entries)
