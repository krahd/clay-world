from pathlib import Path
import sys
p=Path(__file__).resolve().parent
Path(sys.argv[1]).write_text((p/'index.template.html').read_text().replace('/* MODEL */',(p/'model.js').read_text()).replace('/* VIEW */',(p/'view.js').read_text()))
