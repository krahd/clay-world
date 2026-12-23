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
