import base64, pathlib, subprocess, sys
root=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]).resolve();out.mkdir(parents=True,exist_ok=True)
subprocess.run([sys.executable,'-B',str(root/'render.py'),str(out/'print.png')],check=True)
(out/'preview.html').write_text((root/'template.html').read_text(encoding='utf-8').replace('@@IMAGE@@',base64.b64encode((out/'print.png').read_bytes()).decode('ascii')),encoding='utf-8')
