from pathlib import Path
import base64,sys
p=Path(__file__).resolve().parents[1]
s=(p/'index.template.html').read_text().replace("'FIELD_DATA'", "'"+base64.b64encode((p/'assets/field.bin').read_bytes()).decode()+"'").replace('SPEC_DATA',(p/'modes.json').read_text().strip()).replace('/* MODEL */',(p/'model.js').read_text()).replace('/* VIEW */',(p/'view.js').read_text())
Path(sys.argv[1]).write_text(s)
