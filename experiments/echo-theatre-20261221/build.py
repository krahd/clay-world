from pathlib import Path
p=Path(__file__).resolve().parent
(p/'echo-theatre.html').write_text((p/'index.template.html').read_text().replace('/*MODEL*/',(p/'model.js').read_text()).replace('/*APP*/',(p/'app.js').read_text()))
