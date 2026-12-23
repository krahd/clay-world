export const TAU=2*Math.PI;
export const wrap=a=>((a%TAU)+TAU)%TAU;
export const clamp=(a,l,h)=>Math.max(l,Math.min(h,a));
// Perforations are actual closed shape paths, not an alpha texture.
export function outline(layer,t){return (layer?1.025:.955)+.015*Math.sin(5*t+layer*.7)+.013*Math.sin(3*t+1.8)+.006*Math.sin(11*t+layer);}
// Rounded crescent-shaped openings in staggered concentric bands.
// Every slot has an actual closed boundary and clearance from its neighbours.
export function holes(layer){const out=[];for(let band=0;band<3;band++){const n=(layer?[3,5,7]:[3,4,6])[band],r=[.235,.485,.755][band];for(let i=0;i<n;i++){const t=TAU*i/n+band*.47+layer*(.43+.045*Math.sin(i*1.7+band));out.push({r:r+.009*Math.sin(i*2.7+layer*4+band),t,span:TAU/n*(.345+.025*Math.sin(i*1.81+layer)),width:[.073,.084,.086][band]*(1+.08*Math.cos(i*2.31+layer)),phase:i*2.4+layer});}}return out;}
export function holePoint(h,t){const a=h.t+h.span*Math.cos(t),r=h.r+h.width*Math.sin(t)*(1+.12*Math.cos(t+h.phase))+.012*Math.sin(3*a+h.phase);return [r*Math.cos(a),r*Math.sin(a)];}
export function polygonContains(poly,x,y){let inPoly=false;for(let i=0,j=poly.length-1;i<poly.length;j=i++){const a=poly[i],b=poly[j];if((a[1]>y)!=(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])inPoly=!inPoly;}return inPoly;}
export const aperturePolygons=[0,1].map(layer=>holes(layer).map(h=>Array.from({length:48},(_,i)=>holePoint(h,i*TAU/48))));
export function create(){return {front:.16,rear:0,time:0,turns:0,still:false,drag:false};}
export function turn(s,delta){if(!Number.isFinite(delta))return;s.front=wrap(s.front+delta);s.turns+=Math.abs(delta);}
export function tick(s,dt){if(!s.still){s.time+=clamp(dt,0,.1);s.rear=wrap(.16*Math.sin(s.time*.07)+s.time*.022);}}
