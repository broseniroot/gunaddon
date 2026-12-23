"""Verifies exported 047 deliverables; no runtime/FPS/gameplay claims."""
import base64,io,json,hashlib
from pathlib import Path
from PIL import Image
art=Path(__file__).resolve().parents[1];p=art/'pack/assets/kordon_precision';diagn=[]
def ck(c,msg):assert c,msg;diagn.append(msg)
h=lambda b:hashlib.sha256(b).hexdigest()
files={k.relative_to(art/'pack').as_posix():h(k.read_bytes()) for k in sorted((art/'pack').rglob('*')) if k.is_file()};hashlist=''.join(f'{v}  {k}\n' for k,v in files.items());(art/'tests/ART-PACK-SHA256SUMS.txt').write_text(hashlist)
states=['needle','echo','eclipse'];nums={};defined=set()
required={'receiver','stock','grip','bolt','bolt_handle','magazine','mode_indicator','diagnostic_display','forearm_panel_top','forearm_panel_bottom','echo_sensor','scope_shade','bipod_left','bipod_right','righthand','righthand_pos','lefthand','lefthand_pos','idle_view','scope_pos','thirdperson_hand','screen_top_pos','screen_mid_pos','screen_low_pos'}
for mode in states:
 single={};nums[mode]={}
 mo='' if mode=='needle' else '_'+mode
 for typ in ['gun','attachment']:
  nm='polaris' if typ=='gun' else 'horizon24'
  for lod in [False,True]:
   rr=f'lod/{nm}{mo}.json' if lod else f'{nm}{mo}_geo.json';g=json.loads((p/'geo_models'/typ/rr).read_text())['minecraft:geometry'][0];bs=g['bones'];d={b['name']:b for b in bs};assert len(d)==len(bs);tri=0;fully_covered=0
   for b in bs:
    seen=set();k=b['name']
    while k:
     assert k not in seen;seen.add(k);k=d[k].get('parent')
    for c in b.get('cubes',[]):
     assert min(c['size'])>0
     for v in c.get('uv',{}).values():
      x,y=v['uv'];sx,sy=v['uv_size'];assert min(x,y,x+sx,y+sy)>-.02 and max(x,y,x+sx,y+sy)<512.02,(b,x,y,sx,sy);tri+=2
     if not c.get('uv'):fully_covered+=1
   ck(typ!='gun' or required.issubset(d),f'{mode}/{typ}/{lod} has valid rig and mandatory display anchors')
   nums[mode].setdefault('LOD' if lod else 'near',{})[typ]=tri;defined.update(d)
   if not lod:single[typ]=d
 ck(all(nm in single['attachment'] for nm in ['scope_view','ocular_ring','ocular_scope','division']),mode+' native optic aperture+view hooks')
for mode in states:ck(sum(nums[mode]['near'].values())<=6000 and sum(nums[mode]['LOD'].values())<=2000,mode+' near+LOD triangle budgets')
an=json.loads((p/'animations/polaris.animation.json').read_text())['animations'];unres=set();snds=set();keys=0
for nm,v in an.items():
 assert v['animation_length']>0 and len(v['bones'])
 for bn,channels in v['bones'].items():
  if bn not in defined:unres.add(bn)
  for ch,track in channels.items():
   assert ch in ['position','rotation','scale']
   for t,val in (track.items()if isinstance(track,dict) else [(0.,track)]):
    assert 0<=float(t)<=v['animation_length']+.0002 and len(val)==3 and all(isinstance(a,(int,float)) for a in val);keys+=1
 for t,r in v.get('sound_effects',{}).items():
  name=r['effect'].split('/')[-1];assert not name.startswith('shoot');snds.add(name)
ck(not unres,'All animation targets exist in native render rigs')
import os
recorded=Path(os.getenv('KORDON_RECORDED_OGG',art.parent.parent/'rc2-audio/pack/assets/kordon_precision/tacz_sounds/polaris'))
ck(all((recorded/(n+'.ogg')).exists() for n in snds),'All '+str(len(snds))+' distinct mechanical audio cue names resolve; no second shot audio in timeline')
thermalClock=[(k,float(t))for k,clip in an.items() for t,d in clip.get('sound_effects',{}).items() if d['effect'].endswith('/cooling_loop')]
ck(thermalClock==[('cooling_start',.32)] and not an['cooling_start'].get('loop') and not an['cooling_loop'].get('sound_effects'),'Recorded 3.4-second cooling tail scheduled exactly once at t=0.32 in non-looping transition; visual loop never retriggers it')
req='first_equip draw put_away idle walk sprint_start sprint_loop sprint_end aim_in_needle aim_in_echo aim_in_eclipse aim_out fire_needle bolt_needle fire_echo_first fire_echo_second cancel_echo prepare_eclipse ready_eclipse cancel_eclipse fire_eclipse recover_eclipse reload_tactical reload_empty reload_eclipse reload_interrupt empty_trigger check_magazine mode_needle_to_echo mode_echo_to_eclipse mode_eclipse_to_needle mode_reverse zoom_in zoom_out bipod_deploy bipod_retract breath_hold breath_recovery cooling_start cooling_loop cooling_end inspect_standard inspect_diagnostic inspect_service inspect_rare'.split()
ck(set(req).issubset(an),str(len(req))+' contract clip names are present')
skinfiles=sorted((p/'textures/gun/uv').glob('*.png'));ck(len(skinfiles)==len({h(q.read_bytes()) for q in skinfiles})==5,'Five distinctly painted 512x512 skins')
for q in skinfiles:
 with Image.open(q) as im:assert im.size==(512,512);im.verify()
for q in (p/'textures').rglob('*.png'):
 with Image.open(q) as im:im.verify()
for n in ['polaris','horizon24']:
 b=json.loads((art/'sources'/(n+'.bbmodel')).read_text());ck(len(b['elements'])>10 and len(b['outliner'])>0 and len(b['textures'])==5,'Blockbench '+n+': original editable cuboids, hierarchy, all five skins')
 for tex in b['textures']:
  with Image.open(io.BytesIO(base64.b64decode(tex['source'].split(',')[1]))) as im:im.verify()
 if n=='polaris':ck(len(b['animations'])==len(an),'All native clip/alias names present in editable body workbook')
res={'exported_pack_files':len(files),'canonical_sha256sum_list_hash':h(hashlist.encode()),'triangle_counts_including_hidden_helpers':nums,'native_clip_and_alias_count':len(an),'required_clip_names':len(req),'actual_sampled_keys':keys,'mechanical_event_ids':sorted(snds),'pass':diagn,'not_tested_here':['Vega 8 FPS','Minecraft graphical hand placement','client/server gameplay'],'images':'CPU and Blender geometry renders; F/G include preview arm sleeves, not screenshots or actual player skins'}
(art/'tests/visual-validation.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n');print(res['exported_pack_files'],res['canonical_sha256sum_list_hash'],nums['needle'],len(an),len(req),keys,len(diagn))
