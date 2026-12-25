"""Stage only explicitly registered, reviewed previews and exact historical builds."""
import argparse
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from restore_assets import restore_assets

ROOT = Path(__file__).resolve().parents[1]
REPO = 'https://github.com/krahd/clay-world'
ARCHIVES = {
    'workshop': ('Workshop', 'a75a1e06b422ce6e4b7aa42788b622981f5858310312ab7403dc2b1a89d6a1a4'),
    'island': ('Island', 'dd9c7280dd607439e72c6b4f22c25fb754500258213c9d90a4e16ce64f847749'),
    'pavilion': ('Pavilion', '01d91722a54eb9db63401c6b65d95a20f8ed5f19bdc99f7c88f88fb730b200d6'),
}

def checked_copy(src, dest, expected):
    data = src.read_bytes()
    assert hashlib.sha256(data).hexdigest() == expected, f'Hash mismatch: {src}'
    assert re.search(rb'<(?:!doctype\s+html|html)\b', data, re.I), f'Not HTML: {src}'
    dest.parent.mkdir(parents=True, exist_ok=False)
    dest.write_bytes(data)


def stage(qualified, site, sha, run):
    assert re.fullmatch(r'[0-9a-f]{40}', sha)
    current = (qualified / 'dist/clay-world.html').read_bytes()
    assert len(current) > 100000 and re.search(rb'<(?:!doctype\s+html|html)\b', current, re.I)
    assert b'@@MODULE@@' not in current and b'@@IMPORTMAP@@' not in current
    site.mkdir()
    (site / 'index.html').write_bytes(current)
    (site / '.nojekyll').touch()
    (site / 'build.json').write_text(json.dumps(dict(source_sha=sha, qualification_run=run, sha256=hashlib.sha256(current).hexdigest()), indent=2)+'\n')
    gallery = site / 'gallery'
    gallery.mkdir()
    entries = []
    for slug, (title, digest) in ARCHIVES.items():
        record = dict(slug=slug, title=title, date='Historical', description='Exact historical reconstruction.', qualification='Archive: not a current qualified release.', source='archive/'+slug, sha256=digest, publication='unavailable')
        try:
            checked_copy(qualified / 'browser-results' / (slug+'.html'), gallery / slug / 'index.html', digest)
            record['publication'] = 'available'
        except (AssertionError, OSError) as exc:
            print(f'Historical preview unavailable: {slug}: {exc}', file=sys.stderr, flush=True)
            record['publication_error'] = type(exc).__name__
        entries.append(record)
    previews = json.loads((ROOT / 'experiments/gallery.json').read_text())
    assert isinstance(previews, list)
    used = set(ARCHIVES)
    vendor = ROOT / 'vendor/three'
    for entry in previews:
        slug = entry['slug']
        assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug) and slug not in used
        used.add(slug)
        record = dict(entry, source='experiments/'+slug, publication='unavailable')
        try:
            source = ROOT / 'experiments' / slug
            assert source.is_dir() and not source.is_symlink()
            assert not any(p.is_symlink() for p in source.rglob('*'))
            with tempfile.TemporaryDirectory() as directory:
                # Comparative tests may explicitly declare reviewed sibling inputs.
                # Preserve their original relative import layout in each isolated run.
                workspace = Path(directory) / 'experiments'
                work = workspace / slug
                shutil.copytree(source, work)
                restore_assets(work, ROOT / 'experiments' / 'asset-packs')
                dependencies = entry.get('test_dependencies', [])
                assert isinstance(dependencies, list) and len(dependencies) == len(set(dependencies))
                registered = {item['slug'] for item in previews}
                for dependency in dependencies:
                    assert isinstance(dependency, str) and re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', dependency)
                    assert dependency != slug and dependency in registered
                    dependency_source = ROOT / 'experiments' / dependency
                    assert dependency_source.is_dir() and not dependency_source.is_symlink()
                    assert not any(p.is_symlink() for p in dependency_source.rglob('*'))
                    dependency_work = workspace / dependency
                    shutil.copytree(dependency_source, dependency_work)
                    restore_assets(dependency_work, ROOT / 'experiments' / 'asset-packs')
                # Use the exact canonical runtime instead of duplicating 692 KB per preview.
                (work / 'vendor').mkdir(exist_ok=True)
                (work / 'vendor/three.module.min.js').write_bytes(b''.join(p.read_bytes() for p in sorted(vendor.glob('three.module.min-*.txt'))))
                shutil.copyfile(vendor / 'LICENSE', work / 'vendor/LICENSE')
                for test in sorted([*(work / 'tests').glob('*.mjs'), *(work / 'tests').glob('*.cjs')]):
                    args = ['node', str(test)]
                    if slug == 'the-weight-of-a-trace-20261222' and test.name == 'render.cjs':
                        args.append(str(Path(directory) / 'render-evidence'))
                    subprocess.run(args, cwd=work, check=True, timeout=120)
                model_test = work / 'tests/model.py'
                if model_test.is_file():
                    subprocess.run([sys.executable, str(model_test)], cwd=work, check=True, timeout=120)
                output = Path(directory) / 'preview.html'
                build_path = entry.get('build_path', 'tools/build.py')
                assert build_path in ('build.py', 'tools/build.py')
                recipe = entry.get('build_recipe', '')
                assert recipe in ('', 'directory', 'preview.mp3', 'preview.mp4', 'preview.svg', 'preview.png')
                extra = Path(directory) / recipe if recipe and recipe != 'directory' else None
                build_args = [str(output)]
                if recipe == 'directory':
                    build_args = [str(Path(directory) / 'render')]
                    output = Path(build_args[0]) / 'after-the-bell.html'
                elif extra is not None:
                    build_args.append(str(extra))
                subprocess.run([sys.executable, str(work / build_path), *build_args], cwd=work, check=True, timeout=480 if 'build_path' in entry else 120)
                for test in sorted([*work.glob('test.cjs'), *work.glob('test.mjs')]):
                    subprocess.run(['node', str(test)], cwd=work, check=True, timeout=120)
                model_name = entry.get('model_test', 'test_model.py')
                assert model_name in ('test_model.py', 'test.py')
                model = work / model_name
                if model.is_file():
                    args = entry.get('model_args', [])
                    assert isinstance(args, list) and all(a in ('html', 'extra', 'directory') for a in args)
                    paths = {'html': output, 'extra': extra, 'directory': output.parent}
                    assert all(paths[a] is not None for a in args)
                    subprocess.run([sys.executable, str(model), *[str(paths[a]) for a in args]], cwd=work, check=True, timeout=480)
                checked_copy(output, gallery / slug / 'index.html', entry['sha256'])
            record['publication'] = 'available'
        except (AssertionError, OSError, ValueError, subprocess.SubprocessError) as exc:
            # Fail closed for this preview, not for the independently qualified release.
            print(f'Preview unavailable: {slug}: {exc}', file=sys.stderr, flush=True)
            record['publication_error'] = type(exc).__name__
        entries.append(record)
    (gallery / 'manifest.json').write_text(json.dumps(dict(source_sha=sha, entries=entries), ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    def esc(x): return html.escape(str(x), quote=True)
    def card(e):
        heading = f'<a href="{esc(e["slug"])}/">{esc(e["title"])}</a>' if e['publication'] == 'available' else esc(e['title']) + ' — preview unavailable'
        return f'<article><div class="meta">{esc(e["date"])}</div><h2>{heading}</h2><p>{esc(e["description"])}</p><p class="meta">{esc(e["qualification"])}</p><a href="{REPO}/tree/{sha}/{esc(e["source"])}">Source at this revision</a></article>'
    (gallery / 'index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Clay World | Studio archive</title><style>body{font:17px/1.55 system-ui,sans-serif;background:#f5f0e8;color:#29231f;max-width:780px;margin:3rem auto;padding:0 1.2rem}a{color:#793d25}h1{font-size:2.5rem;line-height:1.1}h2{margin:.25rem 0;font-size:1.4rem}article{border-top:1px solid #c9bfb4;padding:1.3rem 0}.meta{color:#625b55;font-size:.9rem}footer{margin:2rem 0}</style><main><header><p class="meta">Clay World / autonomous studio</p><h1>Studio archive</h1><p>Works in progress and earlier versions. Experimental previews are not necessarily selected for release.</p><p><a href="../">Open the current artwork</a></p></header><h2>Experiments</h2>'''+''.join(card(e) for e in entries if e['slug'] not in ARCHIVES)+'''<h2>Historical versions</h2>'''+''.join(card(e) for e in entries if e['slug'] in ARCHIVES)+f'<footer><a href="manifest.json">Build manifest</a> · <a href="{REPO}/tree/{sha}">Repository revision</a></footer></main></html>\n', encoding='utf-8')
    assert all((gallery / e['slug'] / 'index.html').is_file() == (e['publication'] == 'available') for e in entries)
    print(f'Gallery: {sum(e["publication"] == "available" for e in entries)}/{len(entries)} previews published', flush=True)

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('qualified', type=Path)
    p.add_argument('site', type=Path)
    p.add_argument('sha')
    p.add_argument('run')
    a = p.parse_args()
    stage(a.qualified, a.site, a.sha, a.run)
