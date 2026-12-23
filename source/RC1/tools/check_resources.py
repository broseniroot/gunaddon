#!/usr/bin/env python3
from pathlib import Path
import argparse,zipfile,json,re,io,collections
from PIL import Image
R=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('zip',nargs='?',type=Path);a=p.parse_args()
assets={};errors=[];warn=[]
def err(x):errors.append(x)
if a.zip:
 with zipfile.ZipFile(a.zip) as z:
  if z.testzip():err('CRC error')
  for k in z.namelist():
   if k in assets:err('Duplicate '+k)
   assets[k]=z.read(k)
else:
 for root in (R/'engine/pack',R/'art/pack',R/'audio/pack',R/'datapack/gun-recipes'):
  for f in root.rglob('*'):
   if f.is_file():
    k=f.relative_to(root).as_posix()
    if k in assets and assets[k]!=f.read_bytes() and 'recipes/' not in k:err('Conflicting resource '+k)
    assets[k]=f.read_bytes()
root='assets/kordon_precision/'
data='data/kordon_precision/'
def ref(v,prefix,ext):
 if isinstance(v,str) and v.startswith('kordon_precision:'):
  k=root+prefix+v.split(':',1)[1]+ext
  if k not in assets:err('Missing '+k)
def datref(v,prefix):
 if isinstance(v,str) and v.startswith('kordon_precision:'):
  k=data+prefix+v.split(':',1)[1]+'.json'
  if k not in assets:err('Missing '+k)
seen=set();geos={};jcount=0;piccount=0;events=0
for k,b in assets.items():
 if not (k=='gunpack.meta.json' or re.fullmatch(r'(assets|data)/kordon_precision/[a-z0-9/_.-]+',k)):err('Unexpected path '+k)
 if k.lower() in seen:err('Case-fold duplicate '+k)
 seen.add(k.lower())
 if k.endswith(('.json','.mcmeta')):
  try:j=json.loads(b);jcount+=1
  except Exception as ex:err('JSON '+k+': '+str(ex));continue
  if k.startswith(root+'display/'):
   for f,prefix,ext in [('model','geo_models/','.json'),('texture','textures/','.png'),('hud','textures/','.png'),('slot','textures/','.png'),('animation','animations/','.animation.json'),('state_machine','scripts/','.lua')]:ref(j.get(f),prefix,ext)
   if isinstance(j.get('sounds'),dict):
    for s in j['sounds'].values():ref(s,'tacz_sounds/','.ogg')
   for f in ('shell','lod'):
    if isinstance(j.get(f),dict):
     ref(j[f].get('model'),'geo_models/','.json');ref(j[f].get('texture'),'textures/','.png')
  if k.startswith(data+'index/'):
   seg=k.split('/')[3]
   datref(j.get('data'),f'data/{seg}/')
   ref(j.get('display'),f'display/{seg}/','.json')
  if k.startswith(root+'geo_models/'):
   for mesh in j.get('minecraft:geometry',[]):
    bones=mesh.get('bones',[])
    ids=[x['name'] for x in bones]
    if len(set(ids))!=len(ids):err('Duplicate bone '+k)
    for x in bones:
     if 'parent' in x and x['parent'] not in ids:err('Missing parent '+k+' '+x['parent'])
    geos[k]=set(ids)
  if k.startswith(root+'animations/') and 'animations' in j:
   for name,clip in j['animations'].items():
    for eff in clip.get('sound_effects',{}).values():
     for row in (eff if isinstance(eff,list) else [eff]):
      ref(row.get('effect'),'tacz_sounds/','.ogg');events+=1
 if k.endswith('.png'):
  try:
   im=Image.open(io.BytesIO(b));im.verify();piccount+=1
  except Exception as ex:err('PNG '+k+': '+str(ex))
print(json.dumps({'resources':len(assets),'json':jcount,'png':piccount,'geometry':len(geos),'sound_events':events,'errors':list(dict.fromkeys(errors)),'warnings':warn},ensure_ascii=False,indent=2))
raise SystemExit(bool(errors))
