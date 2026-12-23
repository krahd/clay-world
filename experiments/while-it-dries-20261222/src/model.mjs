// A drying, adhered ceramic skin. Stylised triangular spring network; fractures
// remove load-bearing bonds. Water alters the rest length, not the paint alone.
export const N=512,DT=1/30;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
export function radius(t){const a=t-.12;return (Math.abs(Math.cos(a)/.75)**3.2+Math.abs(Math.sin(a)/.87)**3.2)**(-1/3.2)+.028*Math.sin(3*t+.2)+.019*Math.cos(5*t-1)+.012*Math.sin(9*t);}
export function inside(x,y,margin=0){return Math.hypot(x,y)<radius(Math.atan2(y,x))-margin;}
function rng(seed){return()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};}
const S=.048,H=S*Math.sqrt(3)/2;
export function create(seed=42719){
 const random=rng(seed),nodes=[],edges=[],tri=[],map=new Map(),em=new Map(),len=N*N;
 const s={seed,time:0,marks:0,broken:0,nodes,edges,tri,base:new Float32Array(len),grain:new Float32Array(len),mask:new Uint8Array(len),edge:new Float32Array(len),wet:new Float32Array(len),gap:new Float32Array(len),lip:new Float32Array(len),height:new Float32Array(len),brokenEdges:[]};
 // Lattice jitter and slowly varying clay composition are fixed before play.
 for(let j=-24;j<=24;j++)for(let i=-24;i<=24;i++){
  const x=(i+.5*(j&1))*S+(random()-.5)*S*.35,y=j*H+(random()-.5)*S*.35;
  if(!inside(x,y,.006))continue;
  const k=nodes.length;map.set(`${i},${j}`,k);const d=radius(Math.atan2(y,x))-Math.hypot(x,y);
  nodes.push({x,y,px:x,py:y,fx:0,fy:0,m:.82+.055*Math.sin(x*5+y*4)+.035*Math.cos(y*7-x*2),next:1,evap:.84+.15*Math.sin(x*9+y*4)+.10*Math.cos(y*13-x*3)+.26*Math.exp(-d/.12),pin:.043+.014*Math.sin(x*8+y*5),bonds:[],d});
 }
 function edge(a,b,t){if(a>b)[a,b]=[b,a];const key=`${a},${b}`;let e=em.get(key);if(e===undefined){const p=nodes[a],q=nodes[b],l=Math.hypot(p.x-q.x,p.y-q.y),x=(p.x+q.x)/2,y=(p.y+q.y)/2;e=edges.length;em.set(key,e);edges.push({a,b,l,ts:[],broken:false,stress:0,tough:.071+.024*random()+.007*Math.sin(x*21+y*9)+.004*Math.cos(y*18-x*8),born:0});p.bonds.push(e);q.bonds.push(e);}edges[e].ts.push(t);return e;}
 function triangle(a,b,c){if([a,b,c].some(k=>k===undefined))return;const t=tri.length;tri.push({a,b,c,edges:[edge(a,b,t),edge(b,c,t),edge(c,a,t)],cracks:0});}
 for(let j=-24;j<24;j++)for(let i=-24;i<24;i++){
  const a=map.get(`${i},${j}`),b=map.get(`${i+1},${j}`),c=map.get(`${i},${j+1}`),d=map.get(`${i+1},${j+1}`);
  if(j&1){triangle(a,b,d);triangle(a,d,c);}else{triangle(a,b,c);triangle(b,d,c);}
 }
 // Precompute pixel-to-local-node interpolation (four nearest lattice samples).
 // Map only near the pixel, rather than scanning the entire mesh each frame.
 s.ids=new Int32Array(len*3);s.weights=new Float32Array(len*3);
 for(let j=0;j<N;j++)for(let i=0;i<N;i++){
  const x=i*2/(N-1)-1,y=j*2/(N-1)-1,k=j*N+i,t=Math.atan2(y,x),r=Math.hypot(x,y),d=radius(t)-r;if(d<=0)continue;
  s.mask[k]=1;s.edge[k]=Math.min(1,d*(N-1)/2.1);
  const fine=random()-.5,med=.55*Math.sin(x*82+y*27+2.6*Math.sin(y*14))+.45*Math.cos(x*39-y*63+2.9*Math.sin(x*17)),broad=.53*Math.sin(x*9+y*8+2*Math.sin(y*5))+.47*Math.cos(y*13-x*7+2*Math.sin(x*4));
  s.grain[k]=.60*fine+.20*med+.38*broad;s.base[k]=.022*Math.sqrt(Math.min(1,d/.045))+.012*(1-r*r)+.002*broad+.0005*med+.0006*fine;
  const row=Math.round(y/H),nearest=[];
  for(let l=row-1;l<=row+1;l++){const col=Math.round(x/S-.5*(l&1));for(let m=col-1;m<=col+1;m++){const a=map.get(`${m},${l}`);if(a===undefined)continue;const p=nodes[a],dd=(p.x-x)**2+(p.y-y)**2;nearest.push([dd,a]);}}
  nearest.sort((a,b)=>a[0]-b[0]);let total=0;for(let z=0;z<3;z++){const [dd,a]=nearest[Math.min(z,nearest.length-1)];s.ids[k*3+z]=a;const w=1/(.00015+dd);s.weights[k*3+z]=w;total+=w;}for(let z=0;z<3;z++)s.weights[k*3+z]/=total;
 }
 return s;
}
// Input supplies water. It cannot weld a fracture back together.
export function incision(s,x,y){if(!inside(x,y,.012))return false;for(const p of s.nodes){const d=(p.x-x)**2+(p.y-y)**2;if(d>.20**2)continue;const w=Math.exp(-d/.008);p.m=Math.min(1,p.m+.55*w);}s.marks++;return true;}
export function segment(s,a,b){const d=Math.hypot(b.x-a.x,b.y-a.y),n=Math.max(1,Math.ceil(d/.025));let count=0;for(let j=1;j<=n;j++){const t=j/n;if(incision(s,a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t))count++;}return count;}
function relax(s,iterations){const {nodes,edges}=s;for(let it=0;it<iterations;it++){
 for(const p of nodes){p.fx=(p.x-p.px)*p.pin;p.fy=(p.y-p.py)*p.pin;}
 for(const e of edges){if(e.broken)continue;const p=nodes[e.a],q=nodes[e.b],dx=q.px-p.px,dy=q.py-p.py,l=Math.hypot(dx,dy),rest=e.l*(.83+.17*(p.m+q.m)*.5),f=(l-rest)/Math.max(l,1e-8);p.fx+=dx*f;p.fy+=dy*f;q.fx-=dx*f;q.fy-=dy*f;e.stress=(l-rest)/rest;}
 for(const p of nodes){p.px+=p.fx*.19;p.py+=p.fy*.19;}
 }}
export function tick(s,dt=DT){if(!(dt>0&&dt<=DT))throw Error('bounded step');s.time+=dt;const {nodes,edges,tri}=s;
 for(const p of nodes){let flux=0;for(const i of p.bonds){const e=edges[i],q=nodes[e.a]===p?nodes[e.b]:nodes[e.a];flux+=(q.m-p.m)*(e.broken?.02:.21);}p.next=clamp(p.m+dt*(flux-.040*p.evap*(.35+.65*p.m)),0,1);}
 for(const p of nodes)p.m=p.next;
 relax(s,5);
 // Overloaded bonds fail in order of stress. A neighbouring crack tip reduces
 // fracture resistance; the elastic solve then redistributes stress. No paths
 // or endpoint positions are prescribed.
 const candidates=[];
 for(let i=0;i<edges.length;i++){const e=edges[i];if(e.broken)continue;let tip=0;for(const t of e.ts)if(tri[t].cracks===1)tip++;const strength=e.tough*(tip? .69:1.13)*(e.ts.length===1?.84:1);const ratio=e.stress/strength;if(ratio>1)candidates.push([ratio,i]);}
 candidates.sort((a,b)=>b[0]-a[0]||a[1]-b[1]);
 // One front advances per local neighbourhood per tick, avoiding a brittle
 // shower of simultaneous unrelated breaks before the next load redistribution.
 let chosen=0;for(const [,i] of candidates){if(chosen>=3)break;const e=edges[i];if(e.ts.some(t=>tri[t].last===s.time))continue;e.broken=true;e.born=s.time;s.brokenEdges.push(i);s.broken++;chosen++;for(const t of e.ts){tri[t].cracks++;tri[t].last=s.time;}}
 if(chosen)relax(s,5);
}
function center(s,t){const q=s.tri[t],a=s.nodes[q.a],b=s.nodes[q.b],c=s.nodes[q.c];return [(a.x+b.x+c.x)/3,(a.y+b.y+c.y)/3];}
function groove(s,a,b,width,depth){const scale=(N-1)/2,x0=(a[0]+1)*scale,y0=(a[1]+1)*scale,x1=(b[0]+1)*scale,y1=(b[1]+1)*scale,dx=x1-x0,dy=y1-y0,dd=dx*dx+dy*dy,r=width*scale,reach=r*3+2;
 for(let j=Math.max(0,Math.floor(Math.min(y0,y1)-reach));j<=Math.min(N-1,Math.ceil(Math.max(y0,y1)+reach));j++)for(let i=Math.max(0,Math.floor(Math.min(x0,x1)-reach));i<=Math.min(N-1,Math.ceil(Math.max(x0,x1)+reach));i++){
  const k=j*N+i;if(!s.mask[k])continue;const t=clamp(((i-x0)*dx+(j-y0)*dy)/Math.max(dd,1e-8),0,1),d=Math.hypot(i-x0-t*dx,j-y0-t*dy)/Math.max(.5,r);const g=Math.exp(-d*d*2.3),lip=Math.exp(-(((d-1.55)/.74)**2));s.gap[k]=Math.max(s.gap[k],g*depth);s.lip[k]=Math.max(s.lip[k],lip*depth);
 }}
// Smooth degree-two dual vertices only. Junctions and endpoints remain fixed;
// this removes the alternating honeycomb kink without inventing fractures.
function crackGraph(s){
 const positions=s.tri.map((_,i)=>center(s,i)),links=positions.map(()=>[]),segments=[];
 for(const i of s.brokenEdges){const e=s.edges[i],p=s.nodes[e.a],q=s.nodes[e.b],a=e.ts[0];let b=e.ts[1];
  if(b===undefined){const m=[(p.x+q.x)/2,(p.y+q.y)/2],c=positions[a],dx=m[0]-c[0],dy=m[1]-c[1],n=Math.hypot(dx,dy)||1;b=positions.length;positions.push([m[0]+dx/n*.06,m[1]+dy/n*.06]);links.push([]);}
  links[a].push(b);links[b].push(a);segments.push([a,b,i]);
 }
 let points=positions;for(let it=0;it<4;it++)points=points.map((p,i)=>links[i].length!==2?p:[.48*p[0]+.26*(points[links[i][0]][0]+points[links[i][1]][0]),.48*p[1]+.26*(points[links[i][0]][1]+points[links[i][1]][1])]);
 s.graph={points,segments,count:s.broken};return s.graph;
}
export function relief(s){s.gap.fill(0);s.lip.fill(0);const {nodes,edges}=s;
 const {points,segments}=s.graph?.count===s.broken?s.graph:crackGraph(s);
 for(const [a,b,i] of segments){const e=edges[i],p=nodes[e.a],q=nodes[e.b],dry=1-(p.m+q.m)*.5,opening=Math.max(0,Math.hypot(p.px-q.px,p.py-q.py)-e.l*(1-.17*dry));const width=clamp(.0018+opening*.25+.0015*dry,.0022,.009),depth=clamp(.48+dry*.52,0,1);
  groove(s,points[a],points[b],width,depth);
 }
 for(let k=0;k<s.height.length;k++){if(!s.mask[k])continue;let m=0;for(let z=0;z<3;z++)m+=nodes[s.ids[k*3+z]].m*s.weights[k*3+z];s.wet[k]=m;const d=1-m;s.height[k]=s.base[k]+.002*d+s.lip[k]*.0024-s.gap[k]*.015;}
 return s.height;
}
