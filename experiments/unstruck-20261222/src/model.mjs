// Two resonant bodies. The complex variables describe slow modal envelopes,
// not physical displacements at the carrier frequency. Symmetric coupling
// rotates the two envelopes and conserves their squared norm before damping.
export const DT=1/120, frequencies=[179,291,463,667];
const coupling=[1.4,1.08,.66,.40],detune=[.19,.32,.46,.71],decay=[.26,.39,.60,.81],weight=[.65,.40,.23,.12];
export function create(linked=true,drive=true){return {time:0,linked,drive,held:[false,false],a:new Float64Array(8),b:new Float64Array(8),next:0,pulse:0};}
export function energy(s,side){const v=side===0?s.a:s.b;return v.reduce((t,x)=>t+x*x,0);}
export function impulse(s,side,strength=1){const a=side===0?s.a:s.b;for(let m=0;m<4;m++){const p=(s.pulse+1)*(m+1)*1.13; a[2*m]+=strength*weight[m]*Math.cos(p);a[2*m+1]+=strength*weight[m]*Math.sin(p);}s.pulse++;}
export function tick(s,dt=DT){if(!(dt>0&&dt<=DT))throw Error('invalid dt');
 if(s.drive&&s.time>=s.next){const side=s.pulse%3===2?1:0;impulse(s,side,.70+.20*Math.sin(s.pulse*2.1));s.next=s.time+2.35+.75*Math.sin(s.pulse*1.73);}
 for(let m=0;m<4;m++){const j=m*2,a=s.a,b=s.b,theta=(s.linked?coupling[m]:0)*dt,co=Math.cos(theta),si=Math.sin(theta);const ar=a[j],ai=a[j+1],br=b[j],bi=b[j+1];
  // exp(-i K dt) mixing, followed by a signed detuning rotation and damping.
  const x=co*ar+si*bi,y=co*ai-si*br,u=co*br+si*ai,v=co*bi-si*ar;
  const c=Math.cos(detune[m]*dt),d=Math.sin(detune[m]*dt),ra=Math.exp(-(decay[m]+(s.held[0]?5.4:0))*dt),rb=Math.exp(-(decay[m]+(s.held[1]?5.4:0))*dt);
  a[j]=ra*(c*x-d*y);a[j+1]=ra*(d*x+c*y);b[j]=rb*(c*u+d*v);b[j+1]=rb*(-d*u+c*v);
 }s.time+=dt;
}
export function envelope(s,side){return Math.min(1,Math.sqrt(energy(s,side)));}
