#!/usr/bin/env python3
"""Summarize only abstract in-game balancing fields from the installed packs; no upstream files are reproduced."""
import json,zipfile,re,sys,pathlib
p=pathlib.Path(sys.argv[1]);out=[]
def clean(b):
 return json.loads(re.sub(r',\s*([}\]])',r'\1',re.sub(r'//[^\r\n]*|/\*.*?\*/','',b.decode('utf-8-sig'),flags=re.S)))
def run(ns,paths,read):
 for n in paths:
  if not re.search(r'data/[^/]+/index/guns/[^/]+\.json$',n):continue
  try:
   i=clean(read(n));typ=i['type']
   if typ not in ['sniper','marksman','sniper_rifle','dmr']:continue
   did=i['data'].split(':'); m=f'data/{did[0]}/data/guns/{did[1]}.json';d=clean(read(m));bu=d['bullet']
   out.append(dict(source=ns,id=n.split('/')[1]+':'+n.split('/')[-1][:-5],type=typ,magazine=d.get('ammo_amount'),game_damage=bu.get('damage'),aim_seconds=d.get('aim_time'),cycle=d.get('bolt_action_time'),empty_reload=d.get('reload',{}).get('cooldown',{}).get('empty'),projectile_speed_game=bu.get('speed')))
  except (ValueError,KeyError,IndexError,TypeError,FileNotFoundError):continue
for folder in p.iterdir():
 if folder.is_dir():
  paths=[str(x.relative_to(folder)) for x in folder.glob('data/*/index/guns/*.json')];run(folder.name,paths,lambda n:(folder/n).read_bytes())
 if folder.suffix=='.zip':
  with zipfile.ZipFile(folder) as z:run(folder.name,z.namelist(),z.read)
print(json.dumps(out,ensure_ascii=False,indent=2))
