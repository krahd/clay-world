import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../',import.meta.url));
for(const name of fs.readdirSync(root+'tests').filter(n=>n.endsWith('.cjs')).sort()) execFileSync(process.execPath,['tests/'+name],{cwd:root,stdio:'inherit'});
