#!/usr/bin/env python3
"""Original Minecraft 1.20.1 quest datapack; no edits to existing worldgen or loot tables."""
from pathlib import Path
import json, zipfile
R=Path(__file__).resolve().parent
P=R/'pack'; G=R/'gun-recipes'
N='kordon_precision'
def emit(p,obj):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
def func(n,lines):
 p=P/f'data/{N}/functions/{n}.mcfunction';p.parent.mkdir(parents=True,exist_ok=True);p.write_text('\n'.join(lines)+'\n')
def note(text,color='gray'):return 'tellraw @s '+json.dumps({'text':text,'color':color},ensure_ascii=False)
def itm(name,nbt=None,count=None):
 x={'items':[name]}
 if nbt:x['nbt']=nbt
 if count:x['count']={'min':count}
 return x
def gate(prev=None,**extra):
 a=dict(extra)
 if prev:a['type_specific']={'type':'player','advancements':{f'{N}:eclipse/{prev}':True}}
 return [{'condition':'minecraft:entity_properties','entity':'this','predicate':a}]
def criterion(trigger,prev=None,pl=None,**cond):
 return {'trigger':'minecraft:'+trigger,'conditions':{**cond,'player':gate(prev,**(pl or {}))}}
def inv(prev,*items):return criterion('inventory_changed',prev,items=list(items))
def spy(prev,location,second=False):
 pl={'location':location}
 if second: pl['equipment']={'offhand':{'items':['minecraft:compass']}}
 return criterion('using_item',prev,pl,item=itm('minecraft:spyglass'))
def loot(prev,id):return criterion('player_generates_container_loot',prev,loot_table=id)
def defeated(prev,id,held=False):
 pl={}
 if held:pl={'equipment':{'mainhand':itm('tacz:modern_kinetic_gun','{GunId:"kordon_precision:polaris"}')}}
 return criterion('player_killed_entity',prev,pl,entity={'type':id})
def advancement(id,prev,title,desc,icon,criteria,groups,lines,xp=0,frame='task'):
 o={'display':{'icon':{'item':icon},'title':{'text':title,'color':'aqua'},'description':{'text':desc,'color':'gray'},'frame':frame,'show_toast':True,'announce_to_chat':False,'hidden':False},'criteria':criteria,'requirements':groups,'rewards':{'experience':xp,'function':f'{N}:eclipse/{id}'}}
 if prev:o['parent']=f'{N}:eclipse/{prev}'
 else:o['display']['background']='minecraft:textures/block/deepslate_tiles.png'
 emit(P/f'data/{N}/advancements/eclipse/{id}.json',o)
 func(f'eclipse/{id}',[note('✦ ПРОЕКТ ЗАТМЕНИЕ · '+title,'aqua'),*lines])
def paper(key,name,lore):
 return 'give @s minecraft:paper{kp047_document:"'+key+'",display:{Name:'+json.dumps(json.dumps({'text':name,'italic':False,'color':'gold'},ensure_ascii=False),ensure_ascii=False)+',Lore:['+json.dumps(json.dumps({'text':lore,'italic':False,'color':'gray'},ensure_ascii=False),ensure_ascii=False)+']}} 1'
emit(P/'pack.mcmeta',{'pack':{'pack_format':15,'description':'Kordon Precision 047: Проект Затмение'}})
advancement('last_transmission',None,'1. Последняя передача','Осмотри пост Кордона или аванпост через подзорную трубу; на старой карте — точка Y≥128 с компасом во второй руке.','minecraft:spyglass',{
 'post':spy(None,{'structure':'kordon13:post'}),'outpost':spy(None,{'structure':'minecraft:pillager_outpost'}),'ridge':spy(None,{'position':{'y':{'min':128}}},True)},
 [['post','outpost','ridge']],[paper('transmission','Повреждённая передача 047','Меридиан: сигнал потерян. Объект 17 ждёт проверку.'),note('Далее: найди карту и перепиши маршрут станции. Альтернатива: заполни карту и возьми книгу с пером.')],8)
advancement('object17','last_transmission','2. Объект 17','Открой картографический сундук экспедиции или получи заполненную карту и книгу с пером.','minecraft:filled_map',{
 'map_cache':loot('last_transmission','minecraft:chests/shipwreck_map'),'archive':inv('last_transmission',itm('minecraft:filled_map'),itm('minecraft:writable_book'),itm('minecraft:paper','{kp047_document:"transmission"}'))},
 [['map_cache','archive']],[paper('access','Пропуск «Объект 17»','Маршрут конвоя отмечен в архиве.'),note('Далее: исследуй затонувший груз или подготовь экспедиционный комплект.')],10)
advancement('convoy','object17','3. Потерянный конвой','Найди подводный клад/сундук груза, или собери 16 медных слитков, 8 железных и 4 аметиста.','minecraft:compass',{
 'cargo':loot('object17','minecraft:chests/shipwreck_supply'),'cache':loot('object17','minecraft:chests/buried_treasure'),'recovery':inv('object17',itm('minecraft:copper_ingot',count=16),itm('minecraft:iron_ingot',count=8),itm('minecraft:amethyst_shard',count=4))},
 [['cargo','cache','recovery']],[paper('convoy','Накладная пропавшего конвоя','Груз передан неизвестному караулу северного объекта.'),note('Далее: добудь доступ к охраняемому архиву, одолев поборника, заклинателя или разорителя.')],15)
advancement('foreign_territory','convoy','4. Чужая территория','Одолей одного из предусмотренных игровых противников: поборника, заклинателя или разорителя.','minecraft:shield',{
 'vindicator':defeated('convoy','minecraft:vindicator'),'evoker':defeated('convoy','minecraft:evoker'),'ravager':defeated('convoy','minecraft:ravager')},
 [['vindicator','evoker','ravager']],[paper('archive','Ключ архива НИИ','Доступ к экспериментальному производству разрешён.'),note('Далее: обследуй военный аэродром с трубой или собери лабораторный набор: 6 кварца, 4 аметиста, 2 сравнителя и 1 алмаз.')],25)
advancement('meridian','foreign_territory','5. Меридиан','Осмотри аэродром через трубу или собери лабораторные компоненты: кварц ×6, аметист ×4, компаратор ×2, алмаз.','minecraft:comparator',{
 'airfield':spy('foreign_territory',{'structure':'tacz_structures:large_airfield'}),'airbase':spy('foreign_territory',{'structure':'tacz_structures:small_airbase'}),'diagnostics':inv('foreign_territory',itm('minecraft:quartz',count=6),itm('minecraft:amethyst_shard',count=4),itm('minecraft:comparator',count=2),itm('minecraft:diamond'))},
 [['airfield','airbase','diagnostics']],[paper('prototype','Сертификат восстановления 047','Одно изготовление на оружейном столе TaCZ.'),note('Восстанови прототип на столе TaCZ: сертификат, незеритовый слиток, 4 алмаза, 12 аметиста и 8 кварца. Затем отправься на игровое испытание.')],25,'goal')
advancement('first_light','meridian','6. Первый свет','Получив Полярис, пройди игровые испытания: победи зомби, скелета и паука с экземпляром в основной руке.','tacz:modern_kinetic_gun',{
 'zombie':defeated('meridian','minecraft:zombie',True),'skeleton':defeated('meridian','minecraft:skeleton',True),'spider':defeated('meridian','minecraft:spider',True)},
 [['zombie'],['skeleton'],['spider']],['polaris047 unlock echo',note('Режим Эхо открыт. Следующая глава: подготовь особый модуль и получи редкие припасы.')],30,'goal')
advancement('eclipse','first_light','7. Затмение','Подготовь поздний игровой модуль: звезда Незера, око Эндера, незеритовый лом; и одолей эндермена.','minecraft:nether_star',{
 'module':inv('first_light',itm('minecraft:nether_star'),itm('minecraft:ender_eye'),itm('minecraft:netherite_scrap')),'trial':defeated('first_light','minecraft:enderman',True)},
 [['module'],['trial']],['polaris047 unlock eclipse',paper('eclipse_recipe','Штамп «Затмение»','Допуск к партии редких игровых патронов.'),'give @s tacz:ammo{AmmoId:"kordon_precision:k12_eclipse"} 3',note('Затмение открыто. Повторный обмен игровых ресурсов: /trigger kp047_contract set 2.')],40,'challenge')
advancement('polar_star','eclipse','8. Полярная звезда','Достигни коллекционного конца экспедиции: собери голову дракона, осколок эха и пластинку Otherside; победи шалкера.','minecraft:echo_shard',{
 'collection':inv('eclipse',itm('minecraft:dragon_head'),itm('minecraft:echo_shard'),itm('minecraft:music_disc_otherside')),'shulker':defeated('eclipse','minecraft:shulker',True)},
 [['collection'],['shulker']],['polaris047 unlock solar',paper('collection','Архивная карточка 047','Коллекционный выпуск «Солнечное затмение».'),note('Солнечное затмение открыто. Коллекционные параметры не изменяют игровые характеристики.')],60,'challenge')
# Repeatable exchanges are opt-in, inventory check before consumption, only the caller.
emit(P/'data/minecraft/tags/functions/load.json',{'values':[f'{N}:eclipse/load']})
func('eclipse/load',['scoreboard objectives add kp047_contract trigger','schedule function kordon_precision:eclipse/poll 1s replace'])
func('eclipse/poll',[
 'scoreboard players enable @a kp047_contract',
 'execute as @a[scores={kp047_contract=1}] run function kordon_precision:eclipse/contract_prototype',
 'execute as @a[scores={kp047_contract=2}] run function kordon_precision:eclipse/contract_eclipse',
 'scoreboard players set @a[scores={kp047_contract=..-1}] kp047_contract 0',
 'scoreboard players set @a[scores={kp047_contract=3..}] kp047_contract 0',
 'schedule function kordon_precision:eclipse/poll 1s replace'])
# Check counts by clear ... 0, no consumption until all checks have succeeded.
for key,n,stage,inputs,rewards in [
 ('prototype',1,'meridian',[('minecraft:copper_ingot',24),('minecraft:quartz',12),('minecraft:amethyst_shard',8)],[paper('prototype','Сертификат восстановления 047','Повторная поставка НИИ.')]),
 ('eclipse',2,'eclipse',[('minecraft:amethyst_shard',16),('minecraft:obsidian',4),('minecraft:echo_shard',1)],[paper('eclipse_recipe','Штамп «Затмение»','Допуск к партии редких игровых патронов.')])]:
 cond=f'@s[advancements={{kordon_precision:eclipse/{stage}=true}}]'
 func('eclipse/contract_'+key,[
  'scoreboard players set @s kp047_contract 0',
  f'execute unless entity {cond} run '+note('Сначала закончи соответствующую главу экспедиции!','red'),
  f'execute if entity {cond} run function kordon_precision:eclipse/check_{key}'])
 # one scratch objective per player; no fakeplayer identities persisted outside world scoreboard.
 checks=[]
 for i,(id,c) in enumerate(inputs):
  # scores capped by exact inventory counts, no user-controlled dummy objective modifications
  checks.append(f'execute store result score @s kp047_ct{i} run clear @s {id} 0')
 match=','.join(f'kp047_ct{i}={c}..' for i,(id,c) in enumerate(inputs))
 checks += [f'execute if entity @s[scores={{{match}}}] run function kordon_precision:eclipse/exchange_{key}',f'execute unless entity @s[scores={{{match}}}] run '+note('Недостаточно материалов: '+', '.join(f'{id.rsplit(":",1)[1]} ×{c}' for id,c in inputs),'yellow')]
 func('eclipse/check_'+key,checks)
 func('eclipse/exchange_'+key,[*(f'clear @s {id} {c}' for id,c in inputs),*rewards,note('Контракт снабжения закрыт.','green')])
# objectives on same load function
func('eclipse/load',['scoreboard objectives add kp047_contract trigger',*(f'scoreboard objectives add kp047_ct{i} dummy' for i in range(3)),'schedule function kordon_precision:eclipse/poll 1s replace'])
# Manual QA grants only, never called by load/tick.
func('qa/kit',['give @s tacz:modern_kinetic_gun{GunId:"kordon_precision:polaris",GunCurrentAmmoCount:0,GunFireMode:"SEMI",HasBulletInBarrel:0b,AttachmentSCOPE:{id:"tacz:attachment",Count:1b,tag:{AttachmentId:"kordon_precision:horizon24",ZoomNumber:0}}} 1','give @s tacz:ammo{AmmoId:"kordon_precision:k12_standard"} 24','give @s tacz:ammo{AmmoId:"kordon_precision:k12_eclipse"} 6'])
def mat(id,count,doc=None):
 x={'item':id}
 if doc:x.update({'type':'forge:partial_nbt','nbt':'{kp047_document:"'+doc+'"}'})
 return {'item':x,'count':count}
def recipe(path,mats,out):
 emit(G/f'data/{N}/recipes/{path}.json',{'type':'tacz:gun_smith_table_crafting','materials':mats,'result':out})
recipe('gun/polaris',[mat('minecraft:paper',1,'prototype'),mat('minecraft:netherite_ingot',1),mat('minecraft:diamond',4),mat('minecraft:amethyst_shard',12),mat('minecraft:quartz',8)],{'type':'gun','id':N+':polaris','attachments':{'scope':N+':horizon24'}})
recipe('ammo/k12_standard',[mat('minecraft:copper_ingot',3),mat('minecraft:iron_nugget',4),mat('minecraft:redstone',2)],{'type':'ammo','id':N+':k12_standard','count':8})
recipe('ammo/k12_eclipse',[mat('minecraft:paper',1,'eclipse_recipe'),mat('minecraft:obsidian',2),mat('minecraft:copper_ingot',4),mat('minecraft:amethyst_shard',8)],{'type':'ammo','id':N+':k12_eclipse','count':3})
recipe('attachment/horizon24',[mat('minecraft:spyglass',1),mat('minecraft:amethyst_shard',8),mat('minecraft:quartz',8),mat('minecraft:iron_ingot',6)],{'type':'attachment','id':N+':horizon24','count':1})
out=R/'Kordon-Expedition.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for p in sorted(P.rglob('*')):
  if p.is_file(): z.write(p,p.relative_to(P).as_posix())
print('Quest files',len(list(P.rglob('*.json'))),len(list(P.rglob('*.mcfunction'))),'recipe files',len(list(G.rglob('*.json'))))
