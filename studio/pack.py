"""Create a handoff from explicitly selected paths in a clean-based clone."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

p = argparse.ArgumentParser()
p.add_argument('role', choices=['artist', 'development', 'laboratory', 'overseer', 'probe'])
p.add_argument('id')
p.add_argument('paths', nargs='+')
args = p.parse_args()
with tempfile.TemporaryDirectory() as tmp:
    env = dict(os.environ, GIT_INDEX_FILE=tmp + '/index', GIT_LITERAL_PATHSPECS='1')
    def git(*cmd):
        return subprocess.check_output(['git', *cmd], env=env)
    base = git('rev-parse', 'HEAD').decode().strip()
    git('read-tree', base)
    git('add', '-A', '--', *args.paths)
    patch = git('diff', '--cached', '--binary', '--full-index', '--no-renames', base)
    if not patch:
        raise SystemExit('No changes')
    git('diff', '--cached', '--stat', base)
    payload = dict(role=args.role, id=args.id, base=base,
                   patch=base64.b64encode(patch).decode())
    data = json.dumps(payload, sort_keys=True).encode()
    output = Path(tempfile.gettempdir(), hashlib.sha256(data).hexdigest() + '.clay.json')
    output.write_bytes(data)
    print(output)
