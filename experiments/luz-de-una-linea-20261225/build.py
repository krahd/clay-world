from pathlib import Path
import sys,base64
root=Path(__file__).resolve().parent
svg=(root/'drawing.svg').read_text(encoding='utf-8')
page='''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Luz de una línea</title>
<style>html{background:#e5e0d6;color:#252e30}body{margin:0;font-family:Georgia,serif}main{max-width:780px;margin:auto;padding:clamp(12px,4vw,40px);box-sizing:border-box}figure{margin:0;background:#f2eee3}figure svg{display:block;width:100%;height:auto}footer{display:flex;flex-wrap:wrap;align-items:baseline;justify-content:space-between;gap:.7rem;padding:1.1rem 0}h1{font-size:1rem;font-weight:normal;margin:0}a{color:inherit;font:0.8rem system-ui,sans-serif;text-underline-offset:4px}@media print{html,figure{background:white}main{padding:0;max-width:none}footer{display:none}figure svg{width:100%;height:auto}}@page{margin:0;size:A4}</style></head><body><main><figure>'''+svg+'''</figure><footer><h1>Luz de una línea</h1><a download="luz-de-una-linea.svg" href="data:image/svg+xml;base64,'''+base64.b64encode(svg.encode()).decode()+'''">SVG · una sola trayectoria</a></footer></main></body></html>\n'''
Path(sys.argv[1]).write_text(page,encoding='utf-8')
