#!/usr/bin/env python3
"""Author-owned 047 gunpack data. All paths/IDs are in-game identifiers."""
from pathlib import Path
import json,math
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]/'pack';N='kordon_precision';K=N+':'
def put(file,obj):
 p=P/file;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def a(k,v):put(f'assets/{N}/{k}.json',v)
def d(k,v):put(f'data/{N}/{k}.json',v)
put('gunpack.meta.json',{'namespace':N})
d('index/guns/polaris',{'name':N+'.polaris','tooltip':N+'.polaris.desc','data':K+'polaris_data','display':K+'polaris_display','type':'sniper','sort':47})
skins=['','_white','_dark','_rust','_solar']; modes=['','_echo','_eclipse']; optics=['horizon24'+m+s for m in modes for s in skins]
d('data/guns/polaris_data',{'ammo':K+'k12_standard','allow_ammo_unload':False,'ammo_amount':5,'bolt':'open_bolt','rpm':48,'bolt_action_time':1.25,'fire_mode':['semi'],'bullet':{'life':1.65,'bullet_amount':1,'damage':17,'speed':160,'gravity':.015,'friction':.002,'knockback':.09,'pierce':0,'ignite':False,'extra_damage':{'armor_ignore':0,'head_shot_multiplier':1.6,'damage_adjust':[{'distance':'infinite','damage':17}]}},'reload':{'type':'magazine','feed':{'empty':3.15,'tactical':2},'cooldown':{'empty':4.1,'tactical':2.8}},'draw_time':.85,'put_away_time':.65,'aim_time':.45,'sprint_time':.45,'weight':8,'can_slide':False,'movement_speed':{'base':-.055,'aim':-.55,'reload':-.2},'inaccuracy':{'stand':3,'move':5,'sneak':2,'lie':1,'aim':.05},'recoil':{'pitch':[{'time':0,'value':[1.8,2.3]},{'time':.45,'value':[0,0]}],'yaw':[{'time':0,'value':[-.3,.3]},{'time':.45,'value':[0,0]}]},'allow_attachment_types':['scope'],'builtin_attachments':{'scope':{'attachments':[K+x for x in optics],'default_attached':K+'horizon24','display_attachment':K+'horizon24','show_icon':True}}})
d('data/attachments/horizon24_data',{'weight':.6,'ads':{'addend':0},'aim_inaccuracy':{'multiplier':.95}})
d('tacz_tags/attachments/allow_attachments/polaris',[K+s for s in optics])
for mode in modes:
 for skin in skins:
  suffix=mode+skin; h='horizon24'+suffix
  d('index/attachments/'+h,{'name':N+'.horizon24','tooltip':N+'.horizon24.desc','data':K+'horizon24_data','display':K+h+'_display','type':'scope','hidden':bool(suffix),'sort':47})
  a('display/attachments/'+h+'_display',{'slot':K+'attachment/slot/horizon24','model':K+'attachment/horizon24'+mode+'_geo','texture':K+'attachment/uv/horizon24'+skin,'lod':{'model':K+'attachment/lod/horizon24'+mode,'texture':K+'attachment/uv/horizon24'+skin},'zoom':[3,6,12,18,24],'views':[1]*5,'views_fov':[36,31,24,20,18],'scope':True,'idle_scope_height_adjust':.85,'sounds':{'install':K+'polaris/scope_zoom_up','uninstall':K+'polaris/scope_zoom_down'}})
  a('display/guns/polaris'+suffix+'_display',{'model':K+'gun/polaris'+('_geo' if not mode else mode+'_geo'),'texture':K+'gun/uv/polaris'+skin,'hud':K+'gun/hud/polaris','slot':K+'gun/slot/polaris','animation':K+'polaris','state_machine':K+'polaris047','state_machine_param':{'k47_baked_bipod':False},'use_default_animation':'rifle','ads_preset':'tacz:renew','model_fov':62,'zoom_model_fov':39,'iron_zoom':1,'sounds':{'shoot':K+'polaris/shoot_needle','shoot_3p':K+'polaris/shoot_needle_far','silence':K+'polaris/shoot_needle','silence_3p':K+'polaris/shoot_needle_far','dry_fire':K+'polaris/empty_trigger'},'shell':{'model':K+'ammo/'+('k12_eclipse' if mode=='_eclipse' else 'k12_standard')+'_shell','texture':K+'ammo/'+('k12_eclipse' if mode=='_eclipse' else 'k12_standard'),'initial_velocity':[2.1,1.5,-.8],'random_velocity':[.3,.3,.2],'acceleration':[0,-14,0],'angular_velocity':[70,90,40],'living_time':.55},'transform':{'scale':{'thirdperson':[.65]*3,'ground':[.56]*3,'fixed':[.8]*3}},'lod':{'model':K+'gun/lod/polaris'+mode,'texture':K+'gun/uv/polaris'+skin}})
for id,base,accent in [('k12_standard',(158,112,59),(230,184,96)),('k12_eclipse',(58,58,62),(232,135,36))]:
 d('index/ammo/'+id,{'name':N+'.'+id,'display':K+id+'_display','stack_size':48 if id=='k12_standard' else 12,'sort':47})
 a('display/ammo/'+id+'_display',{'model':K+'ammo/'+id,'texture':K+'ammo/'+id,'slot':K+'ammo/'+id+'_slot','shell':{'model':K+'ammo/'+id+'_shell','texture':K+'ammo/'+id},'tracer_color':'#D88B25','hit_block_particle_count':1})
 p=P/'assets'/N/'textures/ammo';p.mkdir(parents=True,exist_ok=True)
 img=Image.new('RGBA',(32,32));dr=ImageDraw.Draw(img)
 for offset in [(0,3),(8,0)]:
  ox,oy=offset;dr.polygon([(2+ox,24+oy),(4+ox,27+oy),(17+ox,14+oy),(15+ox,11+oy)],fill=base+(255,),outline=(20,22,24));dr.line([(4+ox,23+oy),(14+ox,13+oy)],fill=accent,width=2);dr.polygon([(15+ox,11+oy),(18+ox,9+oy),(20+ox,8+oy),(19+ox,12+oy),(17+ox,14+oy)],fill=(112,102,87),outline=(36,33,30));dr.line([(3+ox,22+oy),(6+ox,25+oy)],fill=accent)
 img.save(p/(id+'_slot.png'))
 atlas=Image.new('RGB',(32,32));px=atlas.load()
 for y in range(32):
  for x in range(32):
   rgb=accent if 3<=y%12<=4 else base;v=int(14*math.cos(x*.72)+((x*19+y*11)%8-4));px[x,y]=tuple(max(0,min(255,c+v)) for c in rgb)
 atlas.save(p/(id+'.png'))
 for shell in [False,True]:
  cubes=[{'origin':[-.8,0,-.8],'size':[1.6,2.8,1.6],'uv':[0,0]},{'origin':[-.95,.05,-.95],'size':[1.9,.4,1.9],'uv':[8,0]}]
  if not shell:cubes+=[{'origin':[-.6,2.8,-.6],'size':[1.2,1.2,1.2],'uv':[8,10]},{'origin':[-.36,4,-.36],'size':[.72,.52,.72],'uv':[16,10]}]
  nm=id+('_shell' if shell else '');a('geo_models/ammo/'+nm,{'format_version':'1.12.0','minecraft:geometry':[{'description':{'identifier':'geometry.kordon_precision.'+nm,'texture_width':32,'texture_height':32,'visible_bounds_width':2,'visible_bounds_height':2,'visible_bounds_offset':[0,0,0]},'bones':[{'name':'root','pivot':[0,0,0],'cubes':cubes}]}]})
for loc,words in [('ru_ru',['КСВ-12 «Полярис» · 047','Экспедиционный образец НИИ «Меридиан». Магазины K-12.','Горизонт-24','Пять ступеней. Наблюдение только в загруженном мире.','K-12 Standard · обычные','K-12 Eclipse · специальные']),('en_us',['KSV-12 Polaris · 047','Meridian experimental expedition series. K-12 magazines.','Horizon-24','Five optical steps. Loaded, visible terrain only.','K-12 Standard','K-12 Eclipse'])]:
 a('lang/'+loc,{N+'.'+k:v for k,v in zip(['polaris','polaris.desc','horizon24','horizon24.desc','k12_standard','k12_eclipse'],words)})
# Restrained original warm alpha decal. Native TaCZ shows it for a single, confirmed visual event.
fx=P/'assets'/N/'textures'/'fx';fx.mkdir(parents=True,exist_ok=True)
im=Image.new('RGBA',(32,32)); px=im.load()
for y in range(32):
 for x in range(32):
  dx=(x-15.5)/15.5;dy=(y-15.5)/15.5;ang=math.atan2(dy,dx);r=math.hypot(dx,dy);l=.2+.56*max(0,math.cos(ang*5+.7))**6+.10*max(0,math.sin(ang*9));a0=max(0.,1.-r/l);px[x,y]=(255,int(124+116*a0),int(45+126*a0*a0),int(225*(a0**1.1)))
im.save(fx/'flash047.png')
for mod in modes:
 for sk in skins:
  f=P/'assets'/N/'display'/'guns'/('polaris'+mod+sk+'_display.json');o=json.loads(f.read_text());o.update(third_person_animation='default',muzzle_flash={'type':'default','texture':K+'fx/flash047','scale':.7,'flash_light_level':9,'smoke_particle_count':0})
  o['text_show']={x:{'scale':.54,'align':'center','shadow':False,'color':'#9BD3D8' if not mod else '#DCA145','light':9,'text':'%k47_'+k+'%'} for x,k in [('screen_top_pos','top'),('screen_mid_pos','mid'),('screen_low_pos','low')]};put(f.relative_to(P),o)
  on=json.loads(json.dumps(o));on['model']=K+'gun/polaris'+mod+'_supported_geo';on['lod']['model']=K+'gun/lod/polaris'+mod+'_supported';on['state_machine_param']['k47_baked_bipod']=True;put(f.with_name('polaris'+mod+sk+'_supported_display.json').relative_to(P),on)
