// Run the original model tests under the gallery's MJS test contract.
import {execFileSync} from 'node:child_process';
import fs from 'node:fs';
import {fileURLToPath} from 'node:url';
const root=fileURLToPath(new URL('../',import.meta.url));
for(const name of fs.readdirSync(root).filter(n=>/^test-.*\.cjs$/.test(n)).sort()) execFileSync(process.execPath,[name],{cwd:root,stdio:'inherit'});
