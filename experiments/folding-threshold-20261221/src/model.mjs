// One travelling clay body, no unlocks, resources, progress counters or score.
export const ROOMS = [
 {id:'kiln',title:'The warm room',friend:'Dog',hint:'Pull the clay moon up or sideways, or tap it. Dog likes strange shapes.',actions:[['shape','Change moon shape'],['friend','Ask Dog to copy it']]},
 {id:'throat',title:'The singing throat',friend:'Monster',hint:'Touch a bell. The moon keeps its last three notes.',actions:[['note0','Low bell'],['note1','Middle bell'],['note2','High bell'],['friend','Ask Monster to sing']]},
 {id:'night',title:'The room of borrowed night',friend:'Flower',hint:'Your moon has a secret animal. Turn the lantern, or ask Flower to dance with it.',actions:[['reveal','Turn the lantern'],['friend','Ask Flower to dance']]}
];
export const SHAPES=['Round','Squashed','Tall'];
export const NIGHT_ANIMALS=['Curl','Skate','Stilt'];
export const NIGHT_VERBS=['curls into a little spiral','spreads two wide fins','reaches up on long legs'];
export const NOTES=['Low','Middle','High'];
export const PITCH=[220,293.66,369.99];
export function initial(){return {room:0,shape:0,notes:[],angle:0,history:[]};}
export function actions(s){return [...ROOMS[s.room].actions,...ROOMS.map((r,i)=>i===s.room?null:[`go${i}`,`Enter ${r.title.toLowerCase()}`]).filter(Boolean),['undo','Undo clay change']];}
// A signed, continuous stretch parameter bridges drag preview and reversible
// clay shapes. Negative = flat, positive = tall. Shape 0 is neutral.
export const MOULD_VALUE=[0,-1,1];
export function mouldValue(shape,dx,dy,stageShortSide){
 const unit=Math.max(42,Math.min(110,stageShortSide*.18));
 // Blend the two signed deformation tendencies continuously instead of
 // switching axes at a hard diagonal. Up stretches; down and either side
 // squash. Squared directional weights preserve cardinal sensitivity.
 const distance=Math.hypot(dx,dy);
 const delta=distance===0?0:(-dy*Math.abs(dy)-dx*dx)/(distance*unit);
 return Math.max(-1,Math.min(1,MOULD_VALUE[shape]+delta));
}
export function mouldShape(v){return v<-.43?1:v>.43?2:0;}
export function dispatch(s,id){
 const mould=/^mould[012]$/.test(id)&&s.room===0;
 if(!mould&&!actions(s).some(([a])=>a===id))return {state:s,effect:null};
 const change=(delta,message,extra={})=>({state:{...s,...delta,history:[...s.history.slice(-31),{shape:s.shape,notes:[...s.notes],angle:s.angle}]},effect:{message,...extra}});
 if(/^go[012]$/.test(id)) {const room=Number(id.at(-1));return {state:{...s,room},effect:{message:`The moon came with you. ${ROOMS[room].hint}`}};}
 if(id==='undo') {if(!s.history.length)return {state:s,effect:{message:'The clay has not changed yet.'}};return {state:{...s,...s.history.at(-1),history:s.history.slice(0,-1)},effect:{message:'The moon remembers its previous form.'}};}
 if(id==='shape'||mould){const shape=mould?Number(id.at(-1)):(s.shape+1)%3;if(shape===s.shape)return {state:s,effect:{message:'The moon keeps its shape.'}};return change({shape},`${SHAPES[shape]}. Dog leans towards your moon.`,{pose:'friend'});}
 if(/^note[012]$/.test(id)){const n=Number(id.at(-1));return change({notes:[...s.notes,n].slice(-3)},`${NOTES[n]} note pressed into the clay.`,{notes:[n],pose:'bell'+n});}
 if(id==='reveal'){return change({angle:(s.angle+1)%6},`The lantern turns. ${NIGHT_ANIMALS[s.shape]} ${NIGHT_VERBS[s.shape]}.`,{notes:s.notes.length?s.notes:[],pose:'wall'});}
 if(id==='friend')return {state:s,effect:{message:[`Dog copies the ${SHAPES[s.shape].toLowerCase()} moon.`,`Monster sings ${s.notes.length?'your moon’s notes':'a little invitation'}.`,`Flower ${NIGHT_VERBS[s.shape]} with ${NIGHT_ANIMALS[s.shape]}.`][s.room],pose:'friend',notes:s.room===0?[]:(s.notes.length?[...s.notes]:[0,1,0])}};
 return {state:s,effect:null};
}
export function describe(s){return `${SHAPES[s.shape]} moon · ${s.notes.length?s.notes.map(n=>NOTES[n]).join(' / '):'No notes yet'}`;}
