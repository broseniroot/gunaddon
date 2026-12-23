#!/usr/bin/env python3
import argparse,hashlib,json,os,re,zipfile
from pathlib import Path,PurePosixPath
P=Path(__file__).resolve().parents[1]
p=argparse.ArgumentParser()
p.add_argument('out',type=Path)
p.add_argument('--early',action='store_true')
p.add_argument('--no-art',action='store_true')
p.add_argument('--art-dir',choices=('art','art-v2'),default='art')
a=p.parse_args()
assert not a.no_art or a.early
a.out.mkdir(parents=True,exist_ok=True)
def files(*roots):
 d={}
 for root in roots:
  for f in sorted((P/root).rglob('*')):
   rel=f.relative_to(P/root)
   if f.is_symlink():raise ValueError(f'Link in package: {root}/{rel}')
   if not f.is_file() or any(x.startswith('.') or x=='__pycache__' for x in rel.parts):continue
   k=rel.as_posix()
   if rel.suffix in ('.json','.mcmeta'):json.loads(f.read_text(encoding='utf-8'))
   b=f.read_bytes()
   if k in d:raise ValueError(f'Asset collision: {k}')
   d[k]=b
 return d
def dump(dst,d):
 p=dst.with_suffix(dst.suffix+'.tmp')
 with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for k,b in sorted(d.items()):
   n=PurePosixPath(k)
   if n.is_absolute() or '..' in n.parts or '\\' in k:raise ValueError(k)
   z.writestr(zipfile.ZipInfo(k,date_time=(2026,12,22,0,0,0)),b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 with zipfile.ZipFile(p) as z:assert z.testzip() is None
 os.replace(p,dst)
 print(dst.name,len(d),dst.stat().st_size,hashlib.sha256(dst.read_bytes()).hexdigest())
asset=files('game/pack') if a.no_art else files('game/pack',a.art_dir+'/pack')
for k in asset:
 if k!='gunpack.meta.json' and not re.fullmatch(r'(assets|data)/kordon_precision/[a-z0-9/_.-]+',k): raise ValueError(k)
rootp='assets/kordon_precision/'
def refs(d,prefix,ext):
 def ck(r):
  if type(r) is str and r.startswith('kordon_precision:'):
   k=rootp+prefix+r.split(':',1)[1]+ext
   if k not in asset:return k
 return [x for v in d for x in [ck(v)] if x]
missing=[]
for k,b in asset.items():
 if not k.startswith(rootp+'display/') or not k.endswith('.json'):continue
 j=json.loads(b)
 for f,pref,ext in [('model','geo_models/','.json'),('texture','textures/','.png'),('hud','textures/','.png'),('slot','textures/','.png'),('animation','animations/','.animation.json'),('state_machine','scripts/','.lua')]:
  if isinstance(j.get(f),str):missing+=refs([j[f]],pref,ext)
 if isinstance(j.get('sounds'),dict): missing+=refs(j['sounds'].values(),'tacz_sounds/','.ogg')
 for k2 in ('shell','lod'):
  if isinstance(j.get(k2),dict):
   missing+=refs([j[k2].get('model')],'geo_models/','.json')
   missing+=refs([j[k2].get('texture')],'textures/','.png')
for k,b in asset.items():
 if k.startswith(rootp+'animations/') and k.endswith('.json'):
  for v in json.loads(b)['animations'].values():
   for effects in v.get('sound_effects',{}).values():
    for row in (effects if isinstance(effects,list) else [effects]):
     missing+=refs([row.get('effect')],'tacz_sounds/','.ogg')
if missing:
 print('References not present:',len(set(missing)),sorted(set(missing)))
 if not a.early: raise SystemExit(2)
contract=files('game/contracts')
for k in contract:
 if k!='pack.mcmeta' and not re.fullmatch(r'data/kordon_precision/[a-z0-9/_.-]+',k):raise ValueError(k)
dump(a.out/'Kordon-Precision.zip',asset)
dump(a.out/'Kordon-Contracts.zip',contract)
