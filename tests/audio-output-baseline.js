let audio=null,lastNote=-10;function note(i){if(!$('sound').checked)return;try{audio ||= new (window.AudioContext||window.webkitAudioContext)();if(audio.state!=='running')return;let o=audio.createOscillator(),g=audio.createGain();o.type='sine';o.frequency.value=[261.63,329.63,392,440,523.25][i%5];g.gain.setValueAtTime(.07,audio.currentTime);g.gain.exponentialRampToValueAtTime(.001,audio.currentTime+.5);o.connect(g).connect(audio.destination);o.start();o.stop(audio.currentTime+.52)}catch(e){$('sound').checked=false;}}
function resonantNote(hit){if(!$('sound').checked||!audio||audio.state!=='running')return;const at=audio.currentTime,base=[196,246.94,293.66,369.99,440][hit.tone],v=new T.Vector3(hit.x,hit.y,hit.z).sub(camera.position),right=new T.Vector3().setFromMatrixColumn(camera.matrixWorld,0),pan=Math.max(-1,Math.min(1,v.dot(right)/8)),gain=.095*hit.energy/(1+.028*v.length());const mix=audio.createGain(),stereo=audio.createStereoPanner();stereo.pan.value=pan;mix.connect(stereo).connect(audio.destination);let remain=4;for(const [k,ratio] of [1,1.995,2.76,4.08].entries()){const osc=audio.createOscillator(),env=audio.createGain(),decay=[.8,.49,.28,.17][k];osc.type='sine';osc.frequency.value=base*ratio;env.gain.setValueAtTime(.0001,at);env.gain.exponentialRampToValueAtTime(Math.max(.0002,gain/[1,3,5,9][k]),at+.008);env.gain.exponentialRampToValueAtTime(.0001,at+decay);osc.connect(env).connect(mix);osc.start(at);osc.stop(at+decay+.02);osc.onended=()=>{osc.disconnect();env.disconnect();if(--remain===0){mix.disconnect();stereo.disconnect();}}}}
$('sound').onchange=()=>{if($('sound').checked){try{audio ||= new (window.AudioContext||window.webkitAudioContext)();audio.resume().catch(()=>{$('sound').checked=false})}catch(e){$('sound').checked=false}}};
// The unmarked flower is also an instrument: ten deliberately uneven petals
// are independent tactile voices. No predetermined melody or puzzle solution.
const flowerInstrument=actors.find(a=>a.m.name==='Flower');
const flowerPetalMeshes=flowerInstrument.meshes.filter(m=>/^Drawn petal \d+$/.test(m.name));
const petalPitches=[0,2,4,7,9,12,14,16,19,21];
const petalStrikes=Array(10).fill(-100);
let petalTouches=0,lastPetal=-1,petalLastInvitation=-100;
function pluckFlowerPetal(index){
 if(!Number.isInteger(index)||index<0||index>=10)return false;
 const time=world.time;
 petalStrikes[index]=time;
 petalTouches++;lastPetal=index;
 // A nearby inhabitant may come to listen, but playing never forces one.
 if(world.manual.index<0&&time-petalLastInvitation>2.8){
  const a=world.agents[5];world.call(a.x,a.z);petalLastInvitation=time;
 }
 if($('sound').checked){
  try{
   audio ||=new (window.AudioContext||window.webkitAudioContext)();
   if(audio.state==='running'){
    const f=220*Math.pow(2,petalPitches[index]/12),at=audio.currentTime;
    const osc=audio.createOscillator(),overtone=audio.createOscillator(),env=audio.createGain();
    const filter=audio.createBiquadFilter();filter.type='lowpass';filter.frequency.value=1800;
    const stereo=audio.createStereoPanner();
    stereo.pan.value=Math.max(-1,Math.min(1,(index-4.5)/5));
    osc.type='triangle';osc.frequency.value=f;
    overtone.type='sine';overtone.frequency.value=2*f;
    const mix=audio.createGain();mix.gain.value=.7;
    env.gain.setValueAtTime(.0001,at);
    env.gain.exponentialRampToValueAtTime(.11,at+.014);
    env.gain.exponentialRampToValueAtTime(.0001,at+.86);
    osc.connect(env);overtone.connect(mix).connect(env);env.connect(filter).connect(stereo).connect(audio.destination);
    osc.start(at);overtone.start(at);osc.stop(at+.88);overtone.stop(at+.88);
    osc.onended=()=>{osc.disconnect();overtone.disconnect();mix.disconnect();env.disconnect();filter.disconnect();stereo.disconnect();};
   }
  }catch(e){console.warn('Flower instrument sound',e.message);}
 }
 return true;
}
