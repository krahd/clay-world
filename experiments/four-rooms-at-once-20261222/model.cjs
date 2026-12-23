function sceneAt(t,score){return Math.max(0,Math.min(score.rooms[0].lines.length-1,Math.floor(t/score.secondsPerScene)));}
function lineAt(t,room,score){return score.rooms[room].lines[sceneAt(t,score)];}
function duration(score){return score.secondsPerScene*score.rooms[0].lines.length;}
function objectState(s){return {table:s<2,'table-trace':s>=2,box:s<4,chairs:s<3,form:s<7};}
if(typeof module!=='undefined')module.exports={sceneAt,lineAt,duration,objectState};
