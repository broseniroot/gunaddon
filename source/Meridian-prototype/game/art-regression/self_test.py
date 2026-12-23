#!/usr/bin/env python3
"""Mutation controls. Never edits a release, only small in-memory dictionaries."""
import copy,json,pathlib,sys
from check_v2 import A,D,Report,category_data,reg_model,registered,anim,bundle,ident
old,_,_=bundle(pathlib.Path(sys.argv[1]));ok=[]
def changed(label,path,fn,group):
 d=dict(old);o=ident(d,path);fn(o);d[path]=json.dumps(o).encode();r=Report()
 if group=='immutable':category_data(old,d,r)
 elif group=='model':reg_model(d,old,r)
 elif group=='animation':anim(d,old,reg_model(d,old,r),r)
 assert r.failures,label
 ok.append({'case':label,'flagged_by':r.failures})
changed('protected game balance edit',D+'data/guns/polaris_data.json',lambda o:o.update(ammo_amount=999),'immutable')
changed('vanished right hand binding',A+'animations/polaris.animation.json',lambda o:o['animations']['bolt']['bones'].pop('righthand'),'animation')
changed('one arm neutral pivot moves',A+'geo_models/gun/polaris_geo.json',lambda o:next(b for b in o['minecraft:geometry'][0]['bones']if b['name']=='lefthand')['pivot'].__setitem__(0,999),'model')
changed('reloading audio time out of clip',A+'animations/polaris.animation.json',lambda o:o['animations']['reload_tactical'].setdefault('sound_effects',{}).update({'8000':{'effect':'kordon_precision:polaris/cloth'}}),'animation')
print(json.dumps(ok,indent=2))
