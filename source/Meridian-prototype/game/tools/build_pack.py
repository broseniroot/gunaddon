#!/usr/bin/env python3
"""Build original Minecraft game definitions, not upstream art. Python 3.8+; no network."""
import json,pathlib,sys
R=pathlib.Path(__file__).resolve().parents[1];P=R/'pack'; N='kordon_precision'; K=N+':'
def obj(path,data):
 p=P/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def data(path,o):obj('data/'+N+'/'+path+'.json',o)
def asset(path,o):obj('assets/'+N+'/'+path+'.json',o)
def localized(name):return 'kordon_precision.'+name
def kv(times):return [{'time':k,'value':v} for k,v in times]
admin=json.loads((R/'config/balance.json').read_text(encoding='utf-8'))
v=admin['values']; obj('gunpack.meta.json',{'namespace':N})
data('index/guns/polaris',{'name':localized('polaris.name'),'tooltip':localized('polaris.desc'),'display':K+'polaris_display','data':K+'polaris_data','type':'sniper','sort':64})
data('index/ammo/aurora_cell',{'name':localized('aurora_cell.name'),'display':K+'aurora_cell_display','stack_size':24,'sort':64})
# Original abstract collector's token graphics for ammunition; these are purely game assets.
asset('display/ammo/aurora_cell_display',{'model':K+'ammo/aurora_cell','texture':K+'ammo/aurora_cell','slot':K+'ammo/aurora_cell_slot','tracer_color':'#e8b975','shell':{'model':K+'ammo/aurora_shell','texture':K+'ammo/aurora_cell'},'hit_block_particle_count':2})
for skin,suffix,tex in [('graphite','','polaris'),('taiga','_taiga','polaris_taiga'),('night','_night','polaris_night')]:
 sounds={key:K+'polaris/'+key for key in ['shoot','shoot_3p','silence','silence_3p','dry_fire']}
 sounds['dry_fire']=K+'polaris/empty'
 asset('display/guns/polaris'+suffix+'_display',{
  'model':K+'gun/polaris_geo','texture':K+'gun/uv/'+tex,'hud':K+'gun/hud/polaris','slot':K+'gun/slot/polaris','animation':K+'polaris','state_machine':K+'polaris_pose',
  'state_machine_param':{'bolt_shell_ejecting_time':0.45,'kp_animate_bipod':v['bipod_visual']},'use_default_animation':'rifle','ads_preset':'tacz:renew','model_fov':62,'zoom_model_fov':39,'iron_zoom':1.25,
  'sounds':sounds,'shell':{'initial_velocity':[2.0,1.7,-1.0],'random_velocity':[0.4,0.3,0.3],'acceleration':[0,-15,0],'angular_velocity':[85,140,45],'living_time':0.65},
  'transform':{'scale':{'thirdperson':[0.65]*3,'ground':[0.58]*3,'fixed':[0.8]*3}}})
data('data/guns/polaris_data',{
 'ammo':K+'aurora_cell','allow_ammo_unload':True,'ammo_amount':v['magazine'],'bolt':'manual_action','rpm':92,'bolt_action_time':v['bolt_seconds'],
 'bullet':{'life':v['life_seconds'],'bullet_amount':1,'damage':v['near_damage'],'speed':v['speed'],'gravity':v['gravity'],'friction':v['drag'],'knockback':0.14,'pierce':0,'ignite':False,'tracer_count_interval':0,
 'extra_damage':{'armor_ignore':v['armor_bypass'],'head_shot_multiplier':1.4,'damage_adjust':[{'distance':d,'damage':dam} for d,dam in v['distance_damage']]}},
 'fire_mode':['semi'],'reload':{'type':'magazine','feed':{'empty':3.20,'tactical':2.30},'cooldown':{'empty':4.0,'tactical':3.0}},
 'draw_time':0.85,'put_away_time':0.55,'aim_time':v['ads_seconds'],'sprint_time':0.40,'weight':9.0,'can_slide':False,
 'movement_speed':{'base':-0.055,'aim':-0.57,'reload':-0.23},'crawl_recoil_multiplier':0.42,'inaccuracy':{'stand':3.9,'move':7.2,'sneak':2.2,'lie':1.05,'aim':0.10},'melee':{'distance':0.72,'cooldown':1.15,'default':{'animation_type':'melee_stock','distance':0,'prep':0.14,'range_angle':19,'damage':1.5,'knockback':0.15}},
 'recoil':{'pitch':kv([(0,[3.0,3.4]),(.06,[2.2,2.6]),(.16,[1.0,1.4]),(.30,[-.3,-.15]),(.57,[0,0])]),'yaw':kv([(0,[-.36,.40]),(.11,[-.22,.25]),(.4,[0,0])])},
 'allow_attachment_types':['scope','muzzle'],'builtin_attachments':{'scope':{'attachments':[K+'sever24'],'default_attached':K+'sever24','display_attachment':K+'sever24','show_icon':True}}})
data('tacz_tags/attachments/allow_attachments/polaris',[K+'sever24','#tacz:muzzle'])
data('index/attachments/sever24',{'name':localized('sever24.name'),'tooltip':localized('sever24.desc'),'display':K+'sever24_display','data':K+'sever24_data','type':'scope','sort':64})
data('data/attachments/sever24_data',{'weight':0.65,'ads':{'addend':0.075},'aim_inaccuracy':{'multiplier':0.86}})
disp={'slot':K+'attachment/slot/sever24','model':K+'attachment/sever24_geo','texture':K+'attachment/uv/sever24','zoom':v['zoom'],'views':[1]*len(v['zoom']),'views_fov':[36,30,24,21,18],'scope':True,'idle_scope_height_adjust':0.85,'sounds':{'install':K+'polaris/zoom','uninstall':K+'polaris/zoom'}}
if v['range_display']:disp['text_show']={'rangefinder_text_show_pos':{'scale':0.078,'align':'center','color':'#dfbd94','light':12,'shadow':False,'text':'%rangefinder% B','rangefinder':{'max_distance':v['range_limit_blocks'],'refresh_tick':6,'show_impact_prediction':False}}}
asset('display/attachments/sever24_display',disp)
def recipe(kind,id,inputs,rez,count):
 data('recipes/'+kind+'/'+id,{'type':'tacz:gun_smith_table_crafting','materials':[{'item':{'item':x},'count':n} for x,n in inputs],'result':{'type':rez,'id':K+id,'count':count}})
recipe('ammo','aurora_cell',[('minecraft:copper_ingot',5),('minecraft:lapis_lazuli',2),('minecraft:amethyst_shard',2),('minecraft:redstone',1)],'ammo',6)
recipe('attachment','sever24',[('minecraft:spyglass',1),('minecraft:amethyst_shard',8),('minecraft:quartz',6),('minecraft:iron_ingot',8)],'attachment',1)
for lang,pairs in {'ru_ru':('КСВ-12 «Полярис»','Экспедиционная серия. Штатный «Север-24»; пять ячеек «Аврора».','Ячейка «Аврора»','Север-24','Пять оптических ступеней. Дальность отображается в блоках.'),'en_us':('KSV-12 Polaris','Expedition series. Bundled North-24 optic; five Aurora cells.','Aurora cell','North-24','Five optical steps. Readout uses game blocks.')}.items():
 asset('lang/'+lang,{localized(k):val for k,val in zip(['polaris.name','polaris.desc','aurora_cell.name','sever24.name','sever24.desc'],pairs)})
# The rare, personal non-craftable certificate drops once in the White Trail. It is consumed when crafting.
data('recipes/gun/polaris',{'type':'tacz:gun_smith_table_crafting','materials':[{'item':{'type':'forge:partial_nbt','item':'minecraft:paper','nbt':'{kp_certificate:1b}'},'count':1},{'item':{'item':'minecraft:netherite_ingot'},'count':1},{'item':{'item':'minecraft:diamond'},'count':4},{'item':{'item':'minecraft:amethyst_shard'},'count':12}],'result':{'type':'gun','id':K+'polaris','attachments':{'scope':K+'sever24'}}})
# Additional finishes are real native attachment definitions using the same geometry/zoom/actions.
import copy
sights=[K+'sever24',K+'sever24_taiga',K+'sever24_night']
for theme in ['taiga','night']:
 id='sever24_'+theme
 data('index/attachments/'+id,{'name':localized('sever24.name'),'tooltip':localized('sever24.desc'),'display':K+id+'_display','data':K+'sever24_data','type':'scope','hidden':True,'sort':64})
 alt=copy.deepcopy(disp);alt['texture']=K+'attachment/uv/'+id
 asset('display/attachments/'+id+'_display',alt)
file=P/'data'/N/'data/guns/polaris_data.json';gun=json.loads(file.read_text());gun['builtin_attachments']['scope']['attachments']=sights;data('data/guns/polaris_data',gun);data('tacz_tags/attachments/allow_attachments/polaris',sights+['#tacz:muzzle'])
# Native TaCZ LOD: third-person and dropped item, shared UV (no extra texture allocation).
for name in ['polaris','polaris_taiga','polaris_night']:
 path='display/guns/'+name+'_display';f=P/'assets'/N/(path+'.json');rec=json.loads(f.read_text());rec['lod']={'model':K+'gun/lod/polaris','texture':rec['texture']};asset(path,rec)
for name in ['sever24','sever24_taiga','sever24_night']:
 path='display/attachments/'+name+'_display';f=P/'assets'/N/(path+'.json');rec=json.loads(f.read_text());rec['lod']={'model':K+'attachment/lod/sever24','texture':rec['texture']};asset(path,rec)
# Isolated cycle-clock normalization for the live TaCZ+Extras pair: no mixins or other gun IDs.
path='data/guns/polaris_data';f=P/'data'/N/(path+'.json');g=json.loads(f.read_text());g['script']=K+'polaris_cycle';g['script_param']={'kp_cycle_ms':round(v['bolt_seconds']*1000)};data(path,g)
# Allow independent RC balancing without recompiling the companion or editing another gun.
f=P/'data'/N/'data/guns/polaris_data.json';g=json.loads(f.read_text());g.update(v['gameplay'])
for k,value in v['projectile'].items():
 if k=='head_shot_multiplier':g['bullet']['extra_damage'][k]=value
 else:g['bullet'][k]=value
data('data/guns/polaris_data',g);data('data/attachments/sever24_data',v['optic'])
