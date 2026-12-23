"""Real local Chromium WebGL smoke against exact offline standalone file; not a Minecraft client or Vega benchmark."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,hashlib,sys,os
r=Path(__file__).resolve().parents[1];p=r/'previews/Polaris-047-3D.html'
with sync_playwright() as a:
 b=a.chromium.launch(executable_path=os.getenv('CHROME_BIN','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-webgl','--enable-unsafe-swiftshader'])
 out={'viewer_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'renderer':'Chromium headless / ANGLE SwiftShader','browser_version':b.version,'network_allowed':False,'viewport_states':[]}
 for width,height in [(1280,800),(390,780)]:
  tab=b.new_page(viewport={'width':width,'height':height},device_scale_factor=1);log=[];req=[];tab.on('pageerror',lambda e:log.append(str(e)));tab.route('http'+'**',lambda route:(req.append(route.request.url),route.abort()))
  nets=[];tab.on('request',lambda q:nets.append(q.url) if q.url.startswith(('http://','https://')) else None);tab.goto(p.as_uri());tab.wait_for_function("document.querySelector('canvas').dataset.drawn==='0/0'");tests=0;pix=[];states=[]
  for i in range(3):
   tab.locator('#modes button').nth(i).click()
   for j in range(5):
    tab.locator('#skins button').nth(j).click();tab.wait_for_function(f"document.querySelector('canvas').dataset.drawn==='{i}/{j}'");tests+=1
    pix.append(hashlib.sha256(tab.locator('canvas').screenshot()).hexdigest());states.append({'mode_index':i,'skin_index':j,'current_canvas_sha256':pix[-1],'status':'PASS'})
  tab.locator('#modes button').nth(1).click();tab.locator('#skins button').nth(0).click();tab.locator('#views button').get_by_text('Датчик сзади').count()
  tab.locator('#views button').nth(4).click();tab.wait_for_function("document.querySelector('canvas').dataset.drawn==='1/0'");tab.locator('canvas').screenshot(path=str(r/'tests'/f'echo-rear-{width}.png'))
  tab.locator('#views button').nth(3).click();tab.locator('#views button').nth(0).click();tab.locator('#modes button').nth(0).click();tab.locator('#skins button').nth(0).click();tab.locator('#cv').focus();tab.keyboard.press('ArrowRight');tab.keyboard.press('+')
  tab.screenshot(path=str(r/'tests'/f'viewer-{width}.png'));out['viewport_states'].append({'viewport':[width,height],'mode_skin_requests':tests,'distinct_canvas_images':len(set(pix))if pix else None,'external_requests':len(req),'requested_http_s':len(nets),'errors':log,'combinations':states,'document_width':tab.evaluate('document.documentElement.scrollWidth')});assert tests==15 and len(req)==0 and len(nets)==0 and not log;assert not pix or len(set(pix))==15;assert tab.evaluate('document.documentElement.scrollWidth')==width;tab.close()
 b.close()
(r/'tests/viewer-result.json').write_text(json.dumps(out,indent=2));print(json.dumps(out))
