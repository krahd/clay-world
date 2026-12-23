// An excitable ceramic membrane. No creature or path is prescribed.
export const N=448,Q=144,DT=1/30;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
export function radius(t){return .865+.038*Math.sin(3*t+.3)+.022*Math.cos(5*t-1)+.012*Math.sin(9*t)+.013*Math.cos(2*t);}
export function inside(x,y,margin=0){return Math.hypot(x,y)<radius(Math.atan2(y,x))-margin;}
const idx=(x,y)=>Math.round(clamp((y+1)*.5*(Q-1),0,Q-1))*Q+Math.round(clamp((x+1)*.5*(Q-1),0,Q-1));
function rng(seed){return()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};}
export function create(seed=7351){
 const random=rng(seed), len=N*N, m=Q*Q;
 const s={seed,time:0,marks:0,base:new Float32Array(len),grain:new Float32Array(len),mask:new Uint8Array(len),edge:new Float32Array(len),user:new Float32Array(len),traces:new Float32Array(len),live:new Float32Array(len),u:new Float32Array(m),v:new Float32Array(m),nextU:new Float32Array(m),nextV:new Float32Array(m),cut:new Float32Array(m),qmask:new Uint8Array(m),porosity:new Float32Array(m),recovery:new Float32Array(m)};
 for(let j=0;j<N;j++)for(let i=0;i<N;i++){
   const x=i*2/(N-1)-1,y=j*2/(N-1)-1,k=j*N+i,t=Math.atan2(y,x),r=Math.hypot(x,y),d=radius(t)-r;if(d<=0)continue;
   s.mask[k]=1;s.edge[k]=Math.min(1,d*(N-1)/2.1);
   const fine=random()-.5,medium=.55*Math.sin(x*61+y*27+2.6*Math.sin(y*14))+.45*Math.cos(x*39-y*53+2.9*Math.sin(x*17)),broad=.53*Math.sin(x*9+y*8+2*Math.sin(y*5))+.47*Math.cos(y*13-x*7+2*Math.sin(x*4));
   s.grain[k]=.54*fine+.20*medium+.36*broad;
   // Thick, torn unglazed edge and a gently convex slab, not a circular dish.
   s.base[k]=.065*Math.sqrt(Math.min(1,d/.085))+.045*(1-r*r)+.006*broad+.0014*medium+.0014*fine;
 }
 for(let j=1;j<Q-1;j++)for(let i=1;i<Q-1;i++){
   const x=i*2/(Q-1)-1,y=j*2/(Q-1)-1,k=j*Q+i;
   if(!inside(x,y,.035))continue;s.qmask[k]=1;
   // Coherent variations in the clay body warp waves rather than prescribing
   // their shapes. Coefficients are fixed before any interaction.
   s.porosity[k]=1+.25*Math.sin(x*8+2*Math.sin(y*4))+.18*Math.cos(y*11-x*4);
   s.recovery[k]=1+.28*Math.sin(y*7-x*3)+.13*Math.cos(x*12+y*7);
   // A single broken curved wave; an adjacent refractory region allows it to curl.
   const dx=x+.23,dy=y-.06,r=Math.hypot(dx,dy),a=Math.atan2(dy,dx);
   if(a>-.95&&a<2.65&&Math.abs(r-.28)<.045){s.u[k]=.98;s.v[k]=.05;}
   else if(a>-.95&&a<2.65&&r<.235&&r>.09){s.v[k]=.85;}
 }
 return s;
}
export function incision(s,x,y,angle=0){
 if(!inside(x,y,.075))return false;
 const scale=(Q-1)/2,c=Math.cos(angle),d=Math.sin(angle),rad=.075;
 for(let j=Math.max(1,Math.floor((y-rad+1)*scale));j<=Math.min(Q-2,Math.ceil((y+rad+1)*scale));j++)for(let i=Math.max(1,Math.floor((x-rad+1)*scale));i<=Math.min(Q-2,Math.ceil((x+rad+1)*scale));i++){
  const k=j*Q+i;if(!s.qmask[k])continue;
  const dx=i/scale-1-x,dy=j/scale-1-y,p=c*dx+d*dy,q=-d*dx+c*dy;
  const w=Math.exp(-((p/.034)**2+(q/.021)**2));
  // A compressed ridge and a transient low-conductance fracture. A gesture
  // can initiate a new wave only where the material is not already refractory.
  s.cut[k]=Math.min(1,s.cut[k]+.72*w);
  if(s.v[k]<.27&&w>.22)s.u[k]=Math.max(s.u[k],.92*w+.24);
 }
 s.marks++;return true;
}
export function segment(s,a,b){const d=Math.hypot(b.x-a.x,b.y-a.y),angle=Math.atan2(b.y-a.y,b.x-a.x),n=Math.max(1,Math.ceil(d/.016));let count=0;for(let j=1;j<=n;j++){const t=j/n;if(incision(s,a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,angle))count++;}return count;}
export function tick(s,dt=DT){
 if(!(dt>0&&dt<=DT))throw Error('bounded step');s.time+=dt;
 // Barkley excitable kinetics on a no-flux irregular domain. The cut alters
 // coupling symmetrically across each lattice edge, not the displayed colour only.
 const h=.025*dt/DT, eps=.04, a=.75,b=.012,D=1.1,m=s.qmask,cut=s.cut;
 for(let iteration=0;iteration<5;iteration++){
  const u=s.u,v=s.v,nu=s.nextU,nv=s.nextV;
  for(let j=1;j<Q-1;j++)for(let i=1;i<Q-1;i++){
   const k=j*Q+i;if(!m[k])continue;
   const p=u[k],q=v[k],c=cut[k];
   let lap=0;
   if(m[k-1])lap+=(u[k-1]-p)*(1-.91*Math.max(c,cut[k-1]))*(s.porosity[k]+s.porosity[k-1])*.5;
   if(m[k+1])lap+=(u[k+1]-p)*(1-.91*Math.max(c,cut[k+1]))*(s.porosity[k]+s.porosity[k+1])*.5;
   if(m[k-Q])lap+=(u[k-Q]-p)*(1-.91*Math.max(c,cut[k-Q]))*(s.porosity[k]+s.porosity[k-Q])*.5;
   if(m[k+Q])lap+=(u[k+Q]-p)*(1-.91*Math.max(c,cut[k+Q]))*(s.porosity[k]+s.porosity[k+Q])*.5;
   nu[k]=clamp(p+h*(D*lap+p*(1-p)*(p-(q+b)/a)/eps),0,1);
   nv[k]=clamp(q+h*(p-q)*s.recovery[k],0,1);
  }
  s.u=nu;s.nextU=u;s.v=nv;s.nextV=v;
 }
 // Fracture closes gradually, preferentially in recovering regions.
 for(let k=0;k<cut.length;k++)if(cut[k]>1e-6)cut[k]*=Math.exp(-dt*(.014+.20*s.v[k]));else cut[k]=0;
}
// Separable cubic interpolation, rather than pixel-grid ridges in the relief.
const coord=Array.from({length:N},(_,i)=>{
 const x=i*(Q-1)/(N-1),k=Math.floor(x),t=x-k;
 return {a:Math.max(0,k-1),b:k,c:Math.min(Q-1,k+1),d:Math.min(Q-1,k+2),t};
});
function cubic(a,b,c,d,t){return b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)));}
function upsample(f,tmp,out){
 for(let j=0;j<Q;j++)for(let i=0;i<N;i++){
  const {a,b,c,d,t}=coord[i],k=j*Q;tmp[j*N+i]=cubic(f[k+a],f[k+b],f[k+c],f[k+d],t);
 }
 for(let j=0;j<N;j++){
  const {a,b,c,d,t}=coord[j],aa=a*N,bb=b*N,cc=c*N,dd=d*N;
  for(let i=0;i<N;i++)out[j*N+i]=clamp(cubic(tmp[aa+i],tmp[bb+i],tmp[cc+i],tmp[dd+i],t),0,1);
 }
}
export function relief(s){
 const out=new Float32Array(N*N),tmp=new Float32Array(N*Q);
 upsample(s.u,tmp,s.live);upsample(s.v,tmp,s.traces);upsample(s.cut,tmp,s.user);
 for(let k=0;k<out.length;k++){
  if(!s.mask[k]){s.user[k]=s.traces[k]=s.live[k]=0;continue;}
  const u=s.live[k],v=s.traces[k],cut=s.user[k];
  // Excited clay swells, recovering clay contracts. Smooth saturating response
  // preserves a common surface when waves meet. Cut is a distinct signed relief.
  const rise=.067*u*(1-.38*v)+.016*v,fall=.035*v*(1-u);
  s.user[k]=-.047*cut;s.traces[k]=-.012*v;s.live[k]=rise-fall;
  out[k]=s.base[k]+s.user[k]+s.live[k];
 }
 // Low-pass the final deformation, not the pattern or pigment; removes the
 // grid-edge facets while retaining the surface's small material variations.
 for(let j=0;j<N;j++)for(let i=0;i<N;i++){
  const k=j*N+i;if(!s.mask[k])continue;let t=0,w=0;
  for(let d=-2;d<=2;d++){const l=k+d;if(i+d<0||i+d>=N||!s.mask[l])continue;const a=3-Math.abs(d);t+=a*(s.live[l]+s.user[l]);w+=a;}s.traces[k]=t/w;
 }
 for(let j=0;j<N;j++)for(let i=0;i<N;i++){
  const k=j*N+i;if(!s.mask[k])continue;let t=0,w=0;
  for(let d=-2;d<=2;d++){const l=k+d*N;if(j+d<0||j+d>=N||!s.mask[l])continue;const a=3-Math.abs(d);t+=a*s.traces[l];w+=a;}out[k]=s.base[k]+t/w;
 }
 return out;
}
