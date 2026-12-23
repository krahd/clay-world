const FRAME_COUNT=144, DURATION=68, FIRST_HOLD=4, LAST_ARRIVAL=58;
function frameAt(seconds){
 if(!Number.isFinite(seconds))throw new TypeError('finite time required');
 const u=Math.max(0,Math.min(1,(seconds-FIRST_HOLD)/(LAST_ARRIVAL-FIRST_HOLD)));
 return Math.min(FRAME_COUNT-1,Math.floor((FRAME_COUNT-1)*Math.pow(u,2.2)+1e-10));
}
function frameTime(i){
 if(!Number.isInteger(i)||i<0||i>=FRAME_COUNT)throw new RangeError('frame');
 return i===0?0:FIRST_HOLD+(LAST_ARRIVAL-FIRST_HOLD)*Math.pow(i/(FRAME_COUNT-1),1/2.2);
}
if(typeof module!=='undefined')module.exports={FRAME_COUNT,DURATION,FIRST_HOLD,LAST_ARRIVAL,frameAt,frameTime};
// Independent semantic model of the rendered events. No physical simulation claim.
function inscriptionEvent(frame){
 if(!Number.isInteger(frame)||frame<0||frame>=144)throw new RangeError('frame');
 if(frame===0)return {kind:'blank',site:null};
 const i=frame<=7?frame-1:7+Math.floor((frame-8)/2);
 return {kind:frame>=8&&frame%2===0?'erase':'write',site:[3,4,2,5,1,6,0][i%7]};
}
if(typeof module!=='undefined')module.exports.inscriptionEvent=inscriptionEvent;
