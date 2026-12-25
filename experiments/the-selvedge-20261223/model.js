/* Original deterministic procedural drawing. Coordinates are an invented woven surface, not a physical simulation. */
const Selvedge=(()=>{'use strict';
const TAU=2*Math.PI, U=96,V=156, W=840,H=1050;
function random(seed){return()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}}
const rng=random(92371),warp=Array.from({length:U+1},()=>({j:rng()-.5,c:rng(),b:rng(),fr:rng()})),weft=Array.from({length:V+1},()=>({j:rng()-.5,c:rng(),b:rng()}));
function point(u,v,t,kind,i){
  // Asymmetrical suspended ribbon: fixed top, free lower end. The twist migrates slowly down it.
  const p=TAU*(t%86)/86;
  const e=Math.max(0,Math.min(1,v));
  const width=250*(.80+.22*Math.sin(Math.PI*e)-.12*e)*(1+.035*Math.sin(23*e)+.014*Math.sin(57*e));
  const angle=-.73+2.64*e+.87*Math.sin(p-3.4*e)*Math.pow(e,.7)+.20*Math.sin(9*e-1.6);
  const x0=-43+110*Math.sin(Math.PI*e*1.26)-87*e*e+34*Math.sin(p+.8)*e;
  const z0=-20+64*Math.sin(Math.PI*e*1.5)+24*Math.sin(p-2*e)*e;
  const cross=u*width + 2.8*Math.sin(19*u+15*e)+1.9*Math.sin(39*u-22*e);
  const ruffle=(6+13*e)*Math.sin(4.6*u+12*e+.7*Math.sin(p))+(4+8*e)*Math.sin(10*u-8*e);
  const y=-405+755*v+24*Math.sin(u*2.8+e*5)*Math.sin(Math.PI*e)+20*u*Math.cos(angle)+6*Math.sin(17*e+3*u)*e;
  const fr=v>1?(v-1)*230*Math.sin(u*11+i*1.9):0;
  const x=x0+cross*Math.cos(angle)+ruffle*Math.sin(angle)+fr;
  const z=z0+cross*Math.sin(angle)-ruffle*Math.cos(angle);
  // tiny lifted crossing; two strands alternately go above and below.
  const parity=(Math.round((u+1)*U/2)+Math.round(v*V))%2; const off=(kind===0?1:-1)*(parity?1:-1)*1.25;
  const depth=z+off;
  const perspective=1100/(1100-depth);
  return {x:W/2+x*perspective*.93,y:H/2+y*perspective*.96,z:depth, light:.40+.55*Math.abs(Math.cos(angle-.53+ruffle/57))+.16*Math.cos(u*5+e*11)};
}
const clamp=x=>Math.max(0,Math.min(255,Math.round(x)));
function tone(base,brightness){return `rgb(${base.map(x=>clamp(Math.round(x*brightness/12)*12)).join(',')})`}
function hole(u,v,kind,i){const q=((u-.34)/.38)**2+((v-.65)/.16)**2; const edge=1+.18*Math.sin(u*37+v*61)+.08*Math.sin(i*3.7);return q<edge && (kind===1 || i%6!==0);}
function descriptors(){const out=[];
 function emit(u0,v0,u1,v1,kind,i,base,variation,thick){out.push({u0,v0,u1,v1,kind,i,base,variation,thick})}
 for(let i=0;i<=U;i++){
   const q=warp[i],u=(i/U)*2-1+q.j*.005;
   let base=q.c<.11?[163,89,48]:q.c<.25?[91,143,139]:q.c<.34?[182,155,104]:[218,205,171];
   if(i===0||i===U)base=[192,118,68];
   if(i>20&&i<33)base=q.c<.7?[144,84,59]:[207,151,91];
   if(i>61&&i<73)base=q.c<.7?[70,113,111]:[162,171,133];
   const end=V+Math.round(3+q.fr*14);
   for(let j=1;j<=end;j++){const v=j/V;if(!hole(u,v,0,i))emit(u,(j-1)/V,u,v,0,i,base,.77+.46*q.b+(j%2)*.07,(i===0||i===U?3.8:1.8+1.7*q.b)*(v>1?Math.max(.45,1-(v-1)*6):1))}
 }
 for(let j=0;j<=V;j++){
   const q=weft[j],v=j/V+q.j*.002;
   if(j>V-17&&((j*7)%11<Math.floor((j-V+17)/2)))continue;
   const base=q.c<.09?[151,87,51]:q.c<.22?[79,127,125]:q.c<.6?[154,135,99]:[209,190,153];
   for(let i=1;i<=U;i++){let u=i/U*2-1;if(!hole(u,v,1,j))emit((i-1)/U*2-1,v,u,v,1,j,base,.73+.46*q.b+(i%2)*.075,1.7+1.4*q.b)}
 }
 return out;
}
const topology=descriptors();
// Index shared endpoints once; evaluate geometry at each crossing only once per frame.
const vertices=[],vertexMap=new Map();
function index(u,v,k,i){const key=[u,v,k,i].join('/');if(!vertexMap.has(key)){vertexMap.set(key,vertices.length);vertices.push([u,v,k,i])}return vertexMap.get(key)}
for(const d of topology){d.ia=index(d.u0,d.v0,d.kind,d.i);d.ib=index(d.u1,d.v1,d.kind,d.i)}

function segments(t,sort=true){const out=[];
 const pts=vertices.map(v=>point(v[0],v[1],t,v[2],v[3]));
 for(const d of topology){const a=pts[d.ia],b=pts[d.ib],z=(a.z+b.z)/2,dir=Math.atan2(b.y-a.y,b.x-a.x),light=(a.light+b.light)/2*(.83+.22*Math.abs(Math.cos(dir-.6)));out.push({a,b,z,color:tone(d.base,light*d.variation),width:d.thick*(1+z/2200)})}
 if(sort)out.sort((a,b)=>a.z-b.z);return out;
}
return {segments,point,random,descriptors};})();
if(typeof module!=='undefined')module.exports=Selvedge;
