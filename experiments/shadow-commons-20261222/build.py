from pathlib import Path
p=Path(__file__).parent
s=(p/'index.template.html').read_text().replace('/*MODEL*/',(p/'model.js').read_text()).replace('/*APP*/',(p/'app.js').read_text())
(p/'shadow-commons.html').write_text(s)
