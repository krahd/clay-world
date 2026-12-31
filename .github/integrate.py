"""Apply an untrusted artifact only to the Git index. Never run its contents."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time


def git(*args, data=None):
    return subprocess.check_output(['git', *args], input=data)


def names(*args):
    return set(git('diff', '--no-renames', '--name-only', '-z', *args).decode().split('\0')[:-1])


def require(condition, reason):
    if not condition:
        raise SystemExit(reason)


role = os.environ['ROLE']
base = os.environ['BASE']
direct = sys.argv[1:] == ['--direct']
action = None if direct else os.environ['GITHUB_RUN_ID']
run = os.environ.get('HANDOFF_ID', action)
require(re.fullmatch('[a-zA-Z0-9_-]{1,80}', run), 'Invalid handoff ID')
patch = Path(os.environ['RUNNER_TEMP'], 'work.patch')
require(role in ('artist', 'development', 'laboratory', 'overseer', 'probe'), 'Unknown role')
require(re.fullmatch('[0-9a-f]{40}', base), 'Invalid base')
history = f'studio/history/{role}/{run}.md'
latest = f'studio/history/{role}/README.md'
require(run.lower() != 'readme', 'Reserved run ID')
brief = direct and role != 'probe' and run != 'direct-github-v1'
if brief:
    require(os.environ.get('STUDIO_BRIEF') == base, 'Read the current role brief first')
gallery = 'experiments/gallery.json'
selection = 'studio/selection.json'
git('merge-base', '--is-ancestor', base, 'HEAD')
git('read-tree', base)
git('apply', '--cached', str(patch))
paths = names('--cached', base)
require(paths, 'Empty change')
new = names('--cached', '--diff-filter=A', base)
editions = set()
for path in paths:
    require(re.fullmatch(r'[a-zA-Z0-9_][a-zA-Z0-9_./ +()-]*', path), path)
    require(not any(part.startswith('.') for part in path.split('/')), path)
    if path in new and path == history:
        continue
    require(role != 'probe', path)
    if role == 'artist' and path == selection:
        continue
    if path == f'studio/{role.upper()}.md' or (
            role == 'overseer' and path == 'studio/WORKING-METHODS.md'):
        require(git('show', ':' + path).strip(), path)
        continue
    if role == 'development' and (path.startswith(('src/', 'assets/', 'tests/', 'vendor/', 'tools/'))
                                  or path in ('build.py', 'README.md', 'STATUS.md')):
        require(path != 'tools/verify_public.py', path)
        continue
    match = re.fullmatch(r'experiments/([a-z0-9]+(?:-[a-z0-9]+)*)/(.+)', path)
    require(role != 'overseer' and match and path in new, path)
    editions.add(match[1])

for item in git('ls-files', '-s', '-z').decode().split('\0')[:-1]:
    if item.split('\t', 1)[1] in paths:
        require(item.startswith(('100644 ', '100755 ')), 'Unexpected file type')
        oid = item.split()[1]
        size = int(git('cat-file', '-s', oid))
        require(size <= 100 * 1024 * 1024, 'File exceeds GitHub blob limit')
        if size <= 1024:
            require(not git('cat-file', 'blob', oid).startswith(
                (b'version https://git-lfs.github.com/spec/', b'version https://hawser.github.com/spec/')),
                'Git LFS pointers cannot be published')

# The access probe is transport evidence only. Publication and homepage
# selection alone never supply a creative decision on behalf of a role.
decision = None
if direct and role != 'probe' and not brief:
    require(paths == {history} and git('show', ':' + history) ==
            f'Direct Git publication check for {role}. No artwork changes.\n'.encode(),
            'Only a fixed receipt can bypass the brief')
if brief and role in ('artist', 'laboratory'):
    note = git('show', ':' + history).decode() if history in new else ''
    if editions or re.search(r'^Decision:', note, re.M | re.I):
        fields = {}
        for line in note.splitlines():
            key, sep, value = line.partition(':')
            if sep and key.lower() in ('decision', 'work', 'reason', 'alternative'):
                fields[key.lower()] = value.strip()
        decision = fields.get('decision', '').lower()
        require(decision in ('continue', 'revisit', 'improve', 'start new') and
                fields.get('work') and fields.get('reason'),
                f'Include {history} with Decision: continue/revisit/improve/start new, '
                'Work: and Reason: on separate lines. See studio/INBOX.md.')
        if decision == 'start new':
            require(fields.get('alternative'), 'Name the existing alternative considered in Alternative:')

entries = []
for slug in sorted(editions):
    prefix = 'experiments/' + slug + '/'
    require(slug not in ('workshop', 'island', 'pavilion', 'asset-packs', 'a-world-without-instructions'), slug)
    if prefix + 'edition.json' not in paths:
        require(prefix + 'README.md' in paths, 'Explain source-only handoff in README.md')
        continue
    meta = json.loads(git('show', ':' + prefix + 'edition.json'))
    entry = {key: meta[key] for key in ('title', 'description', 'date', 'qualification')}
    require(all(isinstance(v, str) for v in entry.values()), slug)
    if 'edition_of' in meta or 'edition_label' in meta:
        parent, label = meta.get('edition_of'), meta.get('edition_label')
        require(isinstance(parent, str) and isinstance(label, str) and label.strip(),
                'A linked edition needs a parent slug and label')
        entry.update(edition_of=parent, edition_label=label)
    html = git('show', ':' + prefix + 'preview.html')
    require(re.search(rb'<(?:!doctype\s+html|html)\b', html, re.I), slug)
    entries.append(dict(entry, slug=slug, sha256=hashlib.sha256(html).hexdigest(),
                        preview_path='preview.html'))

for attempt in range(6):
    git('fetch', 'origin', 'main')
    head = git('rev-parse', 'FETCH_HEAD').decode().strip()
    git('merge-base', '--is-ancestor', base, head)
    if direct and git('log', '--fixed-strings', '--grep=Handoff: ' + os.environ['HANDOFF_SHA'],
                      '--format=%H', '-1', base + '..' + head).strip():
        print('Handoff already on main:', os.environ['HANDOFF_SHA'])
        break
    if brief:
        relevant = ['AGENTS.md', 'STUDIO.md', 'studio/BOOTSTRAP.md', 'studio/CONSTITUTION.md',
                    'studio/WORKING-METHODS.md', f'studio/{role.upper()}.md',
                    'studio/INBOX.md', 'studio/publish.py', '.github/integrate.py']
        if decision:
            relevant.append(latest)
        require(not git('diff', '--name-only', base, head, '--', *relevant),
                'Instructions or prior decision changed. Keep your work, read the fresh brief '
                'and reconcile before publishing.')
    require(not paths.intersection(names(base, head)), 'Concurrent edit. Reconcile on fresh main.')
    for slug in editions:
        require(not git('ls-tree', head, 'experiments/' + slug), 'Existing edition ' + slug)
    git('read-tree', head)
    git('apply', '--cached', str(patch))
    originals = {'a-world-without-instructions', 'workshop', 'island', 'pavilion'}
    if entries:
        catalog = json.loads(git('show', head + ':' + gallery))
        require(not editions.intersection(e['slug'] for e in catalog), 'Duplicate slug')
        parents = originals | {e['slug'] for e in catalog + entries if 'edition_of' not in e}
        require(all(e['edition_of'] in parents for e in entries if 'edition_of' in e),
                'Linked editions must reference an existing gallery card')
        raw = (json.dumps(catalog + entries, ensure_ascii=False, indent=2) + '\n').encode()
        blob = git('hash-object', '-w', '--stdin', data=raw).decode().strip()
        git('update-index', '--cacheinfo', '100644', blob, gallery)
    if selection in paths:
        choices = json.loads(git('show', ':' + selection))
        allowed = originals.copy()
        allowed.update(e['slug'] for e in json.loads(git('show', ':' + gallery)))
        require(isinstance(choices, list) and
                all(isinstance(x, str) and x in allowed for x in choices) and
                len(set(choices)) == len(choices), 'Expected an ordered list of distinct edition slugs')
    if decision:
        # Copy the public note, including its rationale and any next step. The
        # immutable run note is authoritative. No inference from titles or dates.
        summary = (f'# Latest decision from the {role}\n\n'
                   f'[Run {run}](./{run}.md) · [Instructions used]'
                   f'(https://github.com/krahd/clay-world/blob/{base}/STUDIO.md)\n\n'
                   + note)
        oid = git('hash-object', '-w', '--stdin', data=summary.encode()).decode().strip()
        git('update-index', '--add', '--cacheinfo', '100644', oid, latest)
    tree = git('write-tree').decode().strip()
    if direct:
        email = f'{role}@clay-world.invalid'
        message = f'{role}: direct publication {run}\n\nBase {base}'
    else:
        email = '41898282+github-actions[bot]@users.noreply.github.com'
        message = f'{role}: studio run {run}\n\nBase {base}\nhttps://github.com/krahd/clay-world/actions/runs/{action}'
    identity = ['-c', 'user.name=Clay World ' + role, '-c', 'user.email=' + email]
    if brief:
        message += f'\n\nStudio-brief: {base}'
        if decision:
            message += f'\nDecision: {decision}'
    if 'HANDOFF_SHA' in os.environ:
        message += '\n\nHandoff: ' + os.environ['HANDOFF_SHA']
    commit = git(*identity, 'commit-tree', tree, '-p', head, '-m', message).decode().strip()
    if subprocess.run(['git', 'push', 'origin', commit + ':refs/heads/main']).returncode == 0:
        git('fetch', 'origin', 'main')
        git('merge-base', '--is-ancestor', commit, 'FETCH_HEAD')
        print('Verified canonical commit', commit)
        break
    if direct:
        git('fetch', 'origin', 'main')
        if git('rev-parse', 'FETCH_HEAD').decode().strip() == head:
            raise SystemExit('Push rejected. No new main revision. Retain reviewed files.')
    time.sleep(3 + attempt)
else:
    raise SystemExit('Push failed. Reconcile on fresh main.')
