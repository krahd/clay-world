/* Position-based cloth approximation, no self collision. One deliberately fragile support. */
const C=35,R=49,N=C*R,dt=1/60, duration=38, sample=5;
const idx=(i,j)=>j*C+i; const left=idx(2,0),right=idx(C-3,0);
function simulate(){
 const p=new Float64Array(N*3),old=new Float64Array(N*3), links=[];
 const mass=new Float64Array(N).fill(1); mass[left]=mass[right]=0;
 for(let j=0;j<R;j++)for(let i=0;i<C;i++){let k=idx(i,j)*3; p[k]=(i-(C-1)/2)*13;p[k+1]=j*11-315;p[k+2]=7*Math.sin(i*.71+j*.24)+3*Math.sin(i*.3-j*.5)}
 old.set(p); const rest=p.slice();
 function link(a,b,stiff){let k=a*3,l=b*3;links.push([k,l,Math.hypot(rest[k]-rest[l],rest[k+1]-rest[l+1],rest[k+2]-rest[l+2]),stiff,a,b]);}
 for(let j=0;j<R;j++)for(let i=0;i<C;i++){let a=idx(i,j);if(i+1<C)link(a,idx(i+1,j),.93);if(j+1<R)link(a,idx(i,j+1),.93);if(i+1<C&&j+1<R){link(a,idx(i+1,j+1),.65);link(idx(i+1,j),idx(i,j+1),.65)}if(i+2<C)link(a,idx(i+2,j),.18);if(j+2<R)link(a,idx(i,j+2),.18)}
 let fatigue=0, released=-1;const frames=[],loads=[];
 function frame(){frames.push(Int16Array.from(p,x=>Math.max(-32767,Math.min(32767,Math.round(x*16)))))}
 frame();
 for(let s=1;s<=duration/dt;s++){
  let t=s*dt,load=0;
  for(let j=0;j<R;j++)for(let i=0;i<C;i++){let a=idx(i,j),k=a*3;if(!mass[a])continue;
   let x=p[k],y=p[k+1],z=p[k+2];let wind=(1-Math.exp(-t*.7))*(.7+.3*Math.sin(t*.51))*Math.exp(-Math.max(0,t-24)*.15);
   p[k]+=(x-old[k])*.984+dt*dt*(wind*(17*Math.sin(t*.73+j*.14)+13));
   p[k+1]+=(y-old[k+1])*.984+dt*dt*260;
   p[k+2]+=(z-old[k+2])*.984+dt*dt*wind*(85*Math.sin(t*.92-j*.075+i*.06)+24*Math.sin(t*1.7+i*.2));old[k]=x;old[k+1]=y;old[k+2]=z;
  }
  for(let it=0;it<10;it++)for(let q=0;q<links.length;q++){
   const [k,l,r,st,a,b]=links[it%2?links.length-1-q:q];const wa=mass[a],wb=mass[b];if(!wa&&!wb)continue;
   let x=p[l]-p[k],y=p[l+1]-p[k+1],z=p[l+2]-p[k+2],d=Math.hypot(x,y,z);if(d<1e-8)continue;
   let f=(d-r)/d*st/(wa+wb);if(a===right||b===right)load+=Math.max(0,d-r)*st;
   p[k]+=x*f*wa;p[k+1]+=y*f*wa;p[k+2]+=z*f*wa;p[l]-=x*f*wb;p[l+1]-=y*f*wb;p[l+2]-=z*f*wb;
  }
  if(released<0){fatigue+=Math.max(0,load-.15)*dt;if(fatigue>1080){mass[right]=1;released=s;}}
  if(s%sample===0){frame();loads.push(load)}
 }
 return {C,R,N,dt,duration,sample,frames,released,fatigue,loads,left,right};
}
if(require.main===module){const fs=require('fs');const a=simulate();console.log(JSON.stringify({frames:a.frames.length,released:a.released,seconds:a.released*a.dt,fatigue:a.fatigue,loadRange:[Math.min(...a.loads),Math.max(...a.loads)]}));if(process.argv[2])fs.writeFileSync(process.argv[2],Buffer.concat(a.frames.map(f=>Buffer.from(f.buffer))));}
module.exports={simulate,C,R,N,dt,duration,sample,left,right};
