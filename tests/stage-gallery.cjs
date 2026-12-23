// Exercise the Python gallery staging regression in the existing qualification suite.
const {execFileSync}=require('node:child_process');
const path=require('node:path');
execFileSync('python', [path.join(__dirname,'../tools/test_stage_gallery.py')], {stdio:'inherit'});
