/* The weight of a trace: a finite layer of iron-rich clay is transferred to paper.
   Continuous coordinates in [-1,1], discrete conservative transfer. No network. */
const N=420;
const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const g=(x,s)=>Math.exp(-x*x/(s*s));
function smooth(a,b,x){const t=clamp((x-a)/(b-a));return t*t*(3-2*t)}
function hash(x,y){let q=Math.sin(x*127.1+y*311.7+19.7)*43758.5453;return q-Math.floor(q)}
function noise(x,y){let i=Math.floor(x),j=Math.floor(y),u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);return ((1-u)*hash(i,j)+u*hash(i+1,j))*(1-v)+((1-u)*hash(i,j+1)+u*hash(i+1,j+1))*v-.5}
function shape(x,y){
 // A fractured, asymmetrically folded tablet; not a radial pattern.
 const u=.89*x+.456*y,v=-.456*x+.89*y;
 const t=Math.atan2(v/.67,u/.87),r=Math.hypot(u/.87,v/.67);
 const edge=1+.065*Math.sin(3*t+.5)+.026*Math.cos(7*t+1.2)+.018*noise(u*17,v*17)+.009*noise(u*61,v*61);
 let d=edge-r;
 // An actual perforation and an open cleft in the silhouette.
 const hu=(u-.30)/.155,hv=(v+.16)/.205,ht=Math.atan2(hv,hu);
 const hole=Math.hypot(hu,hv)-(1+.10*Math.sin(3*ht+.4)+.045*Math.cos(5*ht)+.018*noise(u*43,v*43));
 d=Math.min(d,hole*.22);
 const nu=(u+.73)/.25,nv=(v-.38+.18*(u+.73))/.145,nt=Math.atan2(nv,nu);
 const notch=Math.hypot(nu,nv)-(1+.14*Math.sin(3*nt)+.06*Math.cos(5*nt));
 d=Math.min(d,notch*.25);
 if(d<=0)return [0,0,0,0];
 const rim=smooth(0,.115,d),mask=smooth(0,.007,d);
 const grain=.55*noise(u*19,v*19)+.30*noise(u*67,v*67)+.15*noise(u*179,v*179);
 const a=v-(.20*Math.sin(3.7*u+.8)+.13*u-.03);
 const b=u+(.18*Math.sin(5.1*v-.5))+.13;
 const ridge1=.135*g(a,.105)*g(u+.21,.61);
 const ridge2=.105*g(b,.135)*g(v-.14,.38);
 const ridge3=.094*g(v+.34+.29*u,.105)*g(u-.12,.43);
 const mass=.074*g(u+.38,.40)*g(v-.15,.45)+.046*g(u-.38,.37)*g(v-.20,.33);
 const scar=-.026*g(v-.25-.12*Math.sin(7*u),.032)*g(u-.19,.57);
 const texture=.0035*grain+.0015*noise(u*120,v*120);
 const base=(.022+.018*(1-r*r))*rim;
 const layer=Math.max(.004,(.027+ridge1+ridge2+ridge3+mass+scar+texture)*rim);
 return [mask,base,layer,grain];
}
function create(n=N){const size=n*n,step=2/n,mask=new Float32Array(size),base=new Float32Array(size),original=new Float32Array(size),clay=new Float32Array(size),paper=new Float64Array(size),grain=new Float32Array(size),tooth=new Float32Array(size);let initial=0;
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){const k=j*n+i,x=-1+(i+.5)*step,y=-1+(j+.5)*step,[m,b,h,g0]=shape(x,y);mask[k]=m;base[k]=b;original[k]=clay[k]=h*m;grain[k]=g0;tooth[k]=noise(x*85,y*85)*.38+noise(x*213,y*213)*.62;initial+=clay[k];}
 return {n,step,mask,base,original,clay,paper,grain,tooth,initial,transferred:0,strokes:0};}
function rub(m,x,y,force=1){if(!Number.isFinite(x+y+force)||Math.abs(x)>1.3||Math.abs(y)>1.3||force<=0)return 0;
 const {n,step,mask,base,clay,paper,tooth}=m,R=.135,ir=Math.ceil(R/step),ix=Math.floor((x+1)/step),iy=Math.floor((y+1)/step);let peak=-Infinity;
 for(let j=Math.max(0,iy-ir);j<=Math.min(n-1,iy+ir);j++)for(let i=Math.max(0,ix-ir);i<=Math.min(n-1,ix+ir);i++){const k=j*n+i,dx=-1+(i+.5)*step-x,dy=-1+(j+.5)*step-y;if(dx*dx+dy*dy<R*R&&mask[k]>.5&&clay[k]>.00001)peak=Math.max(peak,base[k]+clay[k]);}
 if(!Number.isFinite(peak))return 0;let total=0;
 for(let j=Math.max(0,iy-ir);j<=Math.min(n-1,iy+ir);j++)for(let i=Math.max(0,ix-ir);i<=Math.min(n-1,ix+ir);i++){
 const k=j*n+i,dx=-1+(i+.5)*step-x,dy=-1+(j+.5)*step-y,d=Math.hypot(dx,dy)/R;if(d>=1||mask[k]<=0||clay[k]<=0)continue;
 const p=j*n+n-1-i; // physical counterprint, not a second autonomous drawing
 const contact=.025+.975*smooth(-.058,-.004,base[k]+clay[k]-peak),w=(1-d*d)**2;
 const desired=Math.min(clay[k],.012*clamp(force,.1,1.5)*w*contact*(.91+.24*tooth[p]));
 const before=clay[k];clay[k]=Math.max(0,before-desired);const removed=before-clay[k];paper[p]+=removed;total+=removed;
 }
 if(total>0){m.transferred+=total;m.strokes++;}return total;
}
function reset(m){m.clay.set(m.original);m.paper.fill(0);m.transferred=0;m.strokes=0;}
if(typeof module!=='undefined')module.exports={create,rub,reset,shape,clamp};
