#!/usr/bin/env python3
"""Event-driven 1.20.1 adventure: no repeating functions, no change to RC2's loot, chunks or control options."""
import json,pathlib
R=pathlib.Path(__file__).resolve().parents[1];N='kordon_precision';K=N+':';D=R/'contracts';A=D/'data'/N
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text((json.dumps(data,ensure_ascii=False,indent=2) if not isinstance(data,str) else data)+'\n',encoding='utf-8')
def adv(path,doc):put(A/'advancements'/(path+'.json'),doc)
def fun(p,lines):put(A/'functions'/(p+'.mcfunction'),'\n'.join(lines))
def text(s,color='gold'):return {'text':s,'color':color}
def tell(s,color='gold'):return 'tellraw @s '+json.dumps(text(s,color),ensure_ascii=False)
def item(id,**kw):return dict(items=[id],**kw)
gun=item('tacz:modern_kinetic_gun',nbt='{GunId:"kordon_precision:polaris"}')
scope='AttachmentSCOPE:{id:"tacz:attachment",Count:1b,tag:{AttachmentId:"kordon_precision:sever24",ZoomNumber:0}}'
guntag='{GunId:"kordon_precision:polaris",GunCurrentAmmoCount:4,GunFireMode:"SEMI",HasBulletInBarrel:1b,'+scope+'}'
ammo='{AmmoId:"kordon_precision:aurora_cell"}'
def pred(id,**more):
 a={'type_specific':{'type':'player','advancements':{K+'white/'+id:True}}}
 a.update(more);return [{'condition':'minecraft:entity_properties','entity':'this','predicate':a}]
def rule(trigger,pr=None,**kw):
 if pr is not None:kw['player']=pr
 return {'trigger':'minecraft:'+trigger,'conditions':kw}
def display(icon,title,desc,frame='task',root=False):
 return dict(icon={'item':icon},title=text(title,'aqua'),description=text(desc,'gray'),frame=frame,show_toast=True,announce_to_chat=False,hidden=False,**({'background':'minecraft:textures/block/deepslate_tiles.png'} if root else {}))
put(D/'pack.mcmeta',{'pack':{'pack_format':15,'description':'Kordon Precision • Белый след • игровые контракты / White Trail'}})
gates=[
 ('briefing','minecraft:compass','Белый след','Возьми компас. Первая зацепка появится в чате.'),
 ('observer','minecraft:spyglass','1. Пропавший наблюдатель','Осмотри местность через подзорную трубу в границах поста Кордона или аванпоста. Запасной маршрут: на высоте Y≥128 держи компас во второй руке.'),
 ('records','minecraft:writable_book','2. Следы экспедиции','Открой сундук картографа затонувшего корабля или подводный клад. Старый мир: положи в инвентарь заполненную карту и книгу с пером.'),
 ('store','minecraft:amethyst_shard','3. Забытый склад','Собери в инвентаре 6 кристаллов призмарина, 8 осколков аметиста и компас. Припасами можно пользоваться дальше.'),
 ('shift','minecraft:totem_of_undying','4. Последняя смена','Победи поборника, разорителя или заклинателя. Нашивка-талон на один заказ будет выдана автоматически.'),
 ('star','minecraft:netherite_ingot','5. Полярная звезда','На верстаке TaCZ потрать талон, незеритовый слиток, 4 алмаза и 12 осколков аметиста на «Полярис».'),
 ('wind','minecraft:target','6. Северный ветер','С «Полярисом» в основной руке порази выстрелом зомби, кадавра или скелета с расстояния не менее 36 игровых блоков.'),
 ('night','minecraft:light_blue_dye','7. Полярная ночь','Ночью поднимись на Y≥120, держи «Полярис» во второй руке и посмотри в подзорную трубу. Зимняя окраска персонально разблокируется.')]
ids=[v[0] for v in gates]
for i,(id,ic,s,d) in enumerate(gates):
 prev=ids[i-1] if i else None; pr=pred(prev) if prev else None
 if id=='briefing':cs={'compass':rule('inventory_changed',items=[item('minecraft:compass')])}
 elif id=='observer':
  cs={key:rule('using_item',pred(prev,**context),item=item('minecraft:spyglass')) for key,context in {
   'post':{'location':{'structure':'kordon13:post'}},'outpost':{'location':{'structure':'minecraft:pillager_outpost'}},
   'ridge':{'location':{'position':{'y':{'min':128}}},'equipment':{'offhand':item('minecraft:compass')}}}.items()}
 elif id=='records':
  cs={'map_cache':rule('player_generates_container_loot',pr,loot_table='minecraft:chests/shipwreck_map'),'buried':rule('player_generates_container_loot',pr,loot_table='minecraft:chests/buried_treasure'),'field_copy':rule('inventory_changed',pr,items=[item('minecraft:filled_map'),item('minecraft:writable_book')])}
 elif id=='store':
  cs={'freight':rule('inventory_changed',pr,items=[item('minecraft:prismarine_crystals',count={'min':6}),item('minecraft:amethyst_shard',count={'min':8}),item('minecraft:compass')])}
 elif id=='shift':cs={name:rule('player_killed_entity',pr,entity={'type':'minecraft:'+name}) for name in ['vindicator','ravager','evoker']}
 elif id=='star':cs={'serial':rule('inventory_changed',pr,items=[gun])}
 elif id=='wind':
  cs={name:rule('player_hurt_entity',pred(prev,equipment={'mainhand':gun}),entity={'type':'minecraft:'+name,'distance':{'absolute':{'min':36}}},damage={'taken':{'min':0.1},'blocked':False,'type':{'direct_entity':{'type':'tacz:bullet'}}}) for name in ['zombie','husk','skeleton']}
 elif id=='night':
  pp=pred(prev,equipment={'offhand':gun},location={'position':{'y':{'min':120}},'dimension':'minecraft:overworld'});pp.append({'condition':'minecraft:time_check','value':{'min':13000,'max':22999},'period':24000})
  cs={'observation':rule('using_item',pp,item=item('minecraft:spyglass'))}
 doc={'display':display(ic,s,d,'challenge' if i in (5,7) else 'task',i==0),'criteria':cs,'requirements':[list(cs)],'rewards':{'experience':[0,8,10,14,30,24,18,36][i],'function':K+'journal/'+id}}
 if prev:doc['parent']=K+'white/'+prev
 adv('white/'+id,doc)
 lines=[tell('✦ Белый след • '+s,'aqua')]
 if i<len(gates)-1:lines.append(tell(gates[i+1][2]+'. '+gates[i+1][3],'gray'))
 if id=='shift':
  tokname=json.dumps({'text':'Талон «Полярная звезда»','color':'aqua','italic':False},ensure_ascii=False,separators=(',',':'));lines.append('give @s minecraft:paper{kp_certificate:1b,display:{Name:\''+tokname+'\'}} 1')
 if id=='star':lines.extend(['give @s tacz:ammo'+ammo+' 12',tell('Отделка: «Полярис» в основной руке, краситель во второй. Открой ткацкий станок: чёрный возвращает графит, зелёный наносит тайгу.','yellow')])
 if id=='night':lines.append(tell('Зимнее оформление доступно: светло-синий краситель во второй руке, затем открой ткацкий станок с «Полярисом» в основной руке.','yellow'))
 fun('journal/'+id,lines)
# Paint only one existing gun stack. No item replacement or inventory rewriting, one dye per actual change.
for skin,col,displayid in [('graphite','black','polaris_display'),('taiga','green','polaris_taiga_display'),('night','light_blue','polaris_night_display')]:
 itemmod={'function':'minecraft:set_nbt','tag':'{GunDisplayId:"'+K+displayid+'"}'};put(A/'item_modifiers'/('paint_'+skin+'.json'),itemmod)
 pp=[{'condition':'minecraft:entity_properties','entity':'this','predicate':{'equipment':{'mainhand':gun,'offhand':item('minecraft:'+col+'_dye')}}}]
 if skin=='night':pp+=pred('night')
 # ItemUsedOnLocationTrigger checks interaction origin, not a block under the player.
 cs={'loom':rule('item_used_on_block',pp,location=[{'condition':'minecraft:location_check','predicate':{'block':{'blocks':['minecraft:loom']}}}])}
 adv('paint/'+skin,{'criteria':cs,'rewards':{'function':K+'paint/'+skin}})
 checks='unless entity @s[nbt={SelectedItem:{tag:{GunDisplayId:"'+K+displayid+'"}}}]'
 # Plain unstamped items use Graphite already. Never consume a dye to paint the same skin twice.
 if skin=='graphite':checks+=' if data entity @s SelectedItem.tag.GunDisplayId'
 fun('paint/'+skin,['execute '+checks+' run function '+K+'paint/apply_'+skin,'advancement revoke @s only '+K+'paint/'+skin])
 fun('paint/apply_'+skin,['item modify entity @s weapon.mainhand '+K+'paint_'+skin,'clear @s minecraft:'+col+'_dye 1',tell({'graphite':'Покрытие: графит.','taiga':'Покрытие: тайга.','night':'Покрытие: полярная ночь.'}[skin],'aqua')])
fun('qa/kit',['# OP only; the grant happens only when this command is manually invoked.','give @s tacz:modern_kinetic_gun'+guntag+' 1','give @s tacz:ammo'+ammo+' 24'])
# Deep merge only the polaris scope's AttachmentId; preserve ZoomNumber and all other attachment/weapon fields.
for skin,new in [('graphite','sever24'),('taiga','sever24_taiga'),('night','sever24_night')]:
 put(A/'item_modifiers'/('scope_'+skin+'.json'),{'function':'minecraft:set_nbt','tag':'{AttachmentSCOPE:{tag:{AttachmentId:"'+K+new+'"}}}'})
 path=A/'functions/paint'/('apply_'+skin+'.mcfunction')
 extra=['execute if entity @s[nbt={SelectedItem:{tag:{AttachmentSCOPE:{tag:{AttachmentId:"'+K+old+'"}}}}}] run item modify entity @s weapon.mainhand '+K+'scope_'+skin for old in ['sever24','sever24_taiga','sever24_night'] if old!=new]
 old=path.read_text().splitlines();fun('paint/apply_'+skin,extra+old)
