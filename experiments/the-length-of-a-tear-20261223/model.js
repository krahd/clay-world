/* An invented textile choreography. This is kinematic geometry, not cloth physics. */
const Tear=(()=>{'use strict';
const W=1000,H=1100,U=80,V=138,D=76,clamp=x=>Math.max(0,Math.min(1,x));
const ease=x=>{x=clamp(x);return x*x*(3-2*x)};
function rng(seed){return()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}}
const rand=rng(48719),palette=[[221,206,172],[174,153,117],[127,72,48],[70,111,113],[113,132,119],[232,183,111]];
const warp=Array.from({length:U+1},(_,i)=>({c:i>9&&i<18?2:i>60&&i<68?3:rand()<.21?1:0,j:rand()-.5,w:1.55+rand()*1.3,f:rand()}));
const weft=Array.from({length:V+1},(_,j)=>({c:j%29<2?5:rand()<.16?3:rand()<.22?2:1,j:rand()-.5,w:1.4+rand()*1.2,f:rand()}));
const seam=j=>40;
const breakTime=j=>12+43*(1-j/V)+2*Math.sin(j*.19)+.6*Math.sin(j*.66);
const severed=(j,t)=>j>25&&t>=breakTime(j);
const topology=[];
for(let i=0;i<=U;i++)for(let j=0;j<V;j++)topology.push([i,j,i,j+1,0,i]);
for(let j=0;j<=V;j++)for(let i=0;i<U;i++)topology.push([i,j,i+1,j,1,j]);
function frame(t){t=Math.min(D,Math.max(0,t));const rows=[];
 const rise=ease(t/9),fall=ease((t-56)/19),motion=rise*(1-fall);
 for(let j=0;j<=V;j++){
  const v=j/V, e= j<=25?0:ease((t-breakTime(j))/10), spread=e*Math.pow(Math.max(0,(j-25)/(V-25)),.83);
  const twist=-.59+1.8*v+.38*Math.sin(v*8-t*.13)*motion;
  const cx=-20+48*Math.sin(v*3.9)+19*Math.sin(t*.16+v*4)*motion*v;
  const width=236*(.91+.07*Math.sin(v*7)+.028*Math.cos(v*45));
  rows.push({v,e,spread,twist,cx,width,s:seam(j),fall});
 }
 function point(i,j,kind){const r=rows[j],v=r.v;let u=(i-U/2)/ (U/2);const side=i<=r.s?-1:1;const q=warp[Math.max(0,Math.min(U,Math.round(i)))];
  const split=r.spread, half=(i-r.s)/(side<0?r.s:U-r.s);
  const angle=r.twist+side*split*(.65+.68*Math.sin(v*7.4+side*.6));
  const local=u*r.width+2.1*Math.sin(u*29+v*15)+q.j*3.7+1.8*Math.sin(i*1.77+v*31);
  const fold=(10+12*v)*Math.sin(u*6.1+v*11)+5*Math.sin(u*13-v*15)+split*side*18*Math.sin(half*3+v*9);
  // The two banks share the intact centre above the tear, and separate below it.
  const dx=side*split*(138+45*Math.sin(v*5.2+side*.8)+r.fall*(side>0?72:19)*v*v);
  const x=r.cx+dx+local*Math.cos(angle)+fold*Math.sin(angle);
  let y=-421+786*v+22*u*Math.cos(angle)+16*Math.sin(v*6+u*2)*v+split*side*29*Math.sin(v*4+side)+r.fall*split*(side>0?-32:12)*v*v+weft[j].j*2.4+1.2*Math.sin(i*.71+j*1.2);
  const z=45*Math.sin(v*4)+local*Math.sin(angle)-fold*Math.cos(angle)+side*split*42*Math.sin(v*6)+((i+j)%2?1:-1)*(kind?-.8:.8);
  const p=1300/(1300-z);return {x:W/2+x*p,y:H/2+y*p,z,l:.45+.52*Math.abs(Math.cos(angle-.51+fold/70))+.08*Math.sin(u*4+v*9)};
 }
 const pts=Array.from({length:V+1},(_,j)=>Array.from({length:U+1},(_,i)=>point(i,j,0)));
 const out=[];function emit(a,b,q,variation=1){const z=(a.z+b.z)/2,shade=Math.max(1,Math.min(8,Math.round(((a.l+b.l)*.5)*variation*8))),rgb=palette[q.c].map(c=>Math.min(255,Math.round(c*shade/8)));out.push({a,b,z,color:rgb.join(','),w:q.w});}
 for(const [i,j,k,l,kind,n] of topology){const q=kind?weft[n]:warp[n],a=pts[j][i],b=pts[l][k];
  if(kind&&i===rows[j].s&&severed(j,t)){
   // The crossing yarn becomes two frayed ends. No replacement segment crosses the gap.
   const s=ease((t-breakTime(j))/4),len=5+q.f*17;
   for(const [p,other] of [[a,b],[b,a]]){let prev=p;const dx=other.x-p.x,dy=other.y-p.y,dist=Math.max(.001,Math.hypot(dx,dy));for(let m=1;m<=4;m++){const f=m/4,reach=(1-s)*dist*.5+s*len*.4;const next={x:p.x+dx/dist*reach*f+2.5*s*f*Math.sin(f*4+q.f*3),y:p.y+dy/dist*reach*f+len*f*f*s,z:p.z+f*(other.z-p.z)*.5*(1-s),l:p.l*.94};emit(prev,next,q,.9);prev=next;}}
  }else emit(a,b,q,kind?.89:1.06);
 }
 // hanging fringe on the free lower edges
 for(let i=0;i<=U;i++){const a=pts[V][i],q=warp[i],len=22+q.f*56;let prev=a;for(let m=1;m<=6;m++){const f=m/6,b={x:a.x+f*(10*Math.sin(i*3)+18*Math.sin(i*.45+t*.15)*motion),y:a.y+len*f,z:a.z+f*6*Math.cos(i),l:a.l*(1-.23*f)};emit(prev,b,q,1);prev=b;}}
 return out;
}
return {W,H,U,V,D,frame,seam,breakTime,severed,rng};})();
if(typeof module!=='undefined')module.exports=Tear;
