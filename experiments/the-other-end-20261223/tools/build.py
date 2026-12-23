from pathlib import Path
import random,sys
root=Path(__file__).resolve().parents[1];r=random.Random(2381)
grain=[]
for _ in range(3400):
 x=r.uniform(30,870);y=r.uniform(30,630)
 if 430<x<470:continue
 grain.append(f'<path d="M{x:.2f} {y:.2f}l{r.uniform(.25,2):.2f} {r.uniform(-.8,.8):.2f}" stroke="#5b594f" stroke-width=".65"/>')
html=(root/'template.html').read_text().replace('<!--MODEL-->',(root/'model.js').read_text()).replace('<!--GRAIN-->',''.join(grain));Path(sys.argv[1]).write_text(html)
