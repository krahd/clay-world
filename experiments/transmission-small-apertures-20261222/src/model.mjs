export const TAU=2*Math.PI;
export const wrap=a=>((a%TAU)+TAU)%TAU;
export const clamp=(a,l,h)=>Math.max(l,Math.min(h,a));
// Perforations are actual closed shape paths, not an alpha texture.
export function outline(layer,t){return (layer?1.025:.955)+.015*Math.sin(5*t+layer*.7)+.013*Math.sin(3*t+1.8)+.006*Math.sin(11*t+layer);}
export function holes(layer){const out=[];for(let band=0;band<3;band++){const n=[6,11,15][band],r=[.25,.50,.75][band];for(let i=0;i<n;i++){const t=TAU*i/n+band*.11+layer*(.10+.08*Math.sin(i*1.7+band));const cr=r+.014*Math.sin(i*2.7+layer*4+band);out.push({x:cr*Math.cos(t),y:cr*Math.sin(t),a:[.075,.084,.089][band]*(1+.13*Math.sin(i*2.31+layer)),b:[.052,.061,.066][band]*(1+.12*Math.cos(i*1.71+layer)),t:t+Math.PI/2+.32*Math.sin(i*2.13+layer),phase:i*2.4+layer});}}return out;}
export function holePoint(h,t){const w=1+.06*Math.sin(t*3+h.phase)+.045*Math.cos(t*5-h.phase);const x=h.a*Math.cos(t)*w,y=h.b*Math.sin(t)*w,c=Math.cos(h.t),s=Math.sin(h.t);return [h.x+x*c-y*s,h.y+x*s+y*c];}
export function polygonContains(poly,x,y){let inPoly=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){const a=poly[i],b=poly[j];if((a[1]>y)!=(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])inPoly=!inPoly;}return inPoly;}
export const aperturePolygons=[0,1].map(layer=>holes(layer).map(h=>Array.from({length:32},(_,i)=>holePoint(h,i*TAU/32))));
export function create(){return {front:.16,rear:0,time:0,turns:0,still:false,drag:false};}
export function turn(s,delta){if(!Number.isFinite(delta))return;s.front=wrap(s.front+delta);s.turns+=Math.abs(delta);}
export function tick(s,dt){if(!s.still){s.time+=clamp(dt,0,.1);s.rear=wrap(.16*Math.sin(s.time*.07)+s.time*.022);}}
