/* Silt register: a finite dust fall, spatial occlusion and deposition in time. */
const W=360,H=384,K=145,DT=1/6;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
function hash(a,b){let z=Math.imul(a+149,0x45d9f3b)^Math.imul(b+283,0x27d4eb2d);z=Math.imul(z^(z>>>16),0x45d9f3b);return ((z^(z>>>16))>>>0)/4294967296;}
const slits=[[.085,.024,.76],[.182,.008,.85],[.31,.045,.66],[.47,.018,.96],[.58,.056,.80],[.76,.012,.9],[.89,.033,.72]];
function opening(u){let t=0.04;for(const [c,w,p] of slits)t+=p*Math.exp(-(((u-c)/w)**2));return clamp(t,0,.97);}
function capacity(u){let weight=0,total=0;for(const [c,w,p] of slits){const k=p*Math.exp(-(((u-c)/w)**2));weight+=k;total+=k*w;}return 5+1100*(weight>1e-8?total/weight:0);}
function create(clog=true){return {sheet:new Float32Array(W*H),caught:new Float64Array(K),holes:new Float64Array(K),x:.5,row:0,source:0,printed:0,retained:0,clog};}
function permeability(m,j){return opening((j+.5)/K)*(m.clog?Math.exp(-m.holes[j]/capacity((j+.5)/K)):1);}
function step(m){if(m.row>=H)return false;const left=Math.round(clamp(m.x,K/(2*W),1-K/(2*W))*W-K/2);for(let i=0;i<W;i++){const j=i-left,amount=(.65+.35*Math.cos((i/W-.5)*2.3))*(.8+.4*hash(i,m.row));let passing=amount;if(j>=0&&j<K){const p=permeability(m,j);passing=amount*p;const retained=amount-passing;m.caught[j]+=retained;m.holes[j]+=retained*opening((j+.5)/K);m.retained+=retained;}m.sheet[m.row*W+i]=passing;m.source+=amount;m.printed+=passing;}m.row++;return true;}
if(typeof module!=='undefined')module.exports={W,H,K,DT,create,step,opening,permeability,hash,clamp};
