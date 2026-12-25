from pathlib import Path
import sys

def main(out):
    Path(out).write_bytes(Path(__file__).with_name('work.html').read_bytes())
if __name__=='__main__': main(sys.argv[1])
