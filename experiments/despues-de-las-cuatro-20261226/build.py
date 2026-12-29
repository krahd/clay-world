"""Generate standalone browser edition and silent MP4 from original source."""
from pathlib import Path
import sys, subprocess, base64
here=Path(__file__).resolve().parent
out=Path(sys.argv[1]).resolve(); out.parent.mkdir(parents=True,exist_ok=True)
movie=out.with_suffix('.mp4')
if len(sys.argv)<3 or sys.argv[2]!='--existing-video':
 subprocess.run([sys.executable,'-B',str(here/'render.py'),str(movie)],check=True)
encoded=base64.b64encode(movie.read_bytes()).decode('ascii')
page='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Después de las cuatro</title><style>html{color-scheme:dark;background:#151513;color:#c8c6bc}body{margin:0;min-height:100svh;display:grid;place-items:center;font:14px system-ui,sans-serif}main{width:min(94vw,1100px);padding:24px 0}video{display:block;width:100%;aspect-ratio:8/5;background:#151513}footer{display:flex;justify-content:space-between;gap:16px;align-items:baseline;margin-top:13px}h1{font-size:14px;font-weight:400;letter-spacing:.03em;margin:0}span{font-size:12px;color:#a8a69d;text-align:right}</style></head><body><main><video controls playsinline preload="metadata" aria-label="Después de las cuatro, película muda de 64 segundos" src="data:video/mp4;base64,VIDEO"></video><footer><h1>Después de las cuatro</h1><span>64 s · sin sonido</span></footer></main></body></html>'''
out.write_text(page.replace('VIDEO',encoded),encoding='utf-8')
