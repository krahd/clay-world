// Turning Clay: a revolving material, not a world navigated by an avatar.
const U=384,V=256,TAU=Math.PI*2,TURN=18,DT=1/60;
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v));
const wrap=(v,n)=>((v%n)+n)%n;
function create(cast=false){return {cast,phase:0,time:0,marks:0,field:new Float32Array(U*V)};}
function tick(s,dt,turning=true){if(!Number.isFinite(dt)||dt<0||dt>.1)throw Error('step');s.time+=dt;if(turning)s.phase=wrap(s.phase+dt/TURN,1);}
function impression(s,u,v,amount=1){if(!Number.isFinite(u+v+amount)||v<.06||v>.94)return false;const cx=wrap(u,1)*U,cy=v*(V-1);for(let j=Math.max(0,Math.floor(cy-8));j<=Math.min(V-1,Math.ceil(cy+8));j++)for(let i=Math.floor(cx-9);i<=Math.ceil(cx+9);i++){let dx=(i-cx)/3.1,dy=(j-cy)/2.3;let q=dx*dx+dy*dy;const depression=-.036*Math.exp(-q),rim=.008*Math.exp(-((Math.sqrt(q)-1.8)**2)*2.8);let k=j*U+wrap(i,U);s.field[k]=clamp(s.field[k]+amount*(depression+rim),-.105,.035);}return true;}
function stamp(s,u,v,amount=1){if(!impression(s,u,v,amount))return false;if(s.cast)impression(s,u+.5,v,-amount*.75);s.marks++;return true;}
function sample(s,u,v){let x=wrap(u,1)*U,y=clamp(v,0,1)*(V-1),i=Math.floor(x),j=Math.floor(y),f=x-i,g=y-j;let a=s.field[j*U+i],b=s.field[j*U+wrap(i+1,U)],k=Math.min(j+1,V-1)*U;return (a*(1-f)+b*f)*(1-g)+(s.field[k+i]*(1-f)+s.field[k+wrap(i+1,U)]*f)*g;}
// The visible barrel is the front half of the cylinder; exact inverse of renderer.
function profile(v){return .85+.12*Math.sin(Math.PI*v)+.046*Math.cos(v*TAU+.45)+.018*Math.sin(v*TAU*2.2);}
function point(s,x,y){const v=(y-112)/410;if(v<.06||v>.94)return null;const r=166*profile(v),ratio=(x-320)/r;if(Math.abs(ratio)>.96)return null;return {u:wrap(s.phase+Math.asin(ratio)/TAU,1),v};}
function stroke(s,a,b){if(!a||!b)return 0;let du=wrap(b.u-a.u+.5,1)-.5,dv=b.v-a.v,n=Math.max(1,Math.ceil(Math.hypot(du*U,dv*V)/2));let count=0;for(let j=1;j<=n;j++)count+=stamp(s,a.u+du*j/n,a.v+dv*j/n);return count;}
if(typeof module!=='undefined')module.exports={U,V,TAU,TURN,DT,create,tick,stamp,sample,point,stroke,profile,wrap};
