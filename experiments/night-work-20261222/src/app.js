const canvas=document.querySelector('#surface'),ctx=canvas.getContext('2d'),m=create(),img=ctx.createImageData(m.n,m.n),lamp=document.querySelector('#lamp');
// A near point source and an approximate four-tap horizon shadow, computed
// from the relief itself. The permanent light dose alters material albedo.
function draw(){const {n,s,z,mask,grain,nx,ny,nz,dose,x:lx,y:ly,on}=m,data=img.data;for(let j=0;j<n;j++){const y=-1+(j+.5)*s,dy=ly-y;for(let i=0;i<n;i++){const k=j*n+i,o=4*k;if(!mask[k]){data[o+3]=0;continue;}const x=-1+(i+.5)*s,light=on?illumination(m,i,j,k,x,y):0;
 const d=dose[k],g=grain[k],tone=.90+.34*g,ambient=.16+.12*Math.max(0,-.43*nx[k]-.48*ny[k]+.45*nz[k])+.12*d;const R=.49+.36*d,G=.35+.41*d,B=.25+.42*d;data[o]=255*clamp((R*tone*(ambient+1.63*light))**.82);data[o+1]=255*clamp((G*tone*(ambient+1.49*light))**.82);data[o+2]=255*clamp((B*tone*(ambient+1.26*light))**.82);data[o+3]=255*mask[k];}}
 ctx.putImageData(img,0,0);canvas.dataset.dose=m.total.toFixed(4);canvas.dataset.lamp=String(m.on);canvas.dataset.x=m.x.toFixed(3);canvas.dataset.y=m.y.toFixed(3);
}
function toggle(){m.on=!m.on;lamp.textContent=m.on?'Extinguish':'Relight';lamp.setAttribute('aria-pressed',String(m.on));draw()}
let held=null;function position(e){const r=canvas.getBoundingClientRect();move(m,2*(e.clientX-r.left)/r.width-1,2*(e.clientY-r.top)/r.height-1);draw();}
canvas.addEventListener('pointerdown',e=>{if(held!==null)return;held=e.pointerId;canvas.setPointerCapture(e.pointerId);position(e);});canvas.addEventListener('pointermove',e=>{if(held===e.pointerId)position(e)});for(const kind of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(kind,e=>{if(held===e.pointerId)held=null;});
canvas.addEventListener('keydown',e=>{const step=e.shiftKey?.025:.09,ds={ArrowLeft:[-step,0],ArrowRight:[step,0],ArrowUp:[0,-step],ArrowDown:[0,step]};if(ds[e.key]){e.preventDefault();move(m,m.x+ds[e.key][0],m.y+ds[e.key][1]);draw()}else if(e.key==='Enter'||e.key===' '){e.preventDefault();toggle()}});
lamp.onclick=toggle;document.querySelector('#renew').onclick=()=>{reset(m);lamp.textContent='Extinguish';lamp.setAttribute('aria-pressed','true');draw()};
let last=performance.now();function frame(t){if(t-last>=65){const dt=Math.min(.15,(t-last)/1000);last=t;if(!document.hidden&&m.on){tick(m,dt);draw()}}requestAnimationFrame(frame)}draw();requestAnimationFrame(frame);
