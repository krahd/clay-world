"""Gallery entry point; delegate to the unchanged original builder."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).resolve().parents[1] / 'build.py'), run_name='__main__')
