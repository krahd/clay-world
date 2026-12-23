/* Original procedural terrain, no external imagery or dependencies. */
(function(root){
'use strict';
const W=720,H=450,N=W*H;
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const smooth=x=>{x=clamp(x);return x*x*(3-2*x)};
const fract=x=>x-Math.floor(x);
function hash(x,y){let n=Math.imul(x,374761393)+Math.imul(y,668265263);n=Math.imul(n^(n>>>13),1274126177);return ((n^(n>>>16))>>>0)/4294967295;}
function noise(x,y){const ix=Math.floor(x),iy=Math.floor(y),u=smooth(x-ix),v=smooth(y-iy);return (hash(ix,iy)*(1-u)+hash(ix+1,iy)*u)*(1-v)+(hash(ix,iy+1)*(1-u)+hash(ix+1,iy+1)*u)*v;}
function terrain(x,y){
 const u=(x-244)/153,v=(y-220)/145;
 const a=Math.atan2(v,u),r=Math.hypot(u,v);
 const edge=1+.11*Math.sin(3*a+.8)+.085*Math.cos(5*a-1.1)+.04*Math.sin(9*a+2)+.055*(noise(x*.055,y*.055)-.5);
 const inlet=.34*Math.exp(-((u-.55)**2/.082+(v+.28)**2/.045));
 const d=edge-r-inlet;
 if(d<=0)return 0;
 const ridge=.35+.65*noise(x*.024+7,y*.024+9);
 const valleys=.70+.30*Math.sin(x*.067+1.8*Math.sin(y*.024)+1.2*noise(x*.04,y*.04));
 const peaks=1.3*Math.exp(-((u+.25)**2/.16+(v+.31)**2/.22))+.75*Math.exp(-((u-.36)**2/.1+(v-.36)**2/.16));
 return 20*Math.pow(Math.min(1,d),.67)*(ridge*valleys+.49+peaks)*(.83+.32*noise(x*.095,y*.095));
}
function make(){const particles=[];let total=0;
 for(let y=40;y<H-40;y+=2)for(let x=35;x<W-35;x+=2){const h=terrain(x,y);if(!h)continue;
  const u=(x-244),v=(y-220),split=(v-.26*u+12+16*Math.sin(u*.028)+6*Math.sin(u*.071)>0?1:-1);
  const ex=(split<0?495:410)+u*.79+v*(split<0?.24:.15)+12*Math.sin(v*.026);
  const ey=225+v*.70-u*(split<0?.25:.05)+split*35+9*Math.cos(u*.04);
  const jx=(hash(x+31,y)-.5)*1.8,jy=(hash(x,y+61)-.5)*1.8;
  const start=.045+.30*clamp((380-x)/290)+.04*noise(x*.02,y*.02)+(split>0?.035:0);
  const end=.65+.24*clamp((380-x)/290)+.035*noise(x*.025+2,y*.025+5)+(split>0?.06:0);
  const arc=-23*Math.sin(v*.02)+8*Math.sin(u*.034);
  particles.push({x:x+jx,y:y+jy,ex:ex+jx,ey:ey+jy,m:h*4,start,end,arc});total+=h*4;
 }
 return {particles,total,raw:new Float32Array(N),tmp:new Float32Array(N),height:new Float32Array(N)};
}
function at(p,t){let q=smooth((t-p.start)/(p.end-p.start));return [p.x+(p.ex-p.x)*q,p.y+(p.ey-p.y)*q+Math.sin(Math.PI*q)*p.arc];}
function deposit(s,t){let a=s.raw,b=s.tmp,c=s.height;a.fill(0);
 for(const p of s.particles){const [x,y]=at(p,t),ix=Math.floor(x),iy=Math.floor(y),u=x-ix,v=y-iy,i=iy*W+ix;
  a[i]+=p.m*(1-u)*(1-v);a[i+1]+=p.m*u*(1-v);a[i+W]+=p.m*(1-u)*v;a[i+W+1]+=p.m*u*v;}
 // Normalized five-tap separable Gaussian, zero boundary (all parcels remain interior).
 const k=[1/16,4/16,6/16,4/16,1/16];
 for(let pass=0;pass<4;pass++){
  const src=pass?c:a;b.fill(0);for(let y=0;y<H;y++)for(let x=2;x<W-2;x++){let i=y*W+x;b[i]=src[i-2]*k[0]+src[i-1]*k[1]+src[i]*k[2]+src[i+1]*k[3]+src[i+2]*k[4];}
  c.fill(0);for(let y=2;y<H-2;y++)for(let x=0;x<W;x++){let i=y*W+x;c[i]=b[i-2*W]*k[0]+b[i-W]*k[1]+b[i]*k[2]+b[i+W]*k[3]+b[i+2*W]*k[4];}
 }
 return c;
}
const api={W,H,N,make,at,deposit,noise,hash,clamp,smooth};if(typeof module!=='undefined')module.exports=api;else root.Survey=api;
})(typeof globalThis!=='undefined'?globalThis:this);
