const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path');
const p=path.resolve(__dirname,'..');const s=JSON.parse(fs.readFileSync(path.join(p,'score.json'),'utf8'));
assert.equal(s.plates.length,4);assert.equal(new Set(s.plates.map(x=>x.file)).size,4);
for(const [i,x] of s.plates.entries()){assert.match(x.file,new RegExp(`^0${i+1}-[a-z]+\\.jpg$`));assert(x.alt.length>20&&x.text.length>50);const b=fs.readFileSync(path.join(p,'assets',x.file));assert.equal(b.readUInt16BE(0),0xffd8);assert.equal(b.readUInt16BE(b.length-2),0xffd9)}
console.log('Four unique ordered plates, captions, alt text and JPEG boundaries passed');
