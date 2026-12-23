export const DT=1/60;
export const limit=(v,a,b)=>Math.min(b,Math.max(a,v));
export function create(){return {time:0,x:0,y:0,tx:0,ty:0,opening:0,held:false,still:false};}
export function point(s,x,y,held=s.held){if(!Number.isFinite(x)||!Number.isFinite(y))return false;const r=Math.hypot(x,y),scale=r>.74?.74/r:1;s.tx=x*scale;s.ty=y*scale;s.held=held;return true;}
export function tick(s,dt=DT){if(!(dt>0&&dt<=DT))throw Error('invalid step');if(!s.still)s.time+=dt;const move=1-Math.exp(-dt*12),rate=s.held?3.0:1.65;s.x+=(s.tx-s.x)*move;s.y+=(s.ty-s.y)*move;s.opening+=(Number(s.held)-s.opening)*(1-Math.exp(-dt*rate));if(!s.held&&s.opening<.001)s.opening=0;}
export function aperture(s,x,y){if(s.opening===0)return 1;const dx=x-s.x,dy=y-s.y,a=Math.atan2(dy,dx);const maxRad=Math.min(.365,(.97-Math.hypot(s.x,s.y))*.84);const rad=maxRad*Math.sqrt(s.opening)*(.94+.075*Math.cos(3*a+.7)+.045*Math.sin(5*a-1));return (Math.hypot(dx,dy)-rad);}
// Three twisted interior ribbons with continuously varying independent phases.
// These are 3D coordinates; the painter sorts local segments by depth.
export function ribbons(t){const list=[];for(let strand=0;strand<3;strand++){
 const points=[];for(let i=0;i<=180;i++){const u=i/180*Math.PI*2,a=u+t*(.21+strand*.035)+strand*2.0944;
 const r=.49+.11*Math.sin(3*u+t*.65+strand*2.1);const x=r*Math.cos(a),y=.64*r*Math.sin(a)+.17*Math.sin(2*u-t*.41+strand),z=.34*Math.sin(2*a+strand*1.2)+.08*Math.cos(3*u+t*.31);const w=.027+.032*(.5+.5*Math.sin(u*3+t*.4+strand));points.push({x,y,z,w});}
 list.push(points);
}return list;}
