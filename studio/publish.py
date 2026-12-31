"""Publish explicit, reviewed paths from an uncommitted main checkout."""
import argparse
import hashlib
import os
import re
from pathlib import Path
import subprocess
import sys
import tempfile

ORIGIN = 'https://github.com/krahd/clay-world.git'
CHECK = 'direct-github-v1'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('role', choices=['artist', 'laboratory', 'development', 'overseer', 'probe'])
    parser.add_argument('--brief', metavar='RUN_ID', help='read current guidance before starting this run')
    parser.add_argument('--probe', action='store_true', help='publish one fixed receipt per role')
    parser.add_argument('run', nargs='?')
    parser.add_argument('paths', nargs='*')
    args = parser.parse_args()
    if args.brief is not None:
        if args.probe or args.run or args.paths or args.role == 'probe':
            parser.error('use ROLE --brief RUN_ID without other arguments')
        args.run = args.brief
    elif args.probe:
        if args.run or args.paths:
            parser.error('probe takes no run ID or paths')
        args.run = CHECK
    elif not args.run or not args.paths or args.run == CHECK:
        parser.error('provide a unique run ID and reviewed paths')

    if not re.fullmatch('[a-zA-Z0-9_-]{1,80}', args.run) or args.run.lower() == 'readme':
        parser.error('choose a run ID with 1 to 80 letters, digits, underscores or hyphens')
    if not args.probe and args.run == CHECK:
        parser.error('reserved probe ID')
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, GIT_TERMINAL_PROMPT='0', GH_PROMPT_DISABLED='1',
                   GIT_INDEX_FILE=tmp + '/index', GIT_LITERAL_PATHSPECS='1',
                   RUNNER_TEMP=tmp, ROLE=args.role, HANDOFF_ID=args.run)
        def git(*cmd, data=None):
            return subprocess.check_output(['git', *cmd], cwd=root, env=env, input=data)

        for flags in [[], ['--push']]:
            if git('remote', 'get-url', *flags, '--all', 'origin').decode().splitlines() != [ORIGIN]:
                raise SystemExit('Expected only ' + ORIGIN + ' as origin')
        base = git('rev-parse', 'HEAD').decode().strip()
        if not args.probe and args.role != 'probe':
            # Local only. Never stage or assert a human or model has understood the text.
            state = Path(git('rev-parse', '--absolute-git-dir').decode().strip())
            marker = state / 'studio-briefs' / args.role / args.run
            if args.brief:
                git('fetch', '--quiet', 'origin', 'main')
                if git('rev-parse', 'FETCH_HEAD').decode().strip() != base:
                    raise SystemExit('Start from a fresh main checkout. Preserve any work in this one.')
                files = ['studio/CONSTITUTION.md', 'AGENTS.md', 'STUDIO.md', 'studio/BOOTSTRAP.md',
                         'studio/WORKING-METHODS.md', f'studio/{args.role.upper()}.md',
                         'studio/INBOX.md', 'studio/selection.json',
                         'studio/history/artist/README.md']
                if args.role in ('laboratory', 'overseer'):
                    files.append('studio/history/laboratory/README.md')
                for path in files:
                    print(f'\n--- {path} at {base} ---')
                    print(git('show', base + ':' + path).decode())
                print('Recent public activity:')
                print(git('log', '-8', '--format=%h %as %s', base, '--', 'studio/history',
                          'experiments', 'studio/selection.json').decode(), flush=True)
                marker.parent.mkdir(parents=True, exist_ok=True)
                marker.write_text(base)
                return
            if not marker.is_file() or marker.read_text() != base:
                raise SystemExit(f'Read current instructions first: python3 -I studio/publish.py '
                                 f'{args.role} --brief {args.run}')
            env['STUDIO_BRIEF'] = base
        git('read-tree', base)
        if args.probe:
            path = f'studio/history/{args.role}/{CHECK}.md'
            receipt = f'Direct Git publication check for {args.role}. No artwork changes.\n'.encode()
            oid = git('hash-object', '-w', '--stdin', data=receipt).decode().strip()
            git('fetch', '--quiet', 'origin', 'main')
            if git('ls-tree', 'FETCH_HEAD', '--', path):
                if git('show', 'FETCH_HEAD:' + path) != receipt:
                    raise SystemExit('Unexpected receipt content')
                print('Receipt already on main:', path)
                return
            git('update-index', '--add', '--cacheinfo', '100644', oid, path)
        else:
            # Only root-relative, named paths. Never stage the entire checkout.
            for name in args.paths:
                path = Path(name)
                if path.is_absolute() or '..' in path.parts or len(path.parts) < 2 and name not in (
                        'README.md', 'STATUS.md', 'build.py'):
                    parser.error('select individual files or edition directories')
            selected = git('ls-files', '-z', '--cached', '--others', '--exclude-standard',
                           '--', *args.paths)
            attrs = git('check-attr', '-z', '--stdin', 'filter', data=selected)
            if any(value not in (b'unspecified', b'unset') for value in attrs.split(b'\0')[2::3]):
                raise SystemExit('Filtered files are not supported')
            git('add', '-A', '--', *args.paths)
        patch = git('diff', '--cached', '--binary', '--full-index', '--no-renames',
                    '--no-ext-diff', '--no-textconv', base)
        if not patch:
            raise SystemExit('No selected changes')
        git_stat = git('diff', '--cached', '--stat', base)
        print(git_stat.decode(), flush=True)
        Path(tmp, 'work.patch').write_bytes(patch)
        receipt_id = hashlib.sha256(args.role.encode() + b'\0' + args.run.encode() + b'\0' + patch)
        env.update(BASE=base, HANDOFF_SHA=receipt_id.hexdigest())
        subprocess.run([sys.executable, '-I', '.github/integrate.py', '--direct'],
                       cwd=root, env=env, check=True)


if __name__ == '__main__':
    main()
