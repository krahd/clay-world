const m=create(), n=m.n, clay=document.querySelector('#clay'),paper=document.querySelector('#paper'),c=clay.getContext('2d'),p=paper.getContext('2d'),ci=c.createImageData(n,n),pi=p.createImageData(n,n),cursor=document.querySelector('#cursor'),status=document.querySelector('#status');
let dirty=false,active=null,last=null,carry=0,kx=-.23,ky=.04;
function draw(){
 const {mask,base,clay:h,original,grain,tooth,paper:ink,step}=m, a=ci.data,b=pi.data;
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){
  const k=j*n+i,o=k*4;
  // Print reflectance: fine paper tooth, a finite pigment deposit, no overlay marks.
  const fiber=tooth[k]*11+2*noise(i*.037,j*.04),amount=ink[k],optical=1-Math.exp(-amount*(55+tooth[k]*24));
  const fine=optical*(.92+.25*tooth[k]);
  b[o]=Math.round(246+fiber-(246-101)*fine);b[o+1]=Math.round(238+fiber-(238-46)*fine);b[o+2]=Math.round(219+fiber-(219-27)*fine);b[o+3]=255;
  if(mask[k]<=0){a[o+3]=0;continue;}
  const L=i? k-1:k,R=i<n-1?k+1:k,T=j?k-n:k,B=j<n-1?k+n:k;
  const dx=((base[R]+h[R])-(base[L]+h[L]))/(2*step),dy=((base[B]+h[B])-(base[T]+h[T]))/(2*step),z=base[k]+h[k],norm=Math.hypot(dx,dy,1),nx=-dx/norm,ny=-dy/norm,nz=1/norm;
  const lam=Math.max(0,(-.57*nx-.58*ny+.58*nz)),fill=Math.max(0,.8*nx+.15*ny+.58*nz);
  // Approximate self-shadow along the key light. Smooth samples avoid stipple.
  let occ=0;for(let q of [4,9,17,28]){const ii=i-q,jj=j-q;if(ii>=0&&jj>=0){const l=jj*n+ii;occ=Math.max(occ,smooth(.001,.025,base[l]+h[l]-z-q*step*.88));}}
  const shade=.37+.77*lam*(1-.68*occ)+.15*fill;
  const remain=original[k]>0?h[k]/original[k]:0,redness=smooth(0,.60,remain),speck=grain[k]*13+tooth[k]*4;
  // The spent surface reveals the underlying unpigmented body.
  const r=189+(152-189)*redness+speck,gg=164+(77-164)*redness+speck*.77,bb=129+(48-129)*redness+speck*.48;
  const highlight=15*Math.pow(Math.max(0,.50*nx-.25*ny+.83*nz),15)*(.45+.55*redness);
  a[o]=r*shade+highlight;a[o+1]=gg*shade+highlight*.84;a[o+2]=bb*shade+highlight*.7;a[o+3]=255*mask[k];
 }
 c.putImageData(ci,0,0);p.putImageData(pi,0,0);
 const ratio=100*m.transferred/m.initial;clay.dataset.transfer=String(m.transferred);clay.dataset.strokes=String(m.strokes);document.querySelector('#remaining').textContent=`${(100-ratio).toFixed(1)}%`;document.querySelector('#impression').textContent=`${ratio.toFixed(1)}%`;
}
function schedule(){if(!dirty){dirty=true;requestAnimationFrame(()=>{dirty=false;draw()})}}
function point(e){const r=clay.getBoundingClientRect();return [2*(e.clientX-r.left)/r.width-1,2*(e.clientY-r.top)/r.height-1]}
function mark(x,y){rub(m,x,y);schedule();}
function showCursor(x,y){cursor.style.display='block';cursor.style.left=`${(x+1)*50}%`;cursor.style.top=`${(y+1)*50}%`;}
// Fixed arc-length stamps, carrying the unused distance between pointer events.
// This makes a straight stroke independent of event batching, not of its geometry.
const spacing=.025;
function line(a,b){
 const dx=b[0]-a[0],dy=b[1]-a[1],d=Math.hypot(dx,dy);
 if(!Number.isFinite(d)||d===0)return;
 // Do not bridge implausibly large input jumps from outside the work.
 if(d>8){carry=0;return;}
 let at=spacing-carry;
 while(at<=d+1e-10){const t=Math.min(1,at/d);mark(a[0]+dx*t,a[1]+dy*t);at+=spacing;}
 carry=Math.max(0,Math.min(spacing,spacing-(at-d)));
 if(carry<1e-10||spacing-carry<1e-10)carry=0;
}
clay.addEventListener('pointerdown',e=>{if(active!==null||e.button!==0)return;active=e.pointerId;carry=0;clay.setPointerCapture(e.pointerId);last=point(e);mark(...last);showCursor(...last);e.preventDefault()});
clay.addEventListener('pointermove',e=>{if(e.pointerId!==active)return;const q=point(e);line(last,q);last=q;showCursor(...q);});
function end(e){if(active!==e.pointerId)return;active=null;last=null;carry=0;cursor.style.display='none';status.textContent=`${(100*m.transferred/m.initial).toFixed(1)} percent of the clay layer transferred.`;}
for(const ev of ['pointerup','pointercancel','lostpointercapture'])clay.addEventListener(ev,end);
clay.addEventListener('focus',()=>showCursor(kx,ky));clay.addEventListener('blur',()=>{if(active===null)cursor.style.display='none'});
clay.addEventListener('keydown',e=>{const d=.045;if(e.key==='ArrowLeft')kx-=d;else if(e.key==='ArrowRight')kx+=d;else if(e.key==='ArrowUp')ky-=d;else if(e.key==='ArrowDown')ky+=d;else if(e.key===' '||e.key==='Enter'){mark(kx,ky);status.textContent=`${(100*m.transferred/m.initial).toFixed(1)} percent transferred.`;}else return;e.preventDefault();kx=clamp(kx,-.95,.95);ky=clamp(ky,-.95,.95);showCursor(kx,ky);});
document.querySelector('#renew').addEventListener('click',()=>{active=null;last=null;carry=0;reset(m);cursor.style.display='none';draw();status.textContent='New clay and clean paper.';});
draw();
