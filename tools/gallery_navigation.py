"""Archive navigation separate from immutable artwork files."""
import html
import json
import re
from pathlib import Path

def category(e):
    if e.get('category'):
        return e['category']
    if e.get('date') == 'Historical':
        return 'Historical'
    s = e.get('description','').lower()
    slug = e['slug']
    if slug.startswith(('a-place-for-the-wind-','two-inhabitants-','one-wall-')):
        return 'Other studies'
    if slug.startswith(('la-marca-de-arriba-','dos-llamadas-','mientras-desmontan-','hasta-la-ventanilla-','antes-de-apagar-')):
        return 'Text and performance'
    if re.search(r'short fiction|short story|fictional letter|fiction in|fiction,|relato|ficción|one-act|stage piece|dramatic text|short play|reading work|reading edition|poem|poema|telephone conversation|literary|artist book|fictional conversation|typographic study|two-room play|one-scene play',s):
        return 'Text and performance'
    if re.search(r'electroacoustic|electroacústic|stereo composition|sound composition|musical composition|electronic composition|sound study|audible score|resonan|sounding|stereo sound|sound edition',s) and not re.search(r'silent|sin sonido',s):
        return 'Sound and music'
    if re.search(r'silent|sin sonido|moving image|moving drawing|moving print|computational film|animated drawing|kinetic|time-based|travelling aperture|moving shadow|película',s):
        return 'Moving image'
    if re.search(r'sculptur|voxel|installation|three-dimensional|clay body|ceramic body|ceramic relief|clay-like|ceramic object|ceramic surface|ceramic plates|ceramic bodies|clay vessel',s):
        return 'Sculpture and spatial'
    if re.search(r'participatory|two people|two persons|two participants|interactive|gesture|touch|visitor|drag|two hands|two personas|dos personas|interacción',s):
        return 'Interactive'
    if re.search(r'print|photograph|drawing|textile|impression|monotype|ink|dibujo|tinta|paper|sheet|woven',s):
        return 'Image and print'
    return 'Other studies'

def timestamp(e):
    # A date alone is not a time of day. Only use explicitly recorded time.
    if e.get('created_at'):
        return e['created_at']
    m = re.search(r'-(20\d{6})-(\d{2})(\d{2})$',e['slug'])
    if m and int(m[2]) < 24 and int(m[3]) < 60:
        return e['date'] + ' ' + m[2] + ':' + m[3]
    return e['date']

def ordered(entries):
    return sorted(entries,key=lambda e: (e['date'] != 'Historical',timestamp(e),e['slug']),reverse=True)

def esc(s):
    return html.escape(str(s),quote=True)

def render_browser(site, entries):
    d = site/'gallery'/'browse'
    d.mkdir(exist_ok=True)
    rows = []
    for e in ordered(entries):
        href = '../'+e.get('preview_href',e['slug']+'/') if e['publication']=='available' else None
        rows.append(dict(slug=e['slug'],title=e['title'],date=timestamp(e),category=category(e),href=href))
    data = json.dumps(rows,ensure_ascii=False).replace('<','\\u003c')
    page = BROWSER.replace('__ROWS__',data)
    (d/'index.html').write_text(page,encoding='utf-8')

BROWSER = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Clay World — Browse</title>
<style>
:root{color-scheme:light;font-family:system-ui,sans-serif;background:#f8f7f3;color:#25241f}*{box-sizing:border-box}body{margin:0;height:100dvh;display:grid;grid-template-rows:auto minmax(0,1fr)}a{color:inherit}button,input,select{font:inherit;color:inherit}button,select,input{padding:.5rem;border:1px solid #aaa69b;background:white;border-radius:4px}button:disabled{opacity:.45}button:not(:disabled){cursor:pointer}a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #80592b;outline-offset:2px}
header{padding:12px 16px;border-bottom:1px solid #c8c5bc;display:flex;gap:12px;align-items:center;flex-wrap:wrap}header strong{flex:1;min-width:12rem;font-family:Georgia,serif;font-size:1.2rem;font-weight:400}#meta{font-size:.8rem;color:#66645d}#layout{display:grid;grid-template-columns:minmax(240px,300px) minmax(0,1fr);min-height:0}aside{overflow:auto;border-right:1px solid #c8c5bc;padding:12px;overscroll-behavior:contain}.filters{position:sticky;top:0;background:#f8f7f3;padding-bottom:8px;display:grid;gap:8px}.filters input,.filters select{width:100%}#list{list-style:none;padding:0;margin:0}#list a{display:block;text-decoration:none;padding:10px 8px;border-bottom:1px solid #dedbd3}#list a[aria-current]{background:#e2ded3;border-left:3px solid #80592b}#list small{display:block;color:#66645d;margin-top:3px}#list .unavailable{padding:10px 8px;color:#66645d}main{min-height:0;position:relative;background:#fff}[hidden]{display:none!important}iframe{width:100%;height:100%;border:0;display:block}#message{padding:24px}#toggle{display:inline-block}body.hide-list #layout{grid-template-columns:1fr}body.hide-list aside{display:none}
@media(max-width:700px){#toggle{display:inline-block}#layout{grid-template-columns:1fr}aside{position:absolute;top:0;bottom:0;left:0;width:min(86vw,330px);z-index:2;background:#f8f7f3;box-shadow:4px 0 20px #0002}#layout{position:relative}header{gap:8px}header strong{flex-basis:100%;order:-1}main{grid-column:1}}
</style><header><a href="../../">Gallery</a><button id="toggle" aria-controls="sidebar" aria-expanded="true">Works</button><button id="prev">← Previous</button><button id="next">Next →</button><strong id="title">Browse the archive <span id="meta"></span></strong><a id="direct" href="../" target="_blank" rel="noopener">Open original</a></header>
<div id="layout"><aside id="sidebar" aria-label="All works"><div class="filters"><label for="search">Search works</label><input id="search" type="search" placeholder="Title or date"><label for="category">Medium</label><select id="category"><option value="">All media</option></select><small id="count" aria-live="polite"></small></div><ul id="list"></ul></aside><main><p id="message" hidden></p><iframe id="work" title="Artwork" allow="fullscreen; autoplay" hidden></iframe></main></div>
<script type="application/json" id="data">__ROWS__</script><script>
const rows=JSON.parse(document.getElementById('data').textContent), byId=id=>document.getElementById(id);
const search=byId('search'), category=byId('category'), list=byId('list'), frame=byId('work'), toggle=byId('toggle');
let selected=null, visible=[];
for(const name of [...new Set(rows.map(x=>x.category))].sort()){const o=document.createElement('option');o.value=o.textContent=name;category.append(o)}
function normalized(s){return s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase()}
function setSidebar(open){document.body.classList.toggle('hide-list',!open);toggle.setAttribute('aria-expanded',String(open))}
if(matchMedia('(max-width:700px)').matches)setSidebar(false);
toggle.onclick=()=>setSidebar(document.body.classList.contains('hide-list'));
function filter(){const q=normalized(search.value.trim());visible=rows.filter(e=>(!category.value||e.category===category.value)&&normalized(e.title+' '+e.date+' '+e.category).includes(q));list.replaceChildren();
for(const e of visible){const li=document.createElement('li'), a=document.createElement(e.href?'a':'div');a.textContent=e.title;if(e.href){a.href='?work='+encodeURIComponent(e.slug);if(e.slug===selected?.slug)a.setAttribute('aria-current','page');a.onclick=ev=>{if(ev.ctrlKey||ev.metaKey||ev.shiftKey||ev.altKey)return;ev.preventDefault();select(e,true);if(matchMedia('(max-width:700px)').matches)setSidebar(false)}}else a.className='unavailable';const small=document.createElement('small');small.textContent=e.date+' · '+e.category+(e.href?'':' · preview unavailable');a.append(small);li.append(a);list.append(li)}byId('count').textContent=visible.length+' of '+rows.length+' entries';buttons()}
function sequence(){const playable=visible.filter(e=>e.href);return playable.some(e=>e.slug===selected?.slug)?playable:rows.filter(e=>e.href)}
function buttons(){const seq=sequence(), i=seq.findIndex(e=>e.slug===selected?.slug);byId('prev').disabled=i<=0;byId('next').disabled=i<0||i>=seq.length-1}
function select(e,push){if(!e)return;selected=e;if(push)history.pushState(null,'','?work='+encodeURIComponent(e.slug));byId('title').textContent=e.title+' — '+e.date+' · '+e.category;document.title=e.title+' — Clay World';byId('direct').hidden=!e.href;byId('message').hidden=!!e.href;frame.hidden=!e.href;if(e.href){frame.src=e.href;frame.title=e.title;byId('direct').href=e.href}else{frame.removeAttribute('src');byId('message').textContent='Preview unavailable.'}filter();list.querySelector('[aria-current]')?.scrollIntoView({block:'nearest'});}
function move(step){const seq=sequence(),i=seq.findIndex(e=>e.slug===selected?.slug);if(seq[i+step])select(seq[i+step],true)}
byId('prev').onclick=()=>move(-1);byId('next').onclick=()=>move(1);search.oninput=filter;category.onchange=filter;
function fromURL(){return rows.find(e=>e.slug===new URLSearchParams(location.search).get('work'))||rows.find(e=>e.href)}
addEventListener('popstate',()=>select(fromURL(),false));filter();select(fromURL(),false);
</script></html>"""
