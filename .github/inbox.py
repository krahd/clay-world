"""Read immutable, explicitly submitted handoffs. No extraction or execution."""
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlencode
from urllib.request import Request, urlopen

limit = 120 * 1024 * 1024
token = os.environ.pop('DRIVE_TOKEN', '')
tmp = Path(os.environ['RUNNER_TEMP'])
seen = set(subprocess.check_output(
    ['git', 'log', 'HEAD', '--format=%(trailers:key=Handoff,valueonly)'],
    text=True).splitlines())


def drive(path='', **params):
    url = 'https://www.googleapis.com/drive/v3/files' + path + '?' + urlencode(params)
    with urlopen(Request(url, headers={'Authorization': 'Bearer ' + token}), timeout=90) as r:
        data = r.read(limit + 1)
    if len(data) > limit:
        raise ValueError('oversize')
    return data


def list_files(folder):
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', folder):
        raise ValueError('folder ID')
    page = ''
    while True:
        params = dict(q=f"'{folder}' in parents and trashed=false",
                      fields='nextPageToken,files(id,name,mimeType)', orderBy='createdTime',
                      pageSize=1000)
        if page:
            params['pageToken'] = page
        response = json.loads(drive(**params))
        yield from response.get('files', [])
        page = response.get('nextPageToken')
        if not page:
            return


def queue():
    if os.environ.get('PROBE'):
        data = os.environ['PROBE'].encode()
        yield 'probe', hashlib.sha256(data).hexdigest(), lambda: data
        return
    folders = {}
    for item in list_files(os.environ['INBOX']):
        if item['mimeType'] == 'application/vnd.google-apps.folder':
            if item['name'] in folders:
                raise ValueError('Duplicate role folder')
            folders[item['name']] = item['id']
    for role in ('probe', 'artist', 'laboratory', 'development', 'overseer'):
        for item in list_files(folders[role]):
            match = re.fullmatch(r'([0-9a-f]{64})\.clay\.json', item['name'])
            if match:
                yield role, match[1], lambda key=item['id']: drive('/' + key, alt='media')


def integrate(role, digest, data):
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError('Damaged payload')
    obj = json.loads(data)
    if obj['role'] != role or not re.fullmatch('[a-zA-Z0-9_-]{1,80}', obj['id']):
        raise ValueError('Incorrect attribution')
    (tmp / 'work.patch').write_bytes(base64.b64decode(obj['patch'], validate=True))
    env = dict(os.environ, ROLE=role, BASE=obj['base'], HANDOFF_ID=obj['id'], HANDOFF_SHA=digest)
    result = subprocess.run([sys.executable, '-I', '.github/integrate.py'],
                            env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if result.returncode:
        raise RuntimeError('Integration rejected')
    print(role, digest, result.stdout.decode().splitlines()[-1])


failed = False
changed = False
try:
    for role, digest, fetch in queue():
        if digest in seen:
            print('Already integrated', digest)
            continue
        try:
            integrate(role, digest, fetch())
            seen.add(digest)
            changed = True
        except Exception as error:
            print('Rejected', role, digest, type(error).__name__)
            failed = True
finally:
    if changed:
        subprocess.run(['gh', 'workflow', 'run', 'clay-world.yml', '--ref', 'main'], check=True)
sys.exit(int(failed))
