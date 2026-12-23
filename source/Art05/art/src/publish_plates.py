"""Documentation plates and inventory PNGs are generated from ONLY final serialized Bedrock geo+atlas."""
from build import *
from PIL import ImageFilter
from concurrent.futures import ThreadPoolExecutor
def stamp(r,title,foot="",w=1260,h=622,bg=(201,202,199)):
 new=Image.new('RGB',(w,h),bg);sh=Image.new('RGBA',r.size,(0,0,0,0));sh.putalpha(r.getchannel('A').point(lambda a:a*.23));sh=sh.filter(ImageFilter.GaussianBlur(9))
 xy=((w-r.width)//2,(h-r.height)//2);new.paste(sh,(xy[0]+3,xy[1]+14),sh);new.paste(r,xy,r);d=ImageDraw.Draw(new)
 d.text((32,21),title,font=ff(24,True),fill=(42,44,46))
 d.text((32,h-37),foot,font=ff(15,False),fill=(70,76,77));return new
def makeicons():
 gs=getg('needle')
 # The accepted 3 user-interface photographs are first-freeze artworks. Preserve their exact camera image
 # independently of the one cosmetic aperture correction; this transient copy never touches the in-game mesh.
 rump=next(b for b in gs[1]['minecraft:geometry'][0]['bones'] if b['name']=='scope_eyepiece')['cubes'][8]
 if not rump['uv']:rump['uv']={'south':{'uv':[4+NAMES.index('rubber')*35,477],'uv_size':[30,30]}}
 tx=Image.open(PACK/'textures/gun/uv/polaris.png'); fs=compose(gs,tx,'needle')
 hud=render(fs,(1,.11,-.08),(384,128),.97,ss=2);hud.save(PACK/'textures/gun/hud/polaris.png')
 def ico(faces,which):
  r=render(faces,(.95,.22,-.34),(320,170),.95,ss=1);r=r.crop(r.getchannel('A').getbbox()).rotate(27,resample=Image.Resampling.BICUBIC,expand=True);r.thumbnail((124,123),Image.Resampling.LANCZOS);im=Image.new('RGBA',(128,128));im.alpha_composite(r,((128-r.width)//2,(128-r.height)//2));im.save(which)
 ico(fs,PACK/'textures/gun/slot/polaris.png')
 # Show optic complete by including just the mobile cosmetic optic faces from the mounted body.
 bs={b['name']:b for b in gs[0]['minecraft:geometry'][0]['bones']}
 def child(k):
  while k in bs:
   if k=='scope_animation_rig':return True
   k=bs[k].get('parent')
  return False
 optics=[v for v in tree_faces(gs[0],np.asarray(tx),skip=SKIP)if child(v[-1])]+list(tree_faces(gs[1],np.asarray(tx),offset=ANCH,skip=SKIP));ico(optics,PACK/'textures/attachment/slot/horizon24.png')
def plates():
 tx=Image.open(PACK/'textures/gun/uv/polaris.png'); gs=getg('needle');fs=compose(gs,tx,'needle')
 for fn,view,title in [('01-left',(1,.015,-.02),'01  /  Левый профиль'),('02-right',(-1,.08,.09),'02  /  Правый профиль'),('03-top',(.0,1,0),'03  /  Вид сверху'),('04-three-quarter',(.82,.37,-.64),'04  /  Объект 047')]:
  r=render(fs,view,(1210,465),.95,ss=2)
  stamp(r,title,'НИИ Меридиан   /   КСВ-12 «Полярис»   /   Рендер геометрии игрового предмета').save(PRE/(fn+'.jpg'),quality=95)
 for name,mode,view,u,v,x,span,title in [('05-optic','echo',(.70,.30,-.83),590,139,0,28,'05  /  Оптика и модуль «Эхо»'),('06-interface','eclipse',(-.97,.15,.20),547,238,-21,21,'06  /  Диагностическая панель'),('07-case','eclipse',(.91,.39,-.30),893,246,0,24,'07  /  Трансформация передней оболочки'),('08-mark','needle',(1,.10,.18),268,264,16,24,'08  /  Заводская маркировка')]:
  r=render(compose(getg(mode),tx,mode),view,(1150,446),center=p3(u,v,x),span=span,ss=2);stamp(r,title,'Макро   /   исходная фактическая геометрия с базовым атласом').save(PRE/(name+'.jpg'),quality=95)
 skins=Image.new('RGB',(1254,5*263),(71,74,73));tt={'object':'01  ОБЪЕКТ 047','white':'02  БЕЛЫЙ КАРЛИК','dark':'03  ТЁМНАЯ МАТЕРИЯ','rust':'04  РЖАВЫЙ ГОРИЗОНТ','solar':'05  СОЛНЕЧНОЕ ЗАТМЕНИЕ'}
 for i,(name,(sf,*_))in enumerate(SKINS.items()):
  tx=Image.open(PACK/('textures/gun/uv/polaris'+sf+'.png'));fs=compose(gs,tx,'needle');r=render(fs,(1,.12,-.26),(1015,241),.94,center=p3(622,253),span=70.8,ss=1);row=Image.new('RGB',(1254,261),(207,207,202));row.paste(r,(213,10),r);d=ImageDraw.Draw(row);d.text((24,26),tt[name].replace('  ','\n',1),font=ff(15,True),fill=(42,44,46));d.text((24,82),'КСВ-12\nНИИ МЕРИДИАН',font=ff(12),fill=(91,93,90));skins.paste(row,(0,263*i))
 skins.save(PRE/'D-02-five-liveries.jpg',quality=94)
if __name__=='__main__':
 if len(sys.argv)>1:makeicons()
 else:makeicons();plates()
