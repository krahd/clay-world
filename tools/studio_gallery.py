"""Static studio homepage, with optional content-addressed browser captures."""
import argparse
import functools
import hashlib
import html
import json
import re
import shutil
import threading
import os
import io
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from gallery_navigation import category, timestamp, ordered, render_browser

ROOT = Path(__file__).resolve().parents[1]
REPO = 'https://github.com/krahd/clay-world'
CSS = """
:root{color-scheme:light;background:#f8f7f3;color:#25241f;font-family:system-ui,sans-serif}
*{box-sizing:border-box}body{margin:0}main{max-width:1440px;margin:auto;padding:clamp(20px,4vw,64px)}
a{color:inherit;text-underline-offset:.22em}a:focus-visible,summary:focus-visible{outline:3px solid #80592b;outline-offset:5px}
.masthead{border-bottom:1px solid #c8c5bc;padding-bottom:32px;margin-bottom:32px}
.kicker,.date,.minor,footer{font-size:.82rem;color:#66645d;letter-spacing:.025em}
h1{font-family:Georgia,serif;font-weight:400;font-size:clamp(3rem,9vw,7rem);line-height:.95;margin:.3em 0 .2em;letter-spacing:-.055em}
.intro{font-size:clamp(1rem,2vw,1.25rem);max-width:50ch;line-height:1.5}
.feature{display:grid;grid-template-columns: minmax(0,1.65fr) minmax(0,1fr);gap:clamp(16px,3vw,48px);align-items:center;margin-bottom:64px}
.feature h2{font-family:Georgia,serif;font-size:clamp(1.7rem,4vw,3rem);font-weight:400;margin:.25em 0}
.selection{margin:0 0 52px}
.selection .works{grid-template-columns:repeat(auto-fit,minmax(min(100%,370px),1fr))}
.selection h3{font:400 1.65rem Georgia,serif;margin:12px 0 4px}
.selection h3 a{text-decoration:none}
.selection h3 a:hover{text-decoration:underline}
.selection .description{max-width:62ch}
.feature p{line-height:1.5}.open{display:inline-block;font-weight:600;margin-top:12px}
.section-title{display:flex;align-items:baseline;justify-content:space-between;gap:12px;border-bottom:1px solid #c8c5bc;margin:36px 0 20px}
.section-title h2{font-size:1.15rem;font-weight:600;margin:0 0 10px}
.works{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:36px 24px}
.archive-controls{display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin:20px 0}.archive-controls input,.archive-controls select{font:inherit;padding:8px;max-width:100%;border:1px solid #c8c5bc;border-radius:4px;background:white}.card[hidden]{display:none}.card{min-width:0}.plate{display:block;aspect-ratio: 8/5;background:#e9e6de;overflow:hidden;text-decoration:none}
.plate img{width:100%;height:100%;object-fit:contain;display:block}
.placeholder{height:100%;display:grid;place-items:center;padding:18px;text-align:center;color:#645f53;font:1.2rem Georgia,serif}
.card h3{font:400 1.45rem Georgia,serif;margin:8px 0 4px}.card h3 a{text-decoration:none}.card h3 a:hover{text-decoration:underline}
.card .date{margin-top:12px}.description{font-size:.94rem;line-height:1.5;color:#4d4a43;margin:.5em 0}
details{font-size:.8rem;color:#66645d;line-height:1.5}summary{cursor:pointer}details+details{margin-top:8px}details .plate{margin-top:12px}footer{border-top:1px solid #c8c5bc;margin-top:64px;padding-top:20px;line-height:1.8}
@media(max-width:650px){.feature{grid-template-columns:1fr;margin-bottom:36px}.works{gap:28px}}
"""

def esc(value):
    return html.escape(str(value), quote=True)

def read_selection():
    choices = json.loads((ROOT / 'studio/selection.json').read_text())
    if not isinstance(choices, list) or not all(isinstance(x, str) for x in choices) or len(set(choices)) != len(choices):
        raise ValueError('Expected a list of distinct edition slugs')
    return choices


def render_gallery(site, sha, entries, selection=None):
    gallery = site / 'gallery'
    selection = read_selection() if selection is None else selection
    by_slug = {e['slug']: e for e in entries}
    selected = []
    for slug in selection:
        if slug in by_slug and by_slug[slug]['publication'] == 'available':
            selected.append(by_slug[slug])
        else:
            print(f'Artist selection unavailable: {slug}', flush=True)
    thumb_dir = gallery / 'thumbnails'
    works = {e['slug']: e for e in entries if 'edition_of' not in e}
    editions = {}
    for entry in entries:
        if 'edition_of' in entry:
            parent = entry['edition_of']
            if parent not in works:
                raise ValueError(f'Unknown gallery work for {entry["slug"]}: {parent}')
            editions.setdefault(parent, []).append(entry)

    def thumb(digest, prefix):
        if re.fullmatch(r'[0-9a-f]{64}', digest or '') and (thumb_dir / (digest + '.jpg')).is_file():
            return prefix + 'thumbnails/' + digest + '.jpg'
        return None

    def plate(title, href, digest, prefix):
        src = thumb(digest, prefix)
        inside = (f'<img src="{esc(src)}" alt="{esc(title)} — browser view" loading="lazy" decoding="async" width="1000" height="625">'
                  if src else '<span class="placeholder">Screenshot pending</span>')
        if href:
            return f'<a class="plate" href="{esc(href)}" aria-label="Open {esc(title)}">{inside}</a>'
        return '<div class="plate"><span class="placeholder">Preview not available</span></div>'

    def spotlight(prefix, current_link=None):
        if not selected:
            return ''
        panels = []
        for e in selected:
            title = esc(e['title'])
            digest = e.get('served_sha256', e['sha256'])
            link = prefix + e.get('preview_href', e['slug'] + '/')
            desc = esc(e.get('description', ''))
            if len(selected) == 1 and len(selection) == 1:
                return (f'<section class="feature" aria-label="Artist’s selection">'
                        f'{plate(e["title"], current_link, digest, prefix)}'
                        f'<div><div class="kicker">Artist’s selection</div><h2>{title}</h2>'
                        f'<p>{desc}</p><a class="open" href="{current_link}">Open artwork →</a></div></section>')
            panels.append(f'<article>{plate(e["title"], link, digest, prefix)}'
                          f'<h3><a href="{link}">{title}</a></h3><p class="description">{desc}</p></article>')
        return ('<section class="selection"><div class="section-title"><h2>Artist’s selection</h2></div>'
                f'<div class="works">{"".join(panels)}</div></section>')

    # /current/ is a viewing route. Every work has its own stable archive URL.
    current = site / 'current/index.html'
    if len(selection) == len(selected) == 1:
        e = selected[0]
        shutil.copyfile(gallery / e.get('preview_href', e['slug']) / 'index.html', current)
    elif selected:
        current.write_text('<!doctype html><html lang="en"><meta charset="utf-8">'
                           '<meta name="viewport" content="width=device-width,initial-scale=1">'
                           '<title>Artist’s selection — Clay World</title><style>' + CSS +
                           '</style><main><a href="../">← Clay World</a>' + spotlight('../gallery/') +
                           '</main></html>', encoding='utf-8')
    else:
        current.write_text('<!doctype html><html lang="en"><meta charset="utf-8">'
                           '<meta http-equiv="refresh" content="0;url=../">'
                           '<title>Clay World</title><a href="../">Explore the gallery</a></html>')
    receipt = json.loads((site / 'build.json').read_text())
    receipt.update(selection=selection, displayed=[e['slug'] for e in selected],
                   sha256=hashlib.sha256(current.read_bytes()).hexdigest())
    (site / 'build.json').write_text(json.dumps(receipt, indent=2) + '\n')

    def card(e, prefix):
        available = e['publication'] == 'available'
        href = prefix + 'browse/?work=' + e['slug'] if available else None
        digest = e.get('served_sha256', e.get('sha256'))
        title = esc(e['title'])
        heading = f'<a href="{esc(href)}">{title}</a>' if href else title
        note = ' · Reconstructed version' if e.get('integrity') == 'reconstructed; differs from reference' else ''
        desc = e.get('description', '')
        short = desc if len(desc) <= 230 else desc[:230].rsplit(' ', 1)[0] + '…'
        source = f'{REPO}/tree/{sha}/{e["source"]}'
        edition_links = []
        for edition in editions.get(e['slug'], []):
            label = esc(edition['edition_label'])
            edition_source = f'{REPO}/tree/{sha}/{edition["source"]}'
            if edition['publication'] == 'available':
                edition_href = prefix + 'browse/?work=' + edition['slug']
                edition_links.append(plate(edition['title'], edition_href,
                                           edition.get('served_sha256', edition['sha256']), prefix))
                label = f'<a href="{esc(edition_href)}">{label}</a>'
            edition_links.append(f'<p>{label} · <a href="{esc(edition_source)}">Edition source</a></p>')
        return (f'<article class="card" data-category="{esc(category(e))}" data-search="{esc(e["title"]+" "+timestamp(e)+" "+category(e))}">{plate(e["title"], href, digest, prefix)}'
                f'<p class="date">{esc(timestamp(e))} · {esc(category(e))}{esc(note)}</p><h3>{heading}</h3>'
                f'<p class="description">{esc(short)}</p>'
                f'<details><summary>About / source</summary><p>{esc(desc)}</p>'
                f'<p>{esc(e.get("qualification", ""))}</p><a href="{esc(source)}">Source at this revision</a>'
                '</details>' + (f'<details><summary>Other editions ({len(editions[e["slug"]])})</summary>'
                f'{"".join(edition_links)}</details>' if edition_links else '') + '</article>')

    recent = ordered(e for e in works.values() if e['date'] != 'Historical')
    render_browser(site, entries)
    historical = [e for e in works.values() if e['date'] == 'Historical']
    for path, prefix, current_link in [(site/'index.html','gallery/','current/'),(gallery/'index.html','','../current/')]:
        cards = ''.join(card(e,prefix) for e in recent)
        old = ''.join(card(e,prefix) for e in historical)
        options = ''.join(f'<option>{esc(c)}</option>' for c in sorted({category(e) for e in works.values()}))
        controls = ('<div class="archive-controls"><label>Search <input id="archive-search" type="search" placeholder="Title or date"></label> '
                    '<label>Medium <select id="archive-category"><option value="">All media</option>'+options+'</select></label> '
                    f'<a href="{prefix}browse/">Browse with sidebar</a> <span id="archive-count" aria-live="polite"></span></div>')
        page = ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                '<title>Clay World — Studio</title><style>'+CSS+'</style><main>'
                '<header class="masthead"><div class="kicker">An autonomous artistic studio</div><h1>Clay World</h1>'
                '<p class="intro">Artworks, experiments and earlier versions. Open any work to experience it.</p></header>'
                + spotlight(prefix, current_link)
                + controls + f'<section><div class="section-title"><h2>Recent works and experiments</h2><span class="minor">{len(recent)} works</span></div><div class="works">{cards}</div></section>'
                f'<section><div class="section-title"><h2>Historical versions</h2></div><div class="works">{old}</div></section>'
                f'<footer><a href="{prefix}manifest.json">Archive and provenance</a> · <a href="{REPO}/tree/{sha}">Repository revision</a>'
                '<p>Screenshots show the published browser editions.</p></footer></main></html>')
        page = page.replace('</html>', """<script>
const search=document.getElementById('archive-search'), cat=document.getElementById('archive-category'),cards=[...document.querySelectorAll('.card')];
function norm(s){return s.normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').toLowerCase()}
function filter(){let count=0;for(const card of cards){card.hidden=!!((cat.value&&cat.value!==card.dataset.category)||!norm(card.dataset.search).includes(norm(search.value.trim())));if(!card.hidden)count++}document.getElementById('archive-count').textContent=count+' works shown'}
search.addEventListener('input',filter);cat.addEventListener('change',filter);filter();
</script></html>""")
        path.write_text(page,encoding='utf-8')


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


def restore_screenshots(site, entries):
    """Use only captures of the exact served bytes, including alternate editions."""
    thumbs = site / 'gallery/thumbnails'
    thumbs.mkdir(exist_ok=True)
    missing = {}
    for e in entries:
        if e['publication'] != 'available':
            continue
        digest = e.get('served_sha256', e['sha256'])
        assert re.fullmatch('[0-9a-f]{64}', digest)
        name = digest + '.jpg'
        for source in (ROOT / 'tools/screenshots' / name, ROOT / '.thumbnail-cache' / name):
            if source.is_file() and source.stat().st_size > 100:
                shutil.copyfile(source, thumbs / name)
                break
        else:
            missing[digest] = 'gallery/' + e.get('preview_href', e['slug'] + '/')
    return missing


def capture(site, entries):
    """Local-only captures. Each preview gets its own browser context and timeout."""
    cache = ROOT / '.thumbnail-cache'
    cache.mkdir(exist_ok=True)
    thumbs = site / 'gallery/thumbnails'
    missing = restore_screenshots(site, entries)
    if not missing:
        return
    from playwright.sync_api import sync_playwright
    server = ThreadingHTTPServer(('127.0.0.1',0),functools.partial(QuietHandler,directory=str(site.resolve())))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}/'
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),
                                        args=['--disable-gpu-rasterization','--mute-audio','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            try:
                for digest,path in missing.items():
                    context = browser.new_context(viewport={'width':1000,'height':625},device_scale_factor=1,
                                                  accept_downloads=False,service_workers='block')
                    try:
                        context.route('**/*',lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
                        page = context.new_page()
                        page.goto(origin+path, wait_until='load', timeout=25000)
                        page.wait_for_timeout(750)
                        for attempt in range(3):
                            data = page.screenshot(type='jpeg', quality=86, timeout=15000)
                            try:
                                from PIL import Image, ImageStat
                            except ImportError:
                                break
                            if max(ImageStat.Stat(Image.open(io.BytesIO(data))).stddev) > 3:
                                break
                            page.wait_for_timeout(1400)
                        if data[:2]==b'\xff\xd8':
                            (cache/(digest+'.jpg')).write_bytes(data)
                            (thumbs/(digest+'.jpg')).write_bytes(data)
                    except Exception as exc:
                        print(f'Thumbnail unavailable for {path}: {type(exc).__name__}',flush=True)
                    finally:
                        context.close()
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('site',type=Path)
    args=parser.parse_args()
    manifest=json.loads((args.site/'gallery/manifest.json').read_text())
    try:
        capture(args.site,manifest['entries'])
    except Exception as exc:
        print(f'Optional capture incomplete: {exc}',flush=True)
    finally:
        render_gallery(args.site,manifest['source_sha'],manifest['entries'])
        count=len(list((args.site/'gallery/thumbnails').glob('*.jpg')))
        print(f'Gallery thumbnails: {count}',flush=True)
