from pathlib import Path
import sys,subprocess
s=Path(sys.argv[1]).read_text().split('<script>',1)[1].split('const canvas=',1)[0]
checks='''
const err=(a,b)=>Math.max(...a.map((p,i)=>Math.hypot(p[0]-b[i][0],p[1]-b[i][1])));
let max=0;for(let i=0;i<=390;i++){const t=4+i/10;max=Math.max(max,err(points(t),points(91-t)));}
if(starts.length!==1064 || max>1e-9 || err(points(95),starts)>1e-9 || err(points(43),starts)<100)throw Error('reversal');
console.log(JSON.stringify({points:starts.length,max_time_reversal_error:max,endpoint_error:err(points(95),starts),midpoint_max_displacement:err(points(43),starts)}));
'''
subprocess.run(['node','-e',s+checks],check=True)
