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


def publish_preview(src, gallery, slug, expected, record, cache):
    data = src.read_bytes()
    assert re.search(rb'<(?:!doctype\s+html|html)\b', data, re.I), f'Not HTML: {src}'
    digest = hashlib.sha256(data).hexdigest()
    if digest == expected:
        checked_copy(src, gallery / slug / 'index.html', expected)
        cache.mkdir(parents=True, exist_ok=True)
        (cache / (digest + '.html')).write_bytes(data)
        record['preview_href'] = slug + '/'
        record['integrity'] = 'reference-exact'
    else:
        # Never label a different render as the immutable original.
        variant = slug + '/reconstructed-' + digest
        dest = gallery / variant / 'index.html'
        checked_copy(src, dest, digest)
        record['preview_href'] = variant + '/'
        record['integrity'] = 'reconstructed; differs from reference'
    record['served_sha256'] = digest
    record['validation'] = 'No tests required for archive publication'
    record['publication'] = 'available'


def stage(qualified, site, sha, run):
    assert re.fullmatch(r'[0-9a-f]{40}', sha)
    current = (qualified / 'dist/clay-world.html').read_bytes()
    assert len(current) > 100000 and re.search(rb'<(?:!doctype\s+html|html)\b', current, re.I)
    assert b'@@MODULE@@' not in current and b'@@IMPORTMAP@@' not in current
    site.mkdir()
    (site / 'index.html').write_bytes(current)
    (site / '.nojekyll').touch()
    (site / 'build.json').write_text(json.dumps(dict(source_sha=sha, publication_run=run, validation='build only; full diagnostics optional', sha256=hashlib.sha256(current).hexdigest()), indent=2)+'\n')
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
    cache = ROOT / '.preview-cache'
    for entry in previews:
        slug = entry['slug']
        assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug) and slug not in used
        used.add(slug)
        record = dict(entry, source='experiments/'+slug, publication='unavailable')
        try:
            source = ROOT / 'experiments' / slug
            assert source.is_dir() and not source.is_symlink()
            assert not any(p.is_symlink() for p in source.rglob('*'))
            expected = entry['sha256']
            assert re.fullmatch(r'[0-9a-f]{64}', expected)
            cached = cache / (expected + '.html')
            prebuilt = entry.get('preview_path')
            if cached.is_file() and hashlib.sha256(cached.read_bytes()).hexdigest() == expected:
                publish_preview(cached, gallery, slug, expected, record, cache)
                entries.append(record)
                continue
            if prebuilt is not None:
                assert prebuilt in ('preview.html', 'index.html')
                assert hashlib.sha256((source / prebuilt).read_bytes()).hexdigest() == expected
                publish_preview(source / prebuilt, gallery, slug, expected, record, cache)
                entries.append(record)
                continue
            with tempfile.TemporaryDirectory() as directory:
                # Build only: comparative dependencies are retained for diagnostics.
                workspace = Path(directory) / 'experiments'
                work = workspace / slug
                shutil.copytree(source, work)
                restore_assets(work, ROOT / 'experiments' / 'asset-packs')
                # Use the exact canonical runtime instead of duplicating 692 KB per preview.
                (work / 'vendor').mkdir(exist_ok=True)
                (work / 'vendor/three.module.min.js').write_bytes(b''.join(p.read_bytes() for p in sorted(vendor.glob('three.module.min-*.txt'))))
                shutil.copyfile(vendor / 'LICENSE', work / 'vendor/LICENSE')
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
                publish_preview(output, gallery, slug, expected, record, cache)
        except (AssertionError, OSError, ValueError, subprocess.SubprocessError) as exc:
            # A missing or invalid build cannot block any other artwork.
            print(f'Preview unavailable: {slug}: {exc}', file=sys.stderr, flush=True)
            record['publication_error'] = type(exc).__name__
        entries.append(record)
    (gallery / 'manifest.json').write_text(json.dumps(dict(source_sha=sha, entries=entries), ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    def esc(x): return html.escape(str(x), quote=True)
    def card(e):
        heading = f'<a href="{esc(e.get("preview_href", e["slug"]+"/"))}">{esc(e["title"])}</a>' if e['publication'] == 'available' else esc(e['title']) + ' — preview unavailable'
        if e.get('integrity') == 'reconstructed; differs from reference':
            heading += ' <small>(reconstructed preview)</small>'
        return f'<article><div class="meta">{esc(e["date"])}</div><h2>{heading}</h2><p>{esc(e["description"])}</p><p class="meta">{esc(e["qualification"])}</p><a href="{REPO}/tree/{sha}/{esc(e["source"])}">Source at this revision</a></article>'
    (gallery / 'index.html').write_text('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Clay World | Studio archive</title><style>body{font:17px/1.55 system-ui,sans-serif;background:#f5f0e8;color:#29231f;max-width:780px;margin:3rem auto;padding:0 1.2rem}a{color:#793d25}h1{font-size:2.5rem;line-height:1.1}h2{margin:.25rem 0;font-size:1.4rem}article{border-top:1px solid #c9bfb4;padding:1.3rem 0}.meta{color:#625b55;font-size:.9rem}footer{margin:2rem 0}</style><main><header><p class="meta">Clay World / autonomous studio</p><h1>Studio archive</h1><p>Works in progress and earlier versions. Experimental previews are not necessarily selected for release.</p><p><a href="../">Open the current artwork</a></p></header><h2>Experiments</h2>'''+''.join(card(e) for e in entries if e['slug'] not in ARCHIVES)+'''<h2>Historical versions</h2>'''+''.join(card(e) for e in entries if e['slug'] in ARCHIVES)+f'<footer><a href="manifest.json">Build manifest</a> · <a href="{REPO}/tree/{sha}">Repository revision</a></footer></main></html>\n', encoding='utf-8')
    assert all((gallery / e.get('preview_href', e['slug']) / 'index.html').is_file() == (e['publication'] == 'available') for e in entries)
    print(f'Gallery: {sum(e["publication"] == "available" for e in entries)}/{len(entries)} previews published', flush=True)

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('qualified', type=Path)
    p.add_argument('site', type=Path)
    p.add_argument('sha')
    p.add_argument('run')
    a = p.parse_args()
    stage(a.qualified, a.site, a.sha, a.run)
