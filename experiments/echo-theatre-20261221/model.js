/* Independent fixed-step movement phrase model. No dependencies. */
const N=120, clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
function create(mode='conversation') {return {mode,t:0,drag:null,phrase:null,previous:null,age:0,record:[],poses:[[0,0],[0,0],[0,0]],from:[[0,0],[0,0],[0,0]],count:0,turn:null};}
function begin(s,x,y){s.drag=[clamp(x,-1,1),clamp(y,-1,1)];s.record=[];}
function move(s,x,y){if(s.drag)s.drag=[clamp(x,-1,1),clamp(y,-1,1)];}
function end(s,accept=true){if(!s.drag)return false;s.drag=null;const a=s.record;s.record=[];if(!accept||a.length<8)return false;let span=0;for(const p of a)span=Math.max(span,Math.hypot(p[0]-a[0][0],p[1]-a[0][1]));if(span<.12)return false;
// Relative motion; close smoothly to neutral with a short return, rather than teleporting.
const raw=Array.from({length:96},(_,i)=>{let j=i*(a.length-1)/95,k=Math.floor(j),f=j-k,q=a[Math.min(k+1,a.length-1)],p=a[k];return [0,1].map(d=>p[d]*(1-f)+q[d]*f)});
const p=raw[95],q=raw[0];s.previous=s.phrase;s.turn=a.map(p=>p.slice());s.phrase=raw.concat(Array.from({length:24},(_,i)=>{let f=(1-Math.cos(Math.PI*(i+1)/24))/2;return [p[0]*(1-f)+q[0]*f,p[1]*(1-f)+q[1]*f]}));s.from=s.poses.map(p=>p.slice());s.age=0;s.count++;return true;}
function step(s){s.t++;s.age++;if(s.drag){s.record.push(s.drag.slice());if(s.record.length>480)s.record.shift();}
for(let i=0;i<3;i++){let p=[0,0];if(s.turn && s.mode==='conversation') {
// The lead finishes on release; the other actors answer once, with their own time and motion.
const a=s.turn,d=a.length,lag=[0,8,Math.floor(d*.6)+12][i],rate=[1,1,.8][i];
const j=(s.age-lag)*rate;
if(i>0&&j>=0&&j<d+20){let k=Math.min(d-1,Math.floor(j)),f=Math.min(1,Math.max(0,j-k)),v=a[k].map((x,h)=>x*(1-f)+a[Math.min(k+1,d-1)][h]*f);let env=Math.min(1,j/10,(d+20-j)/20);p=i===1?[-v[0]*.85*env,v[1]*.78*env]:[v[0]*.65*env,-v[1]*.92*env];}
} else if(s.phrase){const lag=s.mode==='reply'?[0,22,48][i]:0;const j=((s.age-lag)%N+N)%N;let v=s.phrase[j];if(s.mode==='reply'&&i===1)v=[-v[0]*.8,v[1]*.75];if(s.mode==='reply'&&i===2){let old=s.phrase[(j+N-8)%N];v=[(v[0]+old[0])*.45,-v[1]*.9];}let fade=clamp((s.age-lag)/18,0,1);p=[0,1].map(d=>s.from[i][d]*(1-fade)+v[d]*fade);}
if(i===0&&s.drag)p=s.drag;s.poses[i]=s.poses[i].map((v,d)=>v+(p[d]-v)*.22);}}
if(typeof module!=='undefined')module.exports={create,begin,move,end,step,N};
