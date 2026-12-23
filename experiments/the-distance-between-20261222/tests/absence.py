from pathlib import Path
from playwright.sync_api import sync_playwright
import json,sys
html=Path(sys.argv[1]).read_text().replace('</script>','\nwindow.advance=(n)=>{step(n);draw();};\n</script>',1)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',chromium_sandbox=True);c=b.new_context(viewport={'width':1100,'height':850},offline=True,reduced_motion='reduce');pg=c.new_page();pg.set_content(html);pg.wait_for_function('typeof window.advance==="function"');pg.evaluate('window.advance(1800)');h=pg.locator('#surface');r=h.bounding_box();pg.screenshot(path=Path(sys.argv[2])/'idle-final-unfocused.png');
 # Select a visible shadow pixel from the actual transparent software canvas,
 # and a clay pixel at the same height. No hard-coded screen position.
 points=pg.evaluate('''()=>{const c=document.querySelector('#flat'),a=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let shade=null,clay=null;for(let y=180;y<340;y++)for(let x=230;x<480;x++){let k=(y*c.width+x)*4;if(!shade&&x>350&&a[k+3]===165&&a[k]===37)shade=[x/c.width,y/c.height];if(!clay&&x<290&&a[k+3]===255&&a[k]>100)clay=[x/c.width,y/c.height];}return {shade,clay};}''');assert points['shade'] and points['clay'];
 def click(q):pg.mouse.click(r['x']+r['width']*q[0],r['y']+r['height']*q[1]);return int(h.get_attribute('data-marks'))
 before=int(h.get_attribute('data-marks'));shadow=click(points['shade']);clay=click(points['clay']);assert shadow==before and clay>shadow;print(json.dumps({'shadowOnlyTapRejected':True,'materialTapAccepted':True,'points':points}));b.close()
