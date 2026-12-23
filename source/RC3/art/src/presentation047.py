"""Optional poster art and comparison half-cells from actual Blender/external rig renders, no concept-image replacement."""
from stage047 import *
from PIL import ImageFilter
import random
def cover():
 for k,tag in [(1,'ЭХО'),(2,'ЗАТМЕНИЕ')]:
  im=Image.open(ROOT/'work'/f'beauty-{k}.png').convert('RGBA');im=im.crop(im.getchannel('A').getbbox());im.thumbnail((1250,450),Image.Resampling.LANCZOS)
  W,H=1420,660;yy,xx=np.mgrid[:H,:W];A=np.clip(1-((xx-W*.48)/(W*.85))**2-.7*((yy-H*.45)/(H*.93))**2,0,1)
  background=np.array([127.,138.,135.])[None,None,:]*(1-A[:,:,None])+np.array([206.,209.,198.])*A[:,:,None];background+=np.random.default_rng(47).normal(0,.48,(H,W,1))
  bg=Image.fromarray(np.uint8(background));d=ImageDraw.Draw(bg);d.text((47,25),'М Е Р И Д И А Н    /    СЕВЕРНЫЙ КОРДОН',font=ff(19,True),fill=(52,61,61));d.line((48,57,W-48,57),fill=(112,120,116),width=1);d.text((W-260,26),'ЭКСПЕРИМЕНТАЛЬНАЯ СЕРИЯ',font=ff(13,True),fill=(66,75,71))
  sh=Image.new('RGBA',im.size);sh.putalpha(im.getchannel('A').point(lambda a:int(a*.15)));sh=sh.filter(ImageFilter.GaussianBlur(16));x=(W-im.width)//2;y=85+(394-im.height)//2;bg.paste(sh,(x+18,y+20),sh);bg.paste(im,(x,y),im);d.text((46,H-111),'ПОЛЯРИС',font=ff(64,True),fill=(42,48,47));d.text((415,H-84),'КСВ-12  /  ОБРАЗЕЦ 047',font=ff(22,True),fill=(65,72,68));d.rectangle((W-296,H-97,W-47,H-43),outline=(103,114,106),width=1);d.text((W-277,H-82),f'РЕЖИМ 0{k+1}  /  '+tag,font=ff(17,True),fill=(49,57,56));d.text((50,H-26),'РЕНДЕР BLENDER CYCLES — ФАКТИЧЕСКАЯ ЭКСПОРТИРОВАННАЯ ГЕОМЕТРИЯ И АТЛАС',font=ff(10),fill=(69,76,71));bg.save(PRE/(f'H-0{k}-Cycles-'+tag+'.jpg'),quality=94)
def snow(W,H):
 # Backdrop painted/faceted in a limited voxel-game palette. Original pixels, no stock images.
 rng=random.Random(4703);sw,sh=W//2,H//2;y=np.linspace(0,1,sh)[:,None];x=np.linspace(0,1,sw)[None,:];palette=np.asarray([[57,74,99],[119,117,136],[206,165,143],[239,198,139],[170,168,159],[143,155,165]])
 grad=np.stack([np.interp(y[:,0], [0,.22,.37,.53,.73,1],palette[:,i])for i in range(3)],axis=-1);arr=np.repeat(grad[:,None,:],sw,axis=1);sun=np.exp(-((x-.13)**2/.003+(y-.45)**2/.018))[:,:,None];arr+=sun*np.array([41.,29.,9.]);im=Image.fromarray(np.uint8(np.clip(arr,0,255)));d=ImageDraw.Draw(im)
 for j in range(39):
  xx=rng.randrange(sw);yy=rng.randrange(2,int(sh*.46));l=rng.randrange(8,37);d.line((xx,yy,xx+l,yy),fill=(180+rng.randrange(10),154+rng.randrange(10),146+rng.randrange(9)),width=rng.randint(1,3))
 for idx,(height,color,cap) in enumerate([(.49,(155,150,155),(195,186,171)),(.54,(122,132,151),(190,189,184)),(.59,(85,105,122),(170,178,178))]):
  points=[];p=0
  while p<sw+30:
   alt=sh*(height+.06*np.sin(p/sw*9.+idx*.8)+.035*np.sin(p/sw*20+idx));points.append((p,int(alt+rng.randrange(-3,4))));p+=rng.randrange(11,24)
  d.polygon([(0,sh)]+points+[(sw,sh)],fill=color)
  for (a,b),(c,e)in zip(points,points[1:]):
   d.polygon([(a,b),(c,e),(c+3,e+2),(a+3,b+5)],fill=cap)
 for idx in range(105):
  xx=rng.randrange(sw);yy=int(sh*(.55+.15*rng.random()));t=rng.randrange(5,25);co=(89,103,112) if t<17 else (69,86,99)
  for q in range(4):
   xy=(xx,yy-t+q*t*.19);base=yy-t+(q+2)*t*.24;half=(q+1)*t*.044
   d.polygon([xy,(xx-half,base),(xx+half,base)],fill=co);d.line((xx-half*.5,base-2,xx-1,base-2),fill=(163,173,174),width=1)
 d.polygon([(0,sh*.74),(sw*.17,sh*.67),(sw*.29,sh*.75),(sw*.49,sh*.69),(sw*.68,sh*.75),(sw,sh*.63),(sw,sh),(0,sh)],fill=(166,178,183))
 for j in range(54):
  xx=rng.randrange(sw);yy=int(sh*(.82+.18*rng.random()));d.line((xx,yy,xx+rng.randint(3,24),yy),fill=rng.choice([(151,164,172),(185,190,189),(179,188,189)]),width=1)
 return im.resize((W,H),Image.Resampling.NEAREST)
def scenic():
 W,H=1000,315;sheet=Image.new('RGB',(W,H*3+83),(214,215,210));dr=ImageDraw.Draw(sheet)
 for ix,(mode,clip,t,x)in enumerate([('needle','static_idle',0,340),('echo','check_magazine',.39,415),('eclipse','idle',.6,485)]):
  fs=rig(mode,'object',clip,t,arms=True)
  # External observer, explicitly not an implied native FOV; each pose is sourced rather than staged as cheat sheet.
  eye=p3(760,65,x);tar=p3(568 if ix<2 else 637,235,-3);r=perspective(fs,eye,tar,(W,H),50);bgc=snow(W,H);bgc.paste(r,(0,0),r)
  d=ImageDraw.Draw(bgc);d.text((19,15),['01  ИГЛА','02  ЭХО','03  ЗАТМЕНИЕ'][ix],font=ff(16,True),fill=(241,238,223),stroke_width=2,stroke_fill=(70,79,87));sheet.paste(bgc,(0,H*ix))
 dr.text((20,H*3+15),'СТУДИЙНЫЙ ОСМОТР  /  ОБРАЗЕЦ 047',font=ff(19,True),fill=(47,52,50));dr.text((21,H*3+44),'Внешняя художественная камера, анимации и геометрия игрового пака; не скриншоты Minecraft.',font=ff(14),fill=(69,73,72));sheet.save(PRE/'F-02-studio-hands-expedition.jpg',quality=94)
if __name__=='__main__':cover();scenic()
