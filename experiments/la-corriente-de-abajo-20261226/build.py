"""Build the self-contained browser edition, without external assets."""
from pathlib import Path
import sys
Path(sys.argv[1]).write_bytes(Path(__file__).with_name('index.html').read_bytes())
