"""Gallery adapter; retains the laboratory's exact offline build."""
import subprocess, sys, shutil
from pathlib import Path
root = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, str(root/'build.py')], cwd=root, check=True)
shutil.copyfile(root/'shadow-commons.html', Path(sys.argv[1]).resolve())
