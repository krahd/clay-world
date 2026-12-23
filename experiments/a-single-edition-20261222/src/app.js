const m=create(), n=m.n, clay=document.querySelector('#clay'),paper=document.querySelector('#paper'),c=clay.getContext('2d'),p=paper.getContext('2d'),ci=c.createImageData(n,n),pi=p.createImageData(n,n),cursor=document.querySelector('#cursor'),status=document.querySelector('#status');
let active=null,kx=0,ky=0,angle=-.28;
function draw(){
 const {mask,base,clay:h,original,grain,tooth,paper:ink,step}=m, a=ci.data,b=pi.data;
 for(let j=0;j<n;j++)for(let i=0;i<n;i++){
  const k=j*n+i,o=k*4;
  // Print reflectance: fine paper tooth, a finite pigment deposit, no overlay marks.
  const fiber=tooth[k]*11+2*noise(i*.037,j*.04),amount=ink[k],optical=1-Math.exp(-amount*(15+tooth[k]*7));
  const fine=optical*(.91+.22*tooth[k]);
  b[o]=Math.round(246+fiber-(246-91)*fine);b[o+1]=Math.round(238+fiber-(238-43)*fine);b[o+2]=Math.round(219+fiber-(219-30)*fine);b[o+3]=255;
  if(mask[k]<=0){a[o+3]=0;continue;}
  const L=i? k-1:k,R=i<n-1?k+1:k,T=j?k-n:k,B=j<n-1?k+n:k;
  const dx=((base[R]+h[R])-(base[L]+h[L]))/(2*step),dy=((base[B]+h[B])-(base[T]+h[T]))/(2*step),z=base[k]+h[k],norm=Math.hypot(dx,dy,1),nx=-dx/norm,ny=-dy/norm,nz=1/norm;
  const lam=Math.max(0,(-.57*nx-.58*ny+.58*nz)),fill=Math.max(0,.8*nx+.15*ny+.58*nz);
  // Approximate self-shadow along the key light. Smooth samples avoid stipple.
  let occ=0;for(let q of [4,9,17,28]){const ii=i-q,jj=j-q;if(ii>=0&&jj>=0){const l=jj*n+ii;occ=Math.max(occ,smooth(.001,.025,base[l]+h[l]-z-q*step*.88));}}
  const shade=.37+.77*lam*(1-.68*occ)+.15*fill;
  const remain=original[k]>0?h[k]/original[k]:0,redness=smooth(.15,.94,remain),speck=grain[k]*13+tooth[k]*4;
  // The spent surface reveals the underlying unpigmented body.
  const r=218+(152-218)*redness+speck,gg=193+(77-193)*redness+speck*.77,bb=151+(48-151)*redness+speck*.48;
  const highlight=15*Math.pow(Math.max(0,.50*nx-.25*ny+.83*nz),15)*(.45+.55*redness);
  a[o]=r*shade+highlight;a[o+1]=gg*shade+highlight*.84;a[o+2]=bb*shade+highlight*.7;a[o+3]=255*mask[k];
 }
 c.putImageData(ci,0,0);p.putImageData(pi,0,0);
 const ratio=100*m.transferred/m.initial;clay.dataset.transfer=String(m.transferred);clay.dataset.strokes=String(m.strokes);
}
const preview=cursor.getContext('2d'),ghost=document.createElement('canvas');ghost.width=ghost.height=n;const gc=ghost.getContext('2d');
function makeGhost(){const im=gc.createImageData(n,n);for(let k=0;k<m.mask.length;k++){let o=k*4;im.data[o]=88;im.data[o+1]=55;im.data[o+2]=34;im.data[o+3]=Math.round(m.mask[k]*65);}gc.putImageData(im,0,0);}
function show(){preview.clearRect(0,0,n,n);preview.save();preview.translate((kx+1)*n/2,(ky+1)*n/2);preview.rotate(angle);preview.scale(-SCALE,SCALE);preview.drawImage(ghost,-n/2,-n/2);preview.restore();}
function hide(){preview.clearRect(0,0,n,n);}
function point(e){const r=paper.getBoundingClientRect();return [clamp(2*(e.clientX-r.left)/r.width-1,-1,1),clamp(2*(e.clientY-r.top)/r.height-1,-1,1)];}
function place(){const amount=press(m,kx,ky,angle);draw();hide();status.textContent=amount>0?'An impression has been made. Some of the clay has been transferred to the paper.':'No material was transferred.';}
paper.addEventListener('pointerdown',e=>{if(active!==null||e.button!==0)return;active=e.pointerId;paper.setPointerCapture(e.pointerId);[kx,ky]=point(e);show();e.preventDefault();});
paper.addEventListener('pointermove',e=>{if(active!==null&&active!==e.pointerId)return;[kx,ky]=point(e);show();});
paper.addEventListener('pointerup',e=>{if(active!==e.pointerId)return;[kx,ky]=point(e);active=null;place();});
for(const ev of ['pointercancel','lostpointercapture'])paper.addEventListener(ev,e=>{if(active===e.pointerId){active=null;hide();}});
paper.addEventListener('pointerleave',()=>{if(active===null)hide();});
paper.addEventListener('focus',show);paper.addEventListener('blur',()=>{if(active===null)hide();});
function turn(d){angle+=d;show();}
paper.addEventListener('keydown',e=>{const d=.06;if(e.key==='ArrowLeft')kx-=d;else if(e.key==='ArrowRight')kx+=d;else if(e.key==='ArrowUp')ky-=d;else if(e.key==='ArrowDown')ky+=d;else if(e.key==='q'||e.key==='Q')turn(-Math.PI/6);else if(e.key==='e'||e.key==='E')turn(Math.PI/6);else if(e.key===' '||e.key==='Enter'){place();e.preventDefault();return;}else return;e.preventDefault();kx=clamp(kx,-1,1);ky=clamp(ky,-1,1);show();});
document.querySelector('#turn').addEventListener('click',()=>{turn(Math.PI/6);paper.focus({preventScroll:true});});
document.querySelector('#renew').addEventListener('click',()=>{active=null;reset(m);kx=ky=0;angle=-.28;hide();draw();status.textContent='New clay and clean paper.';});
makeGhost();draw();
