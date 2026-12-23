import {aperture,ribbons,limit} from './model.mjs';
const N=480,S=N/2;
const hash=(x,y)=>{let n=Math.imul(x+937,374761393)^Math.imul(y+211,668265263);n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967295;};
export function renderer(canvas){canvas.width=canvas.height=N;const c=canvas.getContext('2d',{alpha:true}),im=c.createImageData(N,N),outer=new Uint8ClampedArray(N*N*4),back=new Uint8ClampedArray(N*N*4),mask=new Uint8Array(N*N),xs=new Float32Array(N*N),ys=new Float32Array(N*N),texture=new Float32Array(N*N),zfront=new Float32Array(N*N);
 const inner=document.createElement('canvas');inner.width=inner.height=N;const b=inner.getContext('2d');
 for(let j=0;j<N;j++)for(let i=0;i<N;i++){const k=j*N+i,p=4*k,x=(i+.5-S)/(S*.91),y=(j+.5-S)/(S*.91*.91),r=Math.hypot(x,y),a=Math.atan2(y,x),rad=1+.014*Math.sin(a*3+.8)+.012*Math.cos(a*5);xs[k]=x;ys[k]=y;if(r>=rad)continue;mask[k]=1;const d=Math.sqrt(Math.max(0,1-(r/rad)**2)),grain=(hash(i,j)-.5)*13+3*Math.sin(x*85+y*43+2*Math.sin(y*12))+2*Math.sin(r*110+a*.8);texture[k]=grain;zfront[k]=d;
 const dot=Math.max(0,-x*.48-y*.55+d*.68),rim=Math.max(0,1-d),glaze=Math.exp(-((x+.37)**2+(y+.38)**2)*21)*22*d;
 const bands=3.5*Math.sin(25*y+3.5*x+2*Math.sin(x*8)+2*d)+2.5*Math.cos(46*r+2*Math.sin(a*6));
 const lit=.36+.76*dot;outer[p]=(82+bands+grain)*lit+glaze+rim*9;outer[p+1]=(108+bands+grain)*lit+glaze+rim*8;outer[p+2]=(109+bands+grain)*lit+glaze+rim*6;outer[p+3]=255;
 const cavity=.25+.26*d;back[p]=34*cavity+grain*.4;back[p+1]=28*cavity+grain*.3;back[p+2]=26*cavity+grain*.3;back[p+3]=255;
 }
 const project=p=>[S+p.x*S*.91,S+p.y*S*.91*.91];
 function draw(s,{frozen=false}={}){const segments=[];for(const [strand,points] of ribbons(frozen?0:s.time).entries())for(let i=0;i<points.length-1;i++){const p=points[i],q=points[i+1];segments.push({p,q,strand,z:(p.z+q.z)/2});}segments.sort((a,b)=>a.z-b.z);
 b.clearRect(0,0,N,N);const glow=b.createRadialGradient(S,S,10,S,S,S*.85);glow.addColorStop(0,'#573b26');glow.addColorStop(.47,'#2c2523');glow.addColorStop(1,'#0b1113');b.fillStyle=glow;b.fillRect(0,0,N,N);b.lineCap='round';
 for(const {p,q,strand,z} of segments){const a=project(p),e=project(q),depth=limit(.55+.7*z,0,1);b.beginPath();b.moveTo(...a);b.lineTo(...e);b.lineWidth=p.w*S*2.8;b.strokeStyle=`rgba(9,11,12,${.55+depth*.28})`;b.stroke();b.lineWidth=p.w*S*2.1;const col=[[207,153,89],[169,198,185],[219,191,146]][strand];b.strokeStyle=`rgb(${col.map(v=>Math.round(v*(.68+.55*depth))).join(',')})`;b.stroke();b.lineWidth=p.w*S*.47;b.strokeStyle=`rgba(255,236,193,${.2+depth*.52})`;b.stroke();}
 const inside=b.getImageData(0,0,N,N).data,dst=im.data;dst.set(outer);let open=0;
 if(s.opening>.0001)for(let k=0;k<mask.length;k++){if(!mask[k])continue;const x=xs[k],y=ys[k],d=aperture(s,x,y),p=k*4;if(d>.022)continue;const radial=Math.hypot(x-s.x,y-s.y),rimWidth=.038+.014*(1-zfront[k]);
 // A dark inward bevel with a warm highlight on the lower lip; not a painted transparent overlay.
 if(d>=-rimWidth){const w=limit((.022-d)/(.022+rimWidth),0,1),angle=Math.atan2(y-s.y,x-s.x),light=.5+.5*Math.sin(angle),gr=texture[k];const colors=[(71+88*light)*(1-w*.65),(46+56*light)*(1-w*.65),(31+40*light)*(1-w*.65)];for(let j=0;j<3;j++)dst[p+j]=outer[p+j]*(1-w)+colors[j]*w+gr*w*.35;}
 else{open++;const edge=limit((-d-rimWidth)/.046,0,1),shade=.54+.46*edge;for(let j=0;j<3;j++)dst[p+j]=inside[p+j]*shade;}
 }
 c.putImageData(im,0,0);return open;}
 return {draw};
}
