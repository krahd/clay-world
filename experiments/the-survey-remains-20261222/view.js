(()=>{'use strict';const {W,H,N,make,deposit,noise,hash,clamp}=Survey;
const canvas=document.querySelector('#work'),ctx=canvas.getContext('2d',{alpha:false}),img=ctx.createImageData(W,H),s=make(),initial=deposit(s,0).slice();
const paper=new Float32Array(N),grain=new Float32Array(N),material=new Float32Array(N);const shadow=new Float32Array(N);
for(let y=0;y<H;y++)for(let x=0;x<W;x++){let i=y*W+x;paper[i]=(noise(x*.012,y*.012)-.5)*9+(hash(x,y)-.5)*5;grain[i]=(hash(x+19,y+7)-.5)*10;material[i]=(noise(x*.085+6,y*.085+1)-.5)*15+(noise(x*.018,y*.018)-.5)*24;}
// Fixed survey: boundary of the initial material, with a subdivision into irregular parcels.
const survey=document.createElement('canvas');survey.width=W;survey.height=H;const g=survey.getContext('2d');
const centers=[[148,145],[220,112],[295,135],[343,199],[244,200],[158,233],[195,307],[287,294],[321,249],[244,354]];
function cell(x,y){let b=Infinity,k=-1;for(let j=0;j<centers.length;j++){let p=centers[j],d=(x-p[0])**2+(y-p[1])**2;if(d<b){b=d;k=j}}return k;}
// Marching segments with bilinear interpolation, rather than pixel outlines.
function trace(field,threshold,step,style,width){g.beginPath();for(let y=1;y<H-step-1;y+=step)for(let x=1;x<W-step-1;x+=step){let v=[field(y*W+x),field(y*W+x+step),field((y+step)*W+x+step),field((y+step)*W+x)],p=[[x,y],[x+step,y],[x+step,y+step],[x,y+step]],pts=[];for(let j=0;j<4;j++){let n=(j+1)%4;if((v[j]>=threshold)!=(v[n]>=threshold)){let t=(threshold-v[j])/(v[n]-v[j]);pts.push([p[j][0]+(p[n][0]-p[j][0])*t,p[j][1]+(p[n][1]-p[j][1])*t]);}}for(let j=0;j+1<pts.length;j+=2){g.moveTo(...pts[j]);g.lineTo(...pts[j+1]);}}g.strokeStyle='rgba(238,223,189,.58)';g.lineWidth=width+1.3;g.stroke();g.strokeStyle=style;g.lineWidth=width;g.stroke();}
trace(i=>initial[i],.65,3,'rgba(44,65,70,.93)',1.1);
// Survey boundary between parcels, clipped to original coastline; continuous line segments with surveyed corners.
g.save();g.strokeStyle='rgba(42,62,67,.88)';g.lineWidth=.78;
for(let a=0;a<centers.length;a++)for(let b=a+1;b<centers.length;b++){let p=centers[a],q=centers[b],mx=(p[0]+q[0])/2,my=(p[1]+q[1])/2,dx=q[1]-p[1],dy=p[0]-q[0],l=Math.hypot(dx,dy);dx/=l;dy/=l;let drawing=false;g.beginPath();for(let r=-400;r<=400;r+=.75){let x=mx+r*dx,y=my+r*dy,ix=Math.round(x),iy=Math.round(y),valid=ix>=0&&ix<W&&iy>=0&&iy<H&&initial[iy*W+ix]>.65;let da=(x-p[0])**2+(y-p[1])**2;if(valid)for(let c=0;c<centers.length;c++)if(c!==a&&c!==b&&((x-centers[c][0])**2+(y-centers[c][1])**2)<da-.01){valid=false;break;}if(valid){if(drawing)g.lineTo(x,y);else g.moveTo(x,y);drawing=true;}else drawing=false;}g.strokeStyle='rgba(238,223,189,.62)';g.lineWidth=1.8;g.stroke();g.strokeStyle='rgba(42,62,67,.90)';g.lineWidth=.85;g.stroke();}g.restore();
// Sparse surveyed control points, no fictitious geographic names.
g.fillStyle='#31464a';g.strokeStyle='#31464a';g.lineWidth=.8;for(const [x,y] of centers){if(initial[y*W+x]>.65){g.beginPath();g.arc(x,y,2,0,Math.PI*2);g.stroke();g.fillRect(x-.5,y-.5,1,1);}}
// Corner registration marks stay on the survey plane.
g.strokeStyle='rgba(44,65,70,.65)';g.lineWidth=.8;for(const [x,y] of [[49,36],[671,36],[49,414],[671,414]]){g.beginPath();g.moveTo(x-7,y);g.lineTo(x+7,y);g.moveTo(x,y-7);g.lineTo(x,y+7);g.stroke();}
function render(t){let h=deposit(s,t);const d=img.data;shadow.fill(0); // Light travels diagonally down-right. Horizon approximation.
 for(let y=1;y<H;y++)for(let x=1;x<W;x++){let i=y*W+x;shadow[i]=Math.max(0,h[i-W-1]*1.18,shadow[i-W-1]-1.3);}
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){let i=y*W+x,k=i*4,z=h[i];let sh=clamp((shadow[i]-z*1.18)/16);let vignette=5*((x-W/2)**2/(W/2)**2+(y-H/2)**2/(H/2)**2);
  let pr=231+paper[i]-vignette-29*sh,pg=225+paper[i]-vignette-30*sh,pb=210+paper[i]-vignette-29*sh;
  let a=clamp(z*1.7),left=x?h[i-1]:z,right=x<W-1?h[i+1]:z,up=y?h[i-W]:z,down=y<H-1?h[i+W]:z;
  let nx=(left-right)*.46,ny=(up-down)*.46,norm=Math.hypot(nx,ny,1),dot=(nx*-.52+ny*-.61+.60)/norm;
  let lit=.79+.43*dot-.18*sh;let pale=clamp((6-z)/7),m=material[i]+grain[i];
  let cr=(157+19*pale+m)*lit,cg=(90+17*pale+m*.63)*lit,cb=(65+14*pale+m*.43)*lit;
  // Fine height contours are the material's own, unlike the immovable survey.
  const contour=Math.abs((z/5.7)%1-.5);if(z>5&&contour<.065){let v=(.065-contour)*22;cr-=v;cg-=v;cb-=v;}
  d[k]=pr*(1-a)+cr*a;d[k+1]=pg*(1-a)+cg*a;d[k+2]=pb*(1-a)+cb*a;d[k+3]=255;
 }
 ctx.putImageData(img,0,0);ctx.drawImage(survey,0,0);canvas.dataset.progress=String(t.toFixed(5));
}
const D=84000,slider=document.querySelector('#position'),play=document.querySelector('#play'),time=document.querySelector('#time');let elapsed=0,playing=!matchMedia('(prefers-reduced-motion: reduce)').matches,last=0,drawn=-1;
function label(){play.textContent=playing?'Pause':elapsed>=D?'Replay':'Play';slider.value=String(elapsed);let sec=Math.floor(elapsed/1000);time.textContent=`${Math.floor(sec/60)}:${String(sec%60).padStart(2,'0')} / 1:24`;}
function draw(){render(elapsed/D);drawn=elapsed;label();}
function tick(now){if(playing&&last){elapsed=Math.min(D,elapsed+Math.min(250,now-last));if(elapsed>=D)playing=false;}last=now;if((playing&&elapsed-drawn>42)||elapsed!==drawn&&!playing)draw();requestAnimationFrame(tick);}
play.addEventListener('click',()=>{if(elapsed>=D)elapsed=0;playing=!playing;last=0;draw();});slider.addEventListener('input',()=>{playing=false;elapsed=Number(slider.value);last=0;draw();});document.addEventListener('visibilitychange',()=>{last=0;});draw();requestAnimationFrame(tick);
})();
