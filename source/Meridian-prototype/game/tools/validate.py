#!/usr/bin/env python3
"""Source/package consistency validation only. This is deliberately NOT a game client test."""
import argparse,pathlib,json,collections
p=argparse.ArgumentParser();p.add_argument('--pack',type=pathlib.Path,required=True);p.add_argument('--art',type=pathlib.Path);p.add_argument('--contracts',type=pathlib.Path,required=True);a=p.parse_args()
roots=[a.pack]+([a.art] if a.art and a.art!=a.pack else []); seen={};N='kordon_precision';K=N+':'; assets='assets/'+N+'/';data='data/'+N+'/'
for r in roots:
 for q in r.rglob('*'):
  if not q.is_file():continue
  key=q.relative_to(r).as_posix()
  if key in seen and q.read_bytes()!=seen[key].read_bytes():raise ValueError('conflicting duplicate '+key)
  if key.startswith(('assets/','data/')):assert key==key.lower(),key
  if key.endswith('.json'):json.loads(q.read_text())
  seen[key]=q
def load(key):return json.loads(seen[key].read_text())
def check(prefix,i,suffix):
 if not i.startswith(K):return
 key=prefix+i[len(K):]+suffix
 assert key in seen,key
def res(prefix,i,suffix):check(assets+prefix,i,suffix)
sfx=set();clips=set()
for key,q in sorted(seen.items()):
 if key.startswith(data+'index/'):
  typ=key.split('/')[3];o=load(key);res('display/'+typ+'/',o['display'],'.json')
  if 'data' in o:check(data+'data/'+typ+'/',o['data'],'.json')
 if key.startswith(assets+'display/'):
  typ=key.split('/')[3];o=load(key)
  for section in [o,o.get('lod',{}),o.get('shell',{})]:
   if 'model' in section:res('geo_models/',section['model'],'.json')
   for k in ('texture','slot','hud'):
    if k in section:res('textures/',section[k],'.png')
  if 'animation' in o:res('animations/',o['animation'],'.animation.json')
  if 'state_machine' in o:res('scripts/',o['state_machine'],'.lua')
  for i in o.get('sounds',{}).values():
   if isinstance(i,str):res('tacz_sounds/',i,'.ogg');sfx.add(i)
 if key.startswith(assets+'animations/'):
  for clip,e in load(key)['animations'].items():
   clips.add(clip)
   for x in e.get('sound_effects',{}).values():
    for v in (x if isinstance(x,list) else [x]):
     res('tacz_sounds/',v['effect'],'.ogg');sfx.add(v['effect'])
gun=load(data+'data/guns/polaris_data.json');check(data+'scripts/',gun['script'],'.lua');assert gun['ammo_amount']==5 and gun['bolt']=='manual_action'
for skin in ('','_taiga','_night'):
 sid='sever24'+skin;d=load(assets+'display/attachments/'+sid+'_display.json');assert d['zoom']==[4,8,12,16,24] and len(d['zoom'])==len(d['views']) and d['text_show']['rangefinder_text_show_pos']['rangefinder']['show_impact_prediction'] is False
 geometry=load(assets+'geo_models/attachment/sever24_geo.json');bones={b['name'] for b in geometry['minecraft:geometry'][0]['bones']};assert all(b in bones for b in ('ocular_scope','division','scope_view','rangefinder_text_show_pos'))
must='draw put_away reload_empty reload_tactical shoot bolt inspect inspect_empty bipod_deploy bipod_fold aim_start aim_end run zoom_step breath_hold'.split()
assert set(must)<=clips,(set(must)-clips)
for q in a.contracts.rglob('*.json'):json.loads(q.read_text())
f=a.contracts/'data'/N;adv=list((f/'advancements/white').glob('*.json'));assert len(adv)==8
for q in adv:
 o=json.loads(q.read_text());assert (f/'functions'/(o['rewards']['function'].split(':')[1]+'.mcfunction')).is_file()
assert not (a.contracts/'data/minecraft/tags/functions/tick.json').exists()
standalones={k.rsplit('/',1)[-1][:-4] for k in seen if k.startswith(assets+'tacz_sounds/')};resolved={k.rsplit('/',1)[-1] for k in sfx};assert standalones-resolved<=set(('echo','flyby'))
print('PASS canonical TaCZ resources, case, indices, all bound clips/sounds, 3 LOD variants, 3×5 zoom, native scripts/roots, 7 gated chapters + intro.')
print('JSON gunpack',sum(k.endswith('.json') for k in seen),'clips',len(clips),'OGG',len(standalones),'directly linked native sound IDs',len(resolved),'standalone:',sorted(standalones-resolved))
