from prop import *
from paint import *
from meshkit import to_bbmodel,tree_faces
from raster import render
from PIL import Image,ImageDraw,ImageFont
import sys,shutil
SKIP=('division','ocular_scope','righthand_pos','lefthand_pos')
PACK=ROOT/'pack/assets/kordon_precision';PRE=ROOT/'previews';PRE.mkdir(exist_ok=True)
def dump(p,o):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,ensure_ascii=False,separators=(',',':'))+'\n')
def support_pose():
 return {'bipod_left':{'rotation':[-111,4,0]},'bipod_right':{'rotation':[112,3,0]},'bipod_foot_left':{'rotation':[111,-4,0]},'bipod_foot_right':{'rotation':[-112,-3,0]}}
def poses(mode,supported=False):
 # Pose transforms in Bedrock game units, relative to a COMMON rest pose; NO scale deformation.
 pp=lambda du,dv,dx=0:clamp(v3(du,dv,dx))
 d={}
 if mode=='echo':
  d['echo_sensor_base']={'rotation':[0,0,0]};d['echo_sensor']={'position':pp(0,0)};d['echo_tabs']={'position':pp(0,13)}
 else:
  d['echo_sensor_base']={'position':pp(0,9),'rotation':[-48,0,0]};d['echo_sensor']={'position':pp(77,79)}
 d['magazine_visual_ammo']={'position':pp(0,0,18.35 if mode=='eclipse' else -1.6)}
 d['scope_shade_horn']={'position':pp(92 if mode=='eclipse' else -30,0)}
 d['scope_shade_inner']={'position':pp(-56 if mode!='eclipse' else 0,0)}
 if mode=='eclipse':
  for bn,du,dv in [('forearm_panel_top',34,-19),('forearm_panel_bottom',22,17),('forearm_panel_left',-55,3),('forearm_panel_right',-55,3),('scope_shade',87,0),('scope_cap',87,0)]:
   d[bn]={'position':pp(du,dv)}
 if supported:d.update(support_pose())
 return d
def bake_pose(gg,pose):
 # Bake world pivot translation correctly through descendants while retaining local rest rotations.
 g=deepcopy(gg);bs={b['name']:b for b in g['minecraft:geometry'][0]['bones']};off={}
 for n,b in bs.items():
  par=b.get('parent'); shift=np.array(off.get(par,[0,0,0]))+np.array(pose.get(n,{}).get('position',[0,0,0]));off[n]=shift
  if np.any(shift):
   b['pivot']=clamp(np.array(b['pivot'])+shift)
   for c in b.get('cubes',[]):
    c['origin']=clamp(np.array(c['origin'])+shift)
    if 'pivot'in c:c['pivot']=clamp(np.array(c['pivot'])+shift)
  if 'rotation' in pose.get(n,{}):b['rotation']=clamp(np.array(b.get('rotation',[0,0,0]))+pose[n]['rotation'])
 return g
def compose(geoms,tx,mode,clay=False):
 a=np.asarray(tx);return list(tree_faces(geoms[0],a,skip=SKIP))+list(tree_faces(geoms[1],a,offset=ANCH,skip=SKIP))
def simple_plate(im,fn,caption):
 bg=Image.new('RGB',im.size,(202,203,203));bg.paste(im,mask=im.getchannel('A'));d=ImageDraw.Draw(bg);d.text((28,16),caption,font=ff(19,True),fill=(33,39,45));bg.save(fn)
def gray():
 im=Image.new('RGBA',(512,512),(143,146,149,255));gs=[]
 for q,name in ((body(),'polaris'),(optic(),'horizon24')):
  g=q.geom(name,uv_for('needle'));gs.append(bake_pose(g,poses('needle')))
 fs=list(compose(gs,im,'needle'));out=render(fs,(1,.015,0),(1254,385),.96,ss=1,shadow=True);f=PRE/'A-01-047-grey-actual.png';simple_plate(out,f,'047   /   A · SILHOUETTE     |     ORTHOGRAPHIC CLAY');print(f)
 # compare drawing and own geometry in same approximate gauge. No reference pixels are used in geometry/texture/art output.
 refs=next(q for q in (ROOT.parent/'refs',ROOT.parent.parent/'refs') if (q/'01-Polaris-047-Modes.png').is_file());ref=Image.open(refs/'01-Polaris-047-Modes.png').convert('RGB').crop((0,89,1254,407))
 panel=Image.new('RGB',(1254,711),(226,227,226));panel.paste(ref,(0,0));panel.paste(Image.open(f),(0,326));panel.save(PRE/'A-02-internal-reference-comparison.jpg',quality=91)
 for i,g in enumerate(gs):dump(ROOT/'checkpoints/v0.1'/(['polaris','horizon24'][i]+'.json'),g)
if __name__=='__main__':gray()
