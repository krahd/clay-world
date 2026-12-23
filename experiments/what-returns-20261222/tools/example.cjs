// Deterministic stereo example, not a recording of browser playback.
const fs=require('node:fs'),M=require('../model.js');const sr=44100,dur=11.5,frames=Math.ceil(sr*dur),L=new Float32Array(frames),R=new Float32Array(frames);
const phrase=[{pitch:50,t:0},{pitch:53,t:.58},{pitch:60,t:1.04},{pitch:57,t:2.05}];
for(const n of [...phrase.map(x=>({...x,side:0})),...M.reply(phrase)]){
 const p=n.side?.78:-.74,theta=(p+1)*Math.PI/4, x=M.sound(n.pitch,n.side,sr),offset=Math.round((n.t+.25)*sr);
 for(let i=0;i<x.length&&offset+i<frames;i++){L[offset+i]+=x[i]*Math.cos(theta)*M.masterGain;R[offset+i]+=x[i]*Math.sin(theta)*M.masterGain;}
}
let peak=0;const b=Buffer.alloc(44+frames*4);b.write('RIFF');b.writeUInt32LE(b.length-8,4);b.write('WAVEfmt ',8);b.writeUInt32LE(16,16);b.writeUInt16LE(1,20);b.writeUInt16LE(2,22);b.writeUInt32LE(sr,24);b.writeUInt32LE(sr*4,28);b.writeUInt16LE(4,32);b.writeUInt16LE(16,34);b.write('data',36);b.writeUInt32LE(frames*4,40);for(let i=0;i<frames;i++){peak=Math.max(peak,Math.abs(L[i]),Math.abs(R[i]));for(const [c,x] of [[0,L[i]],[1,R[i]]])b.writeInt16LE(Math.round(Math.max(-1,Math.min(1,x))*32767),44+4*i+2*c);}if(peak>=1)throw Error('Clipping');fs.writeFileSync(process.argv[2],b);console.log(JSON.stringify({sampleRate:sr,duration:frames/sr,peak,phrase,reply:M.reply(phrase)}));
