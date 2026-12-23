"""Test archive boundaries, composited PNGs, backup/rollback and offline rendered gallery. No running game."""
from art import *
from playwright.sync_api import sync_playwright
import numpy as np,tempfile
H=lambda b:hashlib.sha256(b).hexdigest()
def run(args,ok=0):
 q=subprocess.run([str(x) for x in args],capture_output=True,text=True)
 assert q.returncode==ok,(q.stdout,q.stderr);return (q.stdout or q.stderr).strip()
report={}; orig=ZipFile(A5/'release/Kordon-Precision-Art5-Client.zip').read('payload/tacz/Kordon-Precision.zip')
p9=R/'Kordon-Precision-Art9-Client-Patch.zip';p8=A8/'release/Kordon-Precision-Art8-Client-Patch.zip';p7=A7/'release/Kordon-Precision-Art7-Still-Client-Patch.zip';p6=A6/'release/Kordon-Precision-Art6-Client-Patch.zip'
with tempfile.TemporaryDirectory(dir=W)as dd:
 tmp=Path(dd);prof=tmp/'Тест Art8 чистая копия';t=prof/'tacz';t.mkdir(parents=True);real=t/'Kordon-Precision.zip';real.write_bytes(orig)
 sentinel=prof/'options.txt';sentinel.write_text('unchanged!');other=t/'не этот пак.zip';other.write_bytes(b'untouched')
 for i,z in [(6,p6),(7,p7),(8,p8),(9,p9)]:
  with ZipFile(z)as ff:assert ff.testzip() is None;ff.extractall(tmp/str(i))
 def install(art,*args,ok=0):return run(['sh',tmp/str(art)/'INSTALL.sh','--profile',prof,*args],ok)
 install(6);install(7);bad7=real.read_bytes();install(9,ok=1);assert real.read_bytes()==bad7
 install(8);base=real.read_bytes();inst=[install(9,'--check'),install(9)];final=real.read_bytes()
 with ZipFile(io.BytesIO(base))as old, ZipFile(io.BytesIO(final))as new:
  assert new.testzip() is None
  assert old.namelist()==new.namelist() and len(new.namelist())==211
  changes=[n for n in new.namelist()if old.read(n)!=new.read(n)]; assert set(changes)==set(packdata()[0]); report['entries_total']=211; report['changed_png']=len(changes)
  allowed=np.zeros((1024,1024),bool)
  for x in xs:allowed[2*y:2*y+320,2*x:2*x+320]=True
  for n in changes:
   src=np.asarray(Image.open(io.BytesIO(old.read(n))).convert('RGBA'));after=np.asarray(Image.open(io.BytesIO(new.read(n))).convert('RGBA'));assert np.array_equal(src.repeat(2,axis=0).repeat(2,axis=1)[~allowed],after[~allowed])
   for m,x in enumerate(xs):
    rr=np.array(Image.open(S/f'{names[m]}.png'));assert np.array_equal(after[2*y:2*y+320,2*x:2*x+320],rr);assert (rr[159:161,159:161,3]>0).any()
  # Read actual divisions declared by the installed game pack; guard against assumed or rotated coordinates.
  k='assets/kordon_precision/'
  for m,name in enumerate(names):
   display=json.loads(new.read(k+'display/attachments/horizon24'+(''if m==0 else '_'+name)+'_display.json'))
   geo=json.loads(new.read(k+'geo_models/'+display['model'].split(':',1)[1]+'.json'))['minecraft:geometry'][0]
   div=next(v for v in geo['bones']if v['name']=='division')['cubes'][0]['uv']['south']
   assert div['uv']==[xs[m],y] and div['uv_size']==[160,160]
   im=Image.open(io.BytesIO(new.read(k+'textures/'+display['texture'].split(':',1)[1]+'.png'))).convert('RGBA')
   assert im.crop((2*xs[m],2*y,2*xs[m]+320,2*y+320)).tobytes()==Image.open(S/f'{name}.png').convert('RGBA').tobytes()
 inst += [install(9,'--check'),install(9)];assert real.read_bytes()==final
 inst += [install(9,'--rollback'),install(9,'--rollback')];assert real.read_bytes()==base
 # Unknown archive contents rejected. Don't touch siblings even on errors.
 with ZipFile(real,'a')as u:u.writestr('custom/test.txt','custom')
 unknown=real.read_bytes();install(9,ok=1);assert real.read_bytes()==unknown
 assert sentinel.read_text()=='unchanged!' and other.read_bytes()==b'untouched'
 report.update(installer=inst, rejection='Art7, modified Art8 rejected; options.txt and sibling pack unchanged',roundtrip_exact=True,PNG='5 × 3 slots identical to masters; pixels elsewhere are exact 2x nearest duplicate',game='NOT TESTED',Windows='NOT TESTED')
 source=R/'Polaris-Art9-Design-Source.zip'
 with ZipFile(source)as z:z.extractall(tmp/'source')
 run(['python',tmp/'source'/'render_assets.py'])
 for n in names:assert Image.open(tmp/'source/masters'/f'{n}.png').tobytes()==Image.open(S/f'{n}.png').tobytes()
 print('PASS: pack 211 entries; 5 PNG changed and 206 entries preserved. Install/check/retry/rollback/refusal/UV and standalone sources passed.',flush=True)
 browser='/tmp/p047-browser/chrome-headless-shell-linux64/chrome-headless-shell'
 with sync_playwright()as pw:
  br=pw.chromium.launch(executable_path=browser,headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);vis=[]
  for ww,hh in [(1280,860),(390,844)]:
   pg=br.new_page(viewport={'width':ww,'height':hh});err=[];req=[]
   pg.on('pageerror',lambda x:err.append(str(x)));pg.on('request',lambda x:req.append(x.url));pg.goto((R/'Polaris-Art9-Glass.html').as_uri())
   for i in range(3):
    pg.locator('#mode button').nth(i).click()
    for v in ['day','night','raw']:
     pg.locator('#'+v).click();pg.wait_for_function('["a","b"].every(id=>{let e=document.getElementById(id);return e.complete && e.naturalWidth>0})')
     assert pg.evaluate('document.querySelector("#a").src!==document.querySelector("#b").src'); assert pg.locator('#label').text_content()==f'Art9 · {md[i]}'
    pg.locator('#raw').click()
   pg.locator('#mode button').nth(0).click();pg.locator('#day').click();pg.screenshot(path=str(W/f'gallery-{ww}.png'))
   assert pg.locator("header").text_content().endswith("ART9")
   assert not err and not any(u.startswith(('https:', 'http:'))for u in req) and pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
   vis.append(f'{ww}×{hh}: 3 modes / day, night, native / offline');pg.close()
  br.close()
 report['gallery']=vis
print('PASS: Chromium on desktop and phone-size viewport. No remote requests, layout overflow or JS errors.',flush=True)
(W/'checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
(R/'Polaris-Art9-SHA256.txt').write_text(''.join(H(x.read_bytes())+'  '+x.name+'\n'for x in sorted(R.iterdir()) if x.is_file() and x.suffix!='.txt'))
