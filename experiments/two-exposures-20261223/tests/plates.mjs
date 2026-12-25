import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const hashes={first:'def7322d917b5e86c668b257fc6183196e79885e23628ebcb21eb49b3fcbb5f6',second:'18139ef95afeed2f03e0eb8eda903b1ff978ab5ffa5bc1d40c92a39646be0042'};
for (const [name,expected] of Object.entries(hashes)){
  const bytes=readFileSync(new URL(`../plates/${name}.png`,import.meta.url));
  assert.equal(createHash('sha256').update(bytes).digest('hex'),expected);
  assert.equal(bytes.subarray(0,8).toString('hex'),'89504e470d0a1a0a');
  assert.equal(bytes.readUInt32BE(16),960);assert.equal(bytes.readUInt32BE(20),720);
}
console.log('exact plate hashes and dimensions passed');
