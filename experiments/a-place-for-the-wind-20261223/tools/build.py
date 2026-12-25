from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
output=Path(sys.argv[1]);output.parent.mkdir(parents=True,exist_ok=True)
output.write_text((root/'template.html').read_text().replace('/*MODEL*/',(root/'model.js').read_text()),encoding='utf-8')
