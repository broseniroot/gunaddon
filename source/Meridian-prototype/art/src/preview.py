"""Exhibition photographs from as-shipped geometry PNG and the attached TaCZ scope; never generated illustrations."""
from pathlib import Path
from meshkit import *
from raster import render
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import argparse
ART=Path(__file__).resolve().parent.parent;PN=ART/'pack/assets/kordon_precision'; OUT=ART/'preview'
def face_list(skin='graphite', gun=True,scope=True,pose=None):
 suffix={'graphite':'','taiga':'_taiga','night':'_night'}[skin]; faces=[];scope_offset=(0,0,0)
 if gun:
    p=json.loads((PN/'geo_models/gun/polaris_geo.json').read_text());tex=np.array(Image.open(PN/f'textures/gun/uv/polaris{suffix}.png').convert('RGBA'));faces+=list(tree_faces(p,tex,skip=['lefthand_pos','righthand_pos'],pose=pose))
    bs={b['name']:b for b in p['minecraft:geometry'][0]['bones']};scope_offset=bs['scope_pos']['pivot'];par='scope_pos';chain=[]
    while par:chain.append(par);par=bs[par].get('parent')
    sm=np.eye(4)
    for bn in chain[::-1]:
       b=bs[bn];ap=(pose or {}).get(bn,{});sm=sm@transform(b['pivot'],np.array(b.get('rotation',[0,0,0]))+ap.get('rotation',[0,0,0]),ap.get('position',[0,0,0]))
 if scope:
    p=json.loads((PN/'geo_models/attachment/sever24_geo.json').read_text());tex=np.array(Image.open(PN/f'textures/attachment/uv/sever24{suffix}.png').convert('RGBA'));sf=list(tree_faces(p,tex,offset=scope_offset,skip=['ocular_scope','division'],pose=None,prefix='scope/'))
    if gun and pose:sf=[(w@sm[:3,:3].T+sm[:3,3],n@sm[:3,:3].T,uv,t,b)for w,n,uv,t,b in sf]
    faces+=sf
 return faces
def font(f,s):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+f+'.ttf',s)
def frame(im,label,num,sub,skin='graphite'):
 w,h=im.size; pad=40; y,x=np.mgrid[:h,:w]; g=np.exp(-(((x-w*.49)/(w*.60))**2+((y-h*.44)/(h*.72))**2))
 colors={'graphite':([19,23,26],[47,55,60]),'taiga':([23,26,23],[54,61,52]),'night':([25,31,39],[57,66,77])}
 base=np.array(colors[skin][0]); hi=np.array(colors[skin][1]);rgb=base+(hi-base)*g[:,:,None];rgb+=np.random.default_rng(7).uniform(-.65,.65,(h,w,1))
 bg=Image.fromarray(np.uint8(np.clip(rgb,0,255))).convert('RGBA');shadow=Image.new('RGBA',(w,h));d=ImageDraw.Draw(shadow);d.ellipse((w*.1,h*.69,w*.90,h*.79),fill=(1,4,6,90));bg.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(max(5,h//28))))
 bg.alpha_composite(im); d=ImageDraw.Draw(bg)
 d.rectangle((pad,27,pad+26,30),fill='#dc9856');d.text((pad+35,29),'KORDON    /    PRECISION',font=font('-Bold',15),anchor='lm',fill='#c4c7c5')
 d.text((w-pad,28),num+'  /  КСВ–12',font=font('',14),anchor='rm',fill='#aeb6b7')
 d.text((pad,h-65),label,font=font('-Bold',27),fill='#e6e8e4',anchor='lm')
 d.text((pad,h-31),sub,font=font('',15),fill='#afb8ba',anchor='lm')
 return bg.convert('RGB')
def rough():
 f=face_list();p=render(f,(.98,.32,.44),(1070,470),.82,ss=1);frame(p,'«Полярис»  /  графит','01','Независимый рендер игровых ресурсов').save(ART/'work/rough.jpg',quality=88)
def main():
 OUT.mkdir(exist_ok=True)
 args=argparse.ArgumentParser();args.add_argument('--rough',action='store_true');args.add_argument('--icons',action='store_true');a=args.parse_args()
 if a.rough:return rough()
 if a.icons:
    # Native HUD quad 39:13; native hotbar takes square icons. Do not stretch a shared image across both.
    full=render(face_list('graphite'),(.99,.11,-.15),(600,240),.90,ss=1)
    content=full.crop(full.getbbox())
    def center(q,size,fraction):
       q=q.copy();q.thumbnail((int(size[0]*fraction),int(size[1]*fraction)),Image.Resampling.LANCZOS);im=Image.new('RGBA',size);im.alpha_composite(q,((size[0]-q.width)//2,(size[1]-q.height)//2));return im
    slot=center(content.rotate(20,resample=Image.Resampling.BICUBIC,expand=True),(128,128),.96)
    hud=center(content,(384,128),.97); hx=np.asarray(hud).copy();lum=hx[:,:,:3].mean(axis=2);gray=np.clip(112+.93*lum,0,246).astype(np.uint8);hx[:,:,:3]=np.stack((gray,gray,gray),axis=-1);hud=Image.fromarray(hx)
    for k,im in [('slot',slot),('hud',hud)]:
       p=PN/'textures/gun'/k/'polaris.png';p.parent.mkdir(parents=True,exist_ok=True);im.save(p)
    # Attachment icon is already a square, always generated using the same direct renderer as previously.
    p=PN/'textures/attachment/slot/sever24.png'
    if True:
       p.parent.mkdir(parents=True,exist_ok=True);im=render(face_list(gun=False,scope=True),(.83,.32,.55),(128,128),.88,ss=2);im.save(p)
    return
 entries=(
 ('01-grafit-34','graphite',(.98,.34,.42),'КСВ-12 «Полярис»','Графит  /  ракурс три четверти',None,None),
 ('02-grafit-left','graphite',(-1,.015,.0),'Левый профиль','Графит  /  сторона затвора',None,None),
 ('03-grafit-right','graphite',(1,.015,.0),'Правый профиль','Графит  /  маркировка блока',None,None),
 ('04-grafit-top','graphite',(0,1,0),'Вид сверху','Оптика «Север-24»  /  расположение узлов',None,None),
 ('05-taiga','taiga',(-.96,.32,.39),'Тайга','Олива, сухая хвоя и коричневые поля камуфляжа',None,None),
 ('06-polar-night','night',(1,.32,-.41),'Полярная ночь','Светлый зимний корпус  /  холодное стекло',None,None),
 ('07-scope-detail','graphite',(.75,.32,-.72),'«Север-24»','Предметная деталь  /  переднее стекло, корпус и крепление',[0,13, -3],25),
 ('08-bolt-detail','graphite',(-1,.36,.28),'Корпус и затвор','Предметная деталь  /  клеймо и рукоять',[-.7,7.1,3.1],24),
 )
 for i,(name,s,v,lab,sub,center,span) in enumerate(entries,1):
    pose={'bipod_L':{'rotation':[82,0,-22]},'bipod_R':{'rotation':[82,0,22]}} if name in ('06-polar-night','05-taiga') else None
    f=face_list(s,pose=pose);im=render(f,v,(1400,680),.83,center,span,ss=1)
    frame(im,lab,f'{i:02d}',sub,s).save(OUT/(name+'.png'),optimize=True)
 print('rendered',len(entries),'actual views')
if __name__=='__main__':main()
