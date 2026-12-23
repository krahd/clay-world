'use strict';
const Shore=(()=>{
 const duration=78, count=12500;
 const clamp=x=>Math.max(0,Math.min(1,x));
 const ease=x=>x*x*(3-2*x);
 function state(t,i,n=count){
   // Uneven transit, with long stillness at both ends. No marks are created or removed.
   const onset=9+45*i/(n-1), travel=8+4*Math.sin(i*.012)**2;
   return clamp((t-onset)/travel);
 }
 function mark(t,i,r,n=count){
   const q=state(t,i,n), e=ease(q), a=r.slice(0,5), b=r.slice(5,10);
   const wave=Math.sin(Math.PI*q), bend=wave*(55+95*r[10]);
   const x=68+a[0]+(656+b[0]-a[0])*e;
   const y=110+a[1]+(b[1]-a[1])*e+bend;
   const angle=a[2]+(b[2]-a[2])*e+wave*.7*r[10];
   return [x,y,angle,a[3]+(b[3]-a[3])*e,a[4]+(b[4]-a[4])*e,q];
 }
 return {duration,count,state,mark};
})();
if(typeof module!=='undefined')module.exports=Shore;
