"""Static studio homepage, with optional content-addressed browser captures."""
import argparse
import functools
import hashlib
import html
import json
import re
import shutil
import threading
import time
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
.feature p{line-height:1.5}.open{display:inline-block;font-weight:600;margin-top:12px}
.section-title{display:flex;align-items:baseline;justify-content:space-between;gap:12px;border-bottom:1px solid #c8c5bc;margin:36px 0 20px}
.section-title h2{font-size:1.15rem;font-weight:600;margin:0 0 10px}
.works{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:36px 24px}
.archive-controls{display:flex;align-items:center;gap:16px;flex-wrap:wrap;margin:20px 0}.archive-controls input,.archive-controls select{font:inherit;padding:8px;max-width:100%;border:1px solid #c8c5bc;border-radius:4px;background:white}.card[hidden]{display:none}.card{min-width:0}.plate{display:block;aspect-ratio: 8/5;background:#e9e6de;overflow:hidden;text-decoration:none}
.plate img{width:100%;height:100%;object-fit:contain;display:block}
.placeholder{height:100%;display:grid;place-items:center;padding:18px;text-align:center;color:#645f53;font:1.2rem Georgia,serif}
.card h3{font:400 1.45rem Georgia,serif;margin:8px 0 4px}.card h3 a{text-decoration:none}.card h3 a:hover{text-decoration:underline}
.card .date{margin-top:12px}.description{font-size:.94rem;line-height:1.5;color:#4d4a43;margin:.5em 0}
details{font-size:.8rem;color:#66645d;line-height:1.5}summary{cursor:pointer}footer{border-top:1px solid #c8c5bc;margin-top:64px;padding-top:20px;line-height:1.8}
@media(max-width:650px){.feature{grid-template-columns:1fr;margin-bottom:36px}.works{gap:28px}}
"""

def esc(value):
    return html.escape(str(value), quote=True)

def render_gallery(site, sha, entries):
    gallery = site / 'gallery'
    featured = json.loads((site / 'build.json').read_text())
    current_hash = featured['sha256']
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
        inside = (f'<img src="{esc(src)}" alt="{esc(title)} — initial view" loading="lazy" decoding="async" width="1000" height="625">'
                  if src else '<span class="placeholder">Open work to experience it</span>')
        if href:
            return f'<a class="plate" href="{esc(href)}" aria-label="Open {esc(title)}">{inside}</a>'
        return '<div class="plate"><span class="placeholder">Preview not available</span></div>'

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
                label = f'<a href="{esc(edition_href)}">{label}</a>'
            edition_links.append(f'<p>{label} · <a href="{esc(edition_source)}">Edition source</a></p>')
        return (f'<article class="card" data-category="{esc(category(e))}" data-search="{esc(e["title"]+" "+timestamp(e)+" "+category(e))}">{plate(e["title"], href, digest, prefix)}'
                f'<p class="date">{esc(timestamp(e))} · {esc(category(e))}{esc(note)}</p><h3>{heading}</h3>'
                f'<p class="description">{esc(short)}</p>'
                f'<details><summary>About / source</summary><p>{esc(desc)}</p>'
                f'<p>{esc(e.get("qualification", ""))}</p><a href="{esc(source)}">Source at this revision</a>'
                f'{"".join(edition_links)}</details></article>')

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
                f'<section class="feature">{plate("Current artwork",current_link,current_hash,prefix)}'
                '<div><div class="kicker">Current artwork</div><h2>A world without instructions</h2>'
                f'<p>The previously selected work, preserved independently of the studio archive.</p><a class="open" href="{current_link}">Experience the current artwork</a></div></section>'
                + controls + f'<section><div class="section-title"><h2>Recent works and experiments</h2><span class="minor">{len(recent)} works</span></div><div class="works">{cards}</div></section>'
                f'<section><div class="section-title"><h2>Historical versions</h2></div><div class="works">{old}</div></section>'
                f'<footer><a href="{prefix}manifest.json">Archive and provenance</a> · <a href="{REPO}/tree/{sha}">Repository revision</a>'
                '<p>Images are initial views of actual browser editions, when available; no screenshot is required to open a work.</p></footer></main></html>')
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


def capture(site, entries, seconds=180):
    """Best effort, bounded, offline except for serving the reviewed local site."""
    cache = ROOT / '.thumbnail-cache'
    cache.mkdir(exist_ok=True)
    gallery = site / 'gallery'
    thumbs = gallery / 'thumbnails'
    thumbs.mkdir(exist_ok=True)
    current_hash = json.loads((site / 'build.json').read_text())['sha256']
    ordered = sorted(entries,key=lambda e:e['date'] if e['date']!='Historical' else '', reverse=True)
    targets = [(current_hash,'current/')]
    targets.extend((e.get('served_sha256',e.get('sha256')), 'gallery/'+e.get('preview_href',e['slug']+'/'))
                   for e in ordered if e['publication']=='available' and 'edition_of' not in e)
    missing = []
    seen = set()
    for digest, path in targets:
        if not re.fullmatch(r'[0-9a-f]{64}', digest or '') or digest in seen:
            continue
        seen.add(digest)
        src = site/path/'index.html'
        if not src.is_file() or hashlib.sha256(src.read_bytes()).hexdigest()!=digest:
            continue
        cached = cache/(digest+'.jpg')
        if cached.is_file() and cached.stat().st_size > 100:
            shutil.copyfile(cached,thumbs/cached.name)
        else:
            missing.append((digest,path))
    if not missing:
        return
    from playwright.sync_api import sync_playwright
    server = ThreadingHTTPServer(('127.0.0.1',0),functools.partial(QuietHandler,directory=str(site.resolve())))
    threading.Thread(target=server.serve_forever,daemon=True).start()
    origin = f'http://127.0.0.1:{server.server_port}/'
    deadline = time.monotonic()+seconds
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(args=['--mute-audio','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
            try:
                for digest,path in missing:
                    if time.monotonic()>=deadline:
                        break
                    context = browser.new_context(viewport={'width':1000,'height':625},device_scale_factor=1,
                                                  accept_downloads=False,service_workers='block')
                    try:
                        context.route('**/*',lambda route: route.continue_() if route.request.url.startswith(origin) else route.abort())
                        page = context.new_page()
                        page.goto(origin+path,wait_until='domcontentloaded',timeout=3000)
                        page.wait_for_timeout(200)
                        data = page.screenshot(type='jpeg',quality=76,timeout=2500)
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
