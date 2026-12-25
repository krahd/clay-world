import base64,json,pathlib,subprocess,sys,tempfile
root=pathlib.Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as d:
    f=pathlib.Path(d)/'motion.bin'
    meta=json.loads(subprocess.check_output(['node',str(root/'simulation.cjs'),str(f)]))
    html=(root/'template.html').read_text().replace('@@DATA@@',base64.b64encode(f.read_bytes()).decode()).replace('@@RELEASE@@',repr(meta['seconds']))
    pathlib.Path(sys.argv[1]).write_text(html)
