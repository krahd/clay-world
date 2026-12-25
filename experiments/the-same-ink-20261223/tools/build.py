import pathlib, sys
p=pathlib.Path(__file__).resolve().parents[1]
pathlib.Path(sys.argv[1]).write_bytes((p/'template.html').read_bytes())
