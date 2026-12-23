"""Decorative HUD artwork for a videogame. No ranging information or calibrated elements."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import math,io,zipfile,json,hashlib,sys
P=Path(__file__).resolve().parent;prev=P.parent/'polaris-art10'
out=P/'out';out.mkdir(exist_ok=True)
src=P/'native';src.mkdir(exist_ok=True)
H=lambda b:hashlib.sha256(b).hexdigest()
def pack(d):
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w',zipfile.ZIP_DEFLATED) as z:
  for n,b in sorted(d.items()):
   info=zipfile.ZipInfo(n,(2026,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,b)
 return buf.getvalue()
def mem(f):
 with zipfile.ZipFile(f) as z:return {n:z.read(n) for n in z.namelist()}
def png(im):
 b=io.BytesIO();im.save(b,'PNG',optimize=True);return b.getvalue()
NN=Image.Resampling.NEAREST
modes=('needle','echo','eclipse')
tiles=[(10,136),(346,136),(682,136)]
def artwork(i):
 # 160 by 160, two physical texels per art pixel. All strokes painted on the native grid.
 im=Image.new('RGBA',(160,160));d=ImageDraw.Draw(im)
 main,mid,accent=[('#dde3df','#b9c6cb','#bdd2d1'),('#e2e0d1','#c3bdb1','#dab986'),('#d6ccbc','#b6b1a8','#cfac79')][i]
 # Four graphic stems. Quiet centre: the intersection is exactly the same ink as the stems.
 d.line((16,80,144,80),fill=main);d.line((80,17,80,144),fill=main)
 # Motifs come from folds of a letter: a split terminal serif, then a dot and a stitch.
 # Intervals deliberately have no relation to camera, game world units or one another.
 for sign in (-1,1):
  def hx(x):return 80+sign*x
  for x,h in [(13,1),(23,2),(30,1),(41,3),(47,1),(61,2)]:
   d.line((hx(x),80-h,hx(x),80+h),fill=mid)
  for x in (17,34,54):
   d.point((hx(x),79),fill=accent);d.point((hx(x),81),fill=accent)
  d.point((hx(60),78),fill=main);d.point((hx(62),82),fill=main)
 # Typographic 'I' and a tiny split diamond at the outer horizontal shoulders.
 for x in (40,121):
  d.line((x-1,72,x+1,72),fill=mid);d.line((x,73,x,75),fill=mid);d.line((x-1,76,x+1,76),fill=mid)
 for x in (20,140):
  for dx,dy in [(0,0),(-1,1),(1,1),(0,2)]:d.point((x+dx,73+dy),fill=mid)
 for y,w in [(23,2),(32,1),(37,2),(48,1),(54,3),(61,1),(69,1),(91,1),(119,1),(137,2)]:d.line((80-w,y,80+w,y),fill=mid)
 # Loose frost/stitch decorative marks, offset like marginalia and not a holdover ladder.
 for x,y,side in [(75,97,-1),(84,104,1),(73,113,-1),(86,126,1),(76,133,-1)]:
  d.line((x,y,x+side*2,y),fill=main);d.point((x+side*3,y-1),fill=mid);d.point((x+side*4,y-1),fill=mid)
 # A small folio signature near the page foot, beyond the central picture.
 def glyph(x,y,rows):
  for j,row in enumerate(rows):
   for k,v in enumerate(row):
    if v=='1':d.point((x+k,y+j),fill=accent)
 marks=(('111','000','000'),('11011','11011','00000'),('0110','1001','1001','0110'))
 glyph(84,142,marks[i])
 return im
old=mem(prev/'out/Kordon-Precision-Art10-Client-Patch.zip');g=mem(io.BytesIO(old['graphics.zip']))
masks=[]
for i,name in enumerate(modes):
 a=artwork(i);(src/(name+'.png')).write_bytes(png(a));masks.append(a.resize((320,320),NN))
new={}
for n,b in g.items():
 a=Image.open(io.BytesIO(b)).convert('RGBA')
 for xy,mask in zip(tiles,masks):a.paste(mask,xy)
 new[n]=png(a)
a=Image.open(io.BytesIO(next(b for n,b in new.items() if n.endswith('/horizon24.png')))).convert('RGBA')
compiled=[a.crop((x,y,x+320,y+320)) for x,y in tiles]
sys.path.insert(0,str(prev/'source'));from scenery import plate
# Hard vignette and original scenery are gallery decoration only; glyph pixels come from atlas.
bg=plate(True).resize((320,320),Image.Resampling.BOX);bg=bg.quantize(colors=96).convert('RGB')
px=bg.load()
for y in range(320):
 for x in range(320):
  r=math.hypot(x-159.5,y-159.5)/154
  if r>1.035:px[x,y]=(6,9,12)
  elif r>1.017:px[x,y]=(20,25,30)
  elif r>1:px[x,y]=(30,37,42)
  else:
   factor=1-.18*r**3-.4*r**12;px[x,y]=tuple(round(v*factor) for v in px[x,y])
box=bg.copy();box.paste(compiled[0],(0,0),compiled[0]);box=box.resize((640,640),NN)
preview=Image.new('RGB',(736,720),(6,9,12));preview.paste(box,(48,8));dp=ImageDraw.Draw(preview)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',16)
dp.text((53,663),'047   /   ИГЛА',font=font,fill='#d7dacf');dp.text((364,663),'АТЛАС HUD   /   ПРЕДПРОСМОТР',font=font,fill='#96a5aa')
preview.save(out/'Polaris-Art11-Pixel-Preview.png',optimize=True)
# Also provide an unadorned two-tone transparency proof at 320x320 per mode.
plateim=Image.new('RGB',(960,320),'#25333e')
for k,im in enumerate(compiled):plateim.paste(im,(320*k,0),im)
plateim.save(out/'Polaris-Art11-All-Modes.png',optimize=True)
graphics=pack(new);base=json.loads((prev/'Art10-checked.json').read_text())['art10'];after=base|{k:H(b) for k,b in new.items()}
def bump(s):
 return s.replace('Art10','Art11').replace('art10','art11').replace('Art9','Art10').replace('art9','art10').replace('Стекло без блика','Пиксельная сетка')
readme='''# Пиксельная сетка / КСВ-12 / Art11
Только визуальное обновление для установленной Art10. Три прозрачных рисунка на пяти вариантах атласа. Нативный рисунок 160×160, экспорт ×2 без сглаживания. Вспышки в центре нет. Рисунки декоративные, без дистанций и калибровки. Сценический фон в игру не устанавливается.
Закройте Minecraft. Распакуйте патч; в папке установки выполните:
Fedora: sh ./INSTALL.sh --profile "$HOME/Minecraft/home/Forge 1.20.1"
Windows: INSTALL.cmd --profile "D:\\Minecraft\\Ваш профиль"
Для проверки добавьте --check; для возврата на Art10 --rollback. Нужен Python 3.8+. Файлы мира и сервера не затрагиваются.
'''
kit={'graphics.zip':graphics,'manifest.json':json.dumps({'art10_entries':base,'patch_sha256':H(graphics)},separators=(',',':')).encode(),'README-RU.md':readme.encode(),'apply11.py':bump(old['apply10.py'].decode()).encode()}
for n in ('INSTALL.sh','INSTALL.cmd'):kit[n]=old[n].replace(b'apply10.py',b'apply11.py')
(out/'Kordon-Precision-Art11-Pixel-Client-Patch.zip').write_bytes(pack(kit))
(out/'Polaris-Art11-Pixel-Artwork.zip').write_bytes(pack({'README-RU.md':readme.encode(),'build.py':Path(__file__).read_bytes(),'PREVIEW-BUILD.md':'build.py лежит в каталоге polaris-art11 рядом с исходным polaris-art10. Требуется Python 3.9+, Pillow, NumPy. PNG в native можно редактировать отдельно.'.encode(),**{'native/'+n+'.png':(src/(n+'.png')).read_bytes() for n in modes},**{'compiled/'+n+'.png':png(im) for n,im in zip(modes,compiled)}}))
(P/'checked.json').write_text(json.dumps({'art10':base,'art11':after}))
