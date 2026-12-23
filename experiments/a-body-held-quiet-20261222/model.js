(function(root){
 'use strict';
 const count=7, stride=13, TAU=Math.PI*2;
 const clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
 function drive(t,i){
   // Two neighbouring resonances emerge and recede over a 77-second cycle.
   const phase=TAU*t/77, p=TAU*i/count;
   return .032+.84*Math.exp(5.4*(Math.cos(phase-p)-1))+.22*Math.exp(3.8*(Math.cos(phase-p-1.22)-1));
 }
 function sample(field,n,x,y){
   const ix=clamp(Math.round(x*(n-1)),0,n-1), iy=clamp(Math.round(y*(n-1)),0,n-1), k=(iy*n+ix)*stride;
   if(field[k]<128)return null;
   return Array.from({length:count},(_,i)=>(field[k+4+i]-128)/126);
 }
 function target(t,contact){return Array.from({length:count},(_,i)=>drive(t,i)/(1+(contact?36*contact[i]*contact[i]:0)));}
 function step(a,t,contact,dt){const b=target(t,contact); return a.map((v,i)=>v+(b[i]-v)*(1-Math.exp(-dt/(b[i]<v?.22:1.15))));}
 function energy(a){return a.reduce((s,v)=>s+v*v,0);}
 root.Quiet={count,stride,clamp,drive,sample,target,step,energy};
 if(typeof module!=='undefined')module.exports=root.Quiet;
})(typeof globalThis!=='undefined'?globalThis:this);
