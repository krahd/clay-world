"""Gallery adapter: reproduce the original archived build."""
from pathlib import Path
import subprocess, sys
root = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, str(root/'build.py'), str(Path(sys.argv[1]).resolve()), "--cast"], cwd=root, check=True)
