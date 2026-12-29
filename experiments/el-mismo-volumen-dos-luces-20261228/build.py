"""Build the standalone reading/viewing edition from the exact rendered master."""
from pathlib import Path
import base64
root=Path(__file__).parent
image=base64.b64encode((root/'installation.jpg').read_bytes()).decode('ascii')
html='''<!doctype html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>El mismo volumen: dos luces</title><style>
*{box-sizing:border-box}html{background:#eae7df;color:#322f29;font-family:Georgia,serif}body{margin:0}main{max-width:1240px;margin:auto;padding:24px 28px 32px}header{display:flex;justify-content:space-between;align-items:baseline;gap:16px;margin-bottom:15px}h1{font-size:clamp(1.3rem,3vw,2.3rem);font-weight:400;letter-spacing:-.035em;margin:0}small,figcaption{font:12px/1.4 system-ui,sans-serif;color:#706a5e}figure{margin:0}img{display:block;width:100%;height:auto}figcaption{margin-top:12px} @media(max-width:500px){main{padding:18px 12px}header{display:block}small{display:block;margin-top:5px}}
</style></head><body><main><header><h1>El mismo volumen: dos luces</h1><small>2026</small></header><figure><img alt="Una escultura maciza, entre dos paredes. Su sombra izquierda tiene forma de persona sentada; la derecha, de silla vacía." src="data:image/jpeg;base64,'''+image+'''"><figcaption>Estudio de instalación. Geometría y proyección de sombras calculadas; no es una fotografía de una instalación física.</figcaption></figure></main></body></html>\n'''
(root/'index.html').write_text(html,encoding='utf-8')
