// A sculptural hypothesis: illumination removes material; the resulting relief changes subsequent illumination. Not a physical prediction.
// All coordinates are in the same planar object space, [-1,1].
const N=560, S=2/N;
function fract(x){return x-Math.floor(x)}
function hash(x,y){return fract(Math.sin(x*127.1+y*311.7+29.13)*43758.5453123)}
function noise(x,y){let i=Math.floor(x),j=Math.floor(y),u=fract(x),v=fract(y);u=u*u*(3-2*u);v=v*v*(3-2*v);return (hash(i,j)*(1-u)+hash(i+1,j)*u)*(1-v)+(hash(i,j+1)*(1-u)+hash(i+1,j+1)*u)*v-.5}
function gauss(x,s){return Math.exp(-x*x/(s*s))}
function clamp(x,a=0,b=1){return Math.min(b,Math.max(a,x))}
function smooth(a,b,x){let t=clamp((x-a)/(b-a));return t*t*(3-2*t)}
function surface(x,y){
 const t=Math.atan2(y/.94,x/.78),r=Math.hypot(x/.78,y/.94),edge=1+.032*Math.sin(3*t+.4)+.021*Math.cos(7*t-.3)+.011*Math.sin(13*t)+.008*noise(x*26,y*26),dist=edge-r;
 if(dist<=0)return {z:0,inside:0,grain:0};
 const rim=smooth(0,.075,dist),w=x+.10*Math.sin(3.2*y)+.05*Math.sin(7*y+2*x),v=y+.045*Math.sin(6*x-3*y);
 // The ridges are a single bent, interrupted sheet, not separate icons.
 const curve=.20*Math.sin(v*4.6-.6)-.075*v, d=w-curve;
 const env=gauss((v+.03),.69)*smooth(.05,.22,dist),spread=.095+.055*gauss(v,.5);
 let folds=0;
 for(let k=-3;k<=3;k++){
  const offset=k*spread+.035*Math.sin(v*(4+k*.6)+k*1.1), taper=gauss(v+(.06*k),.66-.055*Math.abs(k));
  const cut=1-.88*gauss(v-(-.25+.19*k),.045+.008*Math.abs(k));
  folds+=.026*gauss(d-offset,.037+.005*Math.abs(k))*taper*cut-.012*gauss(d-offset-.034,.019)*taper;
 }
 const basin=.045*gauss(w+.29,.27)*gauss(v-.23,.44)-.037*gauss(w-.26,.20)*gauss(v+.27,.40);
 const scar=-.018*gauss(y+.08+.16*Math.sin(4*x),.018)*gauss(x,.54);
 const grain=.42*noise(x*10,y*10)+.29*noise(x*33,y*33)+.19*noise(x*97,y*97)+.10*noise(x*237,y*237);
 const z=(.037+.016*(1-r*r)+env*(folds+basin+scar)+.004*grain+.002*noise(x*58,y*58))*rim;
 return {z,inside:smooth(0,.005,dist),grain};
}
function create(n=N){const s=2/n,count=n*n,z=new Float32Array(count),mask=new Float32Array(count),grain=new Float32Array(count),nx=new Float32Array(count),ny=new Float32Array(count),nz=new Float32Array(count),dose=new Float32Array(count);for(let j=0;j<n;j++)for(let i=0;i<n;i++){const k=j*n+i,p=surface(-1+(i+.5)*s,-1+(j+.5)*s);z[k]=p.z;mask[k]=p.inside;grain[k]=p.grain;}for(let j=1;j<n-1;j++)for(let i=1;i<n-1;i++){const k=j*n+i,a=-(z[k+1]-z[k-1])/(2*s),b=-(z[k+n]-z[k-n])/(2*s),l=Math.hypot(a,b,1);nx[k]=a/l;ny[k]=b/l;nz[k]=1/l;}return {n,s,z,original:z.slice(),mask,grain,nx,ny,nz,dose,x:-.29,y:-.33,on:true,total:0,time:0};}
function move(m,x,y){m.x=clamp(x,-1,1);m.y=clamp(y,-1,1)}
const SHADOW_T=[.05,.12,.23,.40];
function illumination(m,i,j,k,x,y){const {n,s,z,nx,ny,nz}=m,dx=m.x-.13-x,dy=m.y-.12-y,dz=.24-z[k],r2=dx*dx+dy*dy+dz*dz,inv=1/Math.sqrt(r2),r=Math.hypot(m.x-x,m.y-y);if(r>.83)return 0;const lambert=Math.max(0,(nx[k]*dx+ny[k]*dy+nz[k]*dz)*inv),fall=1/(1+r2*5.7),pen=1-smooth(.40,.83,r);let occl=0;for(const t of SHADOW_T){const u=i+dx*t/s,v=j+dy*t/s,ui=Math.floor(u),vi=Math.floor(v);if(ui>=0&&ui<n-1&&vi>=0&&vi<n-1){const a=u-ui,b=v-vi,h=(1-b)*((1-a)*z[vi*n+ui]+a*z[vi*n+ui+1])+b*((1-a)*z[(vi+1)*n+ui]+a*z[(vi+1)*n+ui+1]);occl+=.25*smooth(-.003,.009,h-z[k]-dz*t);}}return fall*pen*(.11+.89*lambert)*(1-.82*occl);}
function tick(m,dt){if(!m.on)return;dt=clamp(dt,0,1);m.time+=dt;const {n,s,x,y,dose,mask}=m;let sum=0;for(let j=0;j<n;j++){const yy=-1+(j+.5)*s-y;if(Math.abs(yy)>.83)continue;for(let i=0;i<n;i++){const xx=-1+(i+.5)*s-x,k=j*n+i,r2=xx*xx+yy*yy;if(r2>.83*.83||mask[k]<=0)continue;const flux=illumination(m,i,j,k,-1+(i+.5)*s,-1+(j+.5)*s),delta=(1-dose[k])*.23*flux*flux*dt;dose[k]+=delta;sum+=delta;}}m.total+=sum;reshape(m);}
// Update only after all fluxes have been computed on the old geometry.
function reshape(m){const {n,s,z,original,dose,nx,ny,nz}=m;// A fixed object-space smoothing kernel on the geometry, not on dose history.
 const r=Math.max(1,Math.round(.016/s)),tmp=m.tmp||(m.tmp=new Float32Array(z.length));for(let j=0;j<n;j++)for(let i=0;i<n;i++){const k=j*n+i;tmp[k]=(dose[j*n+Math.max(0,i-2*r)]+4*dose[j*n+Math.max(0,i-r)]+6*dose[k]+4*dose[j*n+Math.min(n-1,i+r)]+dose[j*n+Math.min(n-1,i+2*r)])/16;}for(let j=0;j<n;j++)for(let i=0;i<n;i++){const k=j*n+i;const d=(tmp[Math.max(0,j-2*r)*n+i]+4*tmp[Math.max(0,j-r)*n+i]+6*tmp[k]+4*tmp[Math.min(n-1,j+r)*n+i]+tmp[Math.min(n-1,j+2*r)*n+i])/16;z[k]=original[k]*(1-.85*d);}for(let j=1;j<n-1;j++)for(let i=1;i<n-1;i++){const k=j*n+i,a=-(z[k+1]-z[k-1])/(2*s),b=-(z[k+n]-z[k-n])/(2*s),l=Math.hypot(a,b,1);nx[k]=a/l;ny[k]=b/l;nz[k]=1/l;}}
function reset(m){m.dose.fill(0);reshape(m);m.total=0;m.time=0;move(m,-.29,-.33);m.on=true;}
if(typeof module!=='undefined')module.exports={surface,create,move,tick,reset,illumination};
