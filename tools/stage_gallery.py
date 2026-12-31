"""Stage only explicitly registered, reviewed previews and exact historical builds."""
import argparse
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from restore_assets import restore_assets
from studio_gallery import render_gallery, restore_screenshots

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
    (site / 'current').mkdir()
    (site / '.nojekyll').touch()
    (site / 'build.json').write_text(json.dumps(dict(source_sha=sha, publication_run=run, validation='build only; full diagnostics optional', sha256=hashlib.sha256(current).hexdigest()), indent=2)+'\n')
    gallery = site / 'gallery'
    gallery.mkdir()
    original = 'a-world-without-instructions'
    (gallery / original).mkdir()
    (gallery / original / 'index.html').write_bytes(current)
    entries = [dict(slug=original, title='A world without instructions', date='Historical',
                    description='Explore the original Clay World in your browser.',
                    qualification='Standalone build from the studio source.', source='src',
                    sha256=hashlib.sha256(current).hexdigest(), publication='available')]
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
    used = set(ARCHIVES) | {original}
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
                preview = source / prebuilt
                if preview.is_file():
                    assert hashlib.sha256(preview.read_bytes()).hexdigest() == expected
                    publish_preview(preview, gallery, slug, expected, record, cache)
                else:
                    # Large reviewed standalone previews may reside in exact asset packs.
                    with tempfile.TemporaryDirectory() as directory:
                        work = Path(directory) / slug
                        shutil.copytree(source, work)
                        restore_assets(work, ROOT / 'experiments' / 'asset-packs')
                        preview = work / prebuilt
                        assert hashlib.sha256(preview.read_bytes()).hexdigest() == expected
                        publish_preview(preview, gallery, slug, expected, record, cache)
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
    missing = restore_screenshots(site, entries)
    print(f'Screenshots remaining: {len(missing)}')
    render_gallery(site, sha, entries)
    assert all((gallery / e.get('preview_href', e['slug']) / 'index.html').is_file() == (e['publication'] == 'available') for e in entries)
    print(f'Gallery: {sum(e["publication"] == "available" for e in entries)}/{len(entries)} previews published', flush=True)

    return len(missing)

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('qualified', type=Path)
    p.add_argument('site', type=Path)
    p.add_argument('sha')
    p.add_argument('run')
    a = p.parse_args()
    remaining = stage(a.qualified, a.site, a.sha, a.run)
    if 'GITHUB_OUTPUT' in os.environ:
        with open(os.environ['GITHUB_OUTPUT'], 'a') as out:
            print(f'missing={remaining}', file=out)
