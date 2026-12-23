import {aperture,ribbons,limit} from './model.mjs';
const N=480,S=N/2;
const hash=(x,y)=>{let n=Math.imul(x+937,374761393)^Math.imul(y+211,668265263);n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967295;};
export function renderer(canvas){canvas.width=canvas.height=N;const c=canvas.getContext('2d',{alpha:true}),im=c.createImageData(N,N),outer=new Uint8ClampedArray(N*N*4),mask=new Uint8Array(N*N),xs=new Float32Array(N*N),ys=new Float32Array(N*N),texture=new Float32Array(N*N),zfront=new Float32Array(N*N);
 const inner=document.createElement('canvas');inner.width=inner.height=N;const b=inner.getContext('2d',{willReadFrequently:true});
 const low=document.createElement('canvas');low.width=low.height=48;const l=low.getContext('2d',{willReadFrequently:true});
 for(let j=0;j<N;j++)for(let i=0;i<N;i++){const k=j*N+i,p=4*k,x=(i+.5-S)/(S*.91),y=(j+.5-S)/(S*.91*.91),r=Math.hypot(x,y),a=Math.atan2(y,x),rad=1+.014*Math.sin(a*3+.8)+.012*Math.cos(a*5);xs[k]=x;ys[k]=y;if(r>=rad)continue;mask[k]=1;const d=Math.sqrt(Math.max(0,1-(r/rad)**2)),grain=(hash(i,j)-.5)*13+3*Math.sin(x*85+y*43+2*Math.sin(y*12))+2*Math.sin(r*110+a*.8);texture[k]=grain;zfront[k]=d;
 const dot=Math.max(0,-x*.48-y*.55+d*.68),rim=Math.max(0,1-d),glaze=Math.exp(-((x+.37)**2+(y+.38)**2)*21)*22*d;
 const bands=3.5*Math.sin(25*y+3.5*x+2*Math.sin(x*8)+2*d)+2.5*Math.cos(46*r+2*Math.sin(a*6));
 const lit=.36+.76*dot;outer[p]=(82+bands+grain)*lit+glaze+rim*9;outer[p+1]=(108+bands+grain)*lit+glaze+rim*8;outer[p+2]=(109+bands+grain)*lit+glaze+rim*6;outer[p+3]=255;

 }
 const project=p=>[S+p.x*S*.91,S+p.y*S*.91*.91];
 function draw(s,{frozen=false,translucent=true}={}){
 const t=frozen?0:s.time,quads=[];
 for(const [strand,points] of ribbons(t).entries()){
  const sections=points.map((p,i)=>{const prev=points[(i+179)%180],next=points[(i+1)%180],dx=next.x-prev.x,dy=next.y-prev.y,dz=next.z-prev.z,mag=Math.hypot(dx,dy,dz)||1,ax=dx/mag,ay=dy/mag,az=dz/mag,m=Math.hypot(ax,ay)||1;
   // Rotate a transverse vector around the tangent; across-width camber gives a real strip surface.
   const bx=-ay/m,by=ax/m,cx=-az*by,cy=az*bx,cz=ax*by-ay*bx,theta=.72*Math.sin(i/180*4*Math.PI+t*.41+strand*1.1)+.24;
   const vx=bx*Math.cos(theta)+cx*Math.sin(theta),vy=by*Math.cos(theta)+cy*Math.sin(theta),vz=cz*Math.sin(theta),nx=ay*vz-az*vy,ny=az*vx-ax*vz,nz=ax*vy-ay*vx;
   return [-1,-.38,.38,1].map(u=>({x:p.x+p.w*u*vx+p.w*.22*(1-u*u)*nx,y:p.y+p.w*u*vy+p.w*.22*(1-u*u)*ny,z:p.z+p.w*u*vz+p.w*.22*(1-u*u)*nz,nx,ny,nz}));});
  for(let i=0;i<180;i++)for(let j=0;j<3;j++){const a=sections[i][j],d=sections[i][j+1],e=sections[i+1][j+1],f=sections[i+1][j];quads.push({pts:[a,d,e,f],z:(a.z+d.z+e.z+f.z)/4,strand,j,normal:[a.nx,a.ny,a.nz]});}
 }
 quads.sort((a,b)=>a.z-b.z);
 b.clearRect(0,0,N,N);const glow=b.createRadialGradient(S,S,10,S,S,S*.85);glow.addColorStop(0,'#382d25');glow.addColorStop(.47,'#211f20');glow.addColorStop(1,'#0b1113');b.fillStyle=glow;b.fillRect(0,0,N,N);b.lineJoin='round';
 for(const {pts,z,strand,j,normal} of quads){const [nx,ny,nz]=normal,lit=.43+.45*Math.abs(nx*-.38+ny*-.56+nz*.73)+.14*(z+.5),camber=[.78,1.08,.91][j],col=[[222,147,76],[170,211,193],[225,191,138]][strand],color=`rgb(${col.map(v=>Math.round(limit(v*lit*camber,0,255))).join(',')})`;b.beginPath();b.moveTo(...project(pts[0]));for(const p of pts.slice(1))b.lineTo(...project(p));b.closePath();b.fillStyle=color;b.fill();b.strokeStyle=color;b.lineWidth=.65;b.stroke();}
 const inside=b.getImageData(0,0,N,N).data,dst=im.data;dst.set(outer);let open=0;
 // A faint, broad, moving subsurface light; never expose a fully resolved strand outside the aperture.
 if(translucent){l.clearRect(0,0,48,48);l.filter='blur(2.8px)';l.drawImage(inner,0,0,48,48);l.filter='none';const glow=l.getImageData(0,0,48,48).data;
 for(let k=0;k<mask.length;k++){if(!mask[k])continue;const x=k%N,y=Math.floor(k/N),gx=x*47/(N-1),gy=y*47/(N-1),u=Math.floor(gx),v=Math.floor(gy),fx=gx-u,fy=gy-v,i=(v*48+u)*4,ix=(v*48+Math.min(u+1,47))*4,iy=(Math.min(v+1,47)*48+u)*4,ixy=(Math.min(v+1,47)*48+Math.min(u+1,47))*4;
 const sm=(channel)=>((glow[i+channel]*(1-fx)+glow[ix+channel]*fx)*(1-fy)+(glow[iy+channel]*(1-fx)+glow[ixy+channel]*fx)*fy);const strength=Math.max(0,(sm(0)+sm(1)+sm(2))/3-38)*.32*zfront[k],p=k*4;dst[p]+=strength;dst[p+1]+=strength*.70;dst[p+2]+=strength*.32;}
 }
 if(s.opening>.0001)for(let k=0;k<mask.length;k++){if(!mask[k])continue;const x=xs[k],y=ys[k],d=aperture(s,x,y),p=k*4;if(d>.022)continue;const rimWidth=.038+.014*(1-zfront[k]);
 // A dark inward bevel with a warm highlight on the lower lip; not a painted transparent overlay.
 if(d>=-rimWidth){const w=limit((.022-d)/(.022+rimWidth),0,1),angle=Math.atan2(y-s.y,x-s.x),light=.5+.5*Math.sin(angle),gr=texture[k];const colors=[(71+88*light)*(1-w*.65),(46+56*light)*(1-w*.65),(31+40*light)*(1-w*.65)];for(let j=0;j<3;j++)dst[p+j]=outer[p+j]*(1-w)+colors[j]*w+gr*w*.35;}
 else{open++;const edge=limit((-d-rimWidth)/.046,0,1),shade=.54+.46*edge;for(let j=0;j<3;j++)dst[p+j]=inside[p+j]*shade;}
 }
 c.putImageData(im,0,0);return open;}
 return {draw};
}
