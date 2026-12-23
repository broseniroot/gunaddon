"""Art9 / Полярное стекло. Abstract non-calibrated decorative Minecraft HUD artwork."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
from zipfile import ZipFile,ZIP_DEFLATED
import io,json,base64,hashlib,subprocess,math
import numpy as np
P=Path(__file__).resolve().parents[1];root=P.parent;S=P/'masters';W=P/'work';R=P/'release';src=P/'src'
A8=root/'polaris-art8';A7=root/'polaris-art7';A6=root/'polaris-art6';A5=root/'polaris-art5'
md=['Игла','Эхо','Затмение'];names=['needle','echo','eclipse'];inks=['#eaf6ff','#fff4d8','#faeadd']; gold=['#ffae62','#ffc077','#ff9c58']; xs=[5,173,341];y=68
ref=Path('./WORKSPACE/polaris-user-feedback/art9/1000124417.jpg')
def encode(a,fmt,**kw):
 o=io.BytesIO();a.save(o,fmt,**kw);return o.getvalue()
png=lambda a:encode(a,'PNG',optimize=True)
def wt(p,d):
 with ZipFile(p,'w',ZIP_DEFLATED,compresslevel=8) as z:
  for n,b in sorted(d.items()): z.writestr(n,b)
def f(sz,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold'if b else'')+'.ttf',sz)
def mono(sz):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',sz)
def packdata():
 with ZipFile(A8/'release/Kordon-Precision-Art8-Client-Patch.zip')as p:
  meta=json.loads(p.read('manifest.json'));g=ZipFile(io.BytesIO(p.read('graphics.zip')));return {n:g.read(n)for n in g.namelist()},meta
def svg(m):
 c=inks[m];t=gold[m];v=[]
 def l(d,w,op=1,co=None):v.append(f'<path d="{d}" stroke="{co or c}" stroke-width="{w}" opacity="{op}" fill="none" stroke-linejoin="round" stroke-linecap="round"/>')
 def cir(x,y,r,op=1,co=None):v.append(f'<circle cx="{x}" cy="{y}" r="{r}" opacity="{op}" fill="{co or c}"/>')
 def bead(x,y,s,op):v.append(f'<path d="M{x-s} {y}l{s} {-s*.72} {s} {s*.72} -{s} {s*.72}Z" fill="{c}" opacity="{op}"/>')
 # Actual native brushwork: narrower than Art8; no ranging marks or calibrated graduations.
 l('M5 80H74.8 M85.2 80H155 M80 19V74.8 M80 85.2V146',.46,1)
 l('M3 80H10 M150 80H157 M80 15V19 M80 146V150',.42,.58)
 l('M73.4 80H77 M83 80H86.5 M80 74.4V77 M80 83V85.8',.42,.76)
 # Irregular tiny flecks of enamel. Not paired or interval spaced; taper into clear glass near the centre.
 for x,yy,s,op in [(10.7,79.65,.53,.67),(15.3,80.32,.43,.9),(20.4,80,.94,.94),(34.1,79.7,.43,.8),(39.8,80.3,.55,.95),(44.6,80,.87,1),(61.4,80.2,.52,.74),(97.3,80,.57,.73),(110.1,79.9,.93,.92),(116.2,80.48,.48,.92),(129.8,79.8,.52,.88),(136.5,80,.75,.95),(149.8,80.25,.52,.77)]:
  bead(x,yy,s,op)
 # Loose, hand-placed textures at the edge of the engraving, not a numeric or directional scale.
 l('M13.8 78.9q1.4 -.64 2.6 -.12 M37.4 81q1.6 .67 3.1 .04 M103 79.1q1.9 -.66 3.1 .01 M133.1 80.95q1.7 .73 3.1 .1',.37,.81)
 for x,yy,s,op in [(79.84,25.1,.65,.88),(80.42,34.3,.41,.7),(80,47.9,.74,.96),(79.7,52.85,.45,.77),(80.15,65.2,.45,.75),(80.15,98.6,.58,.83),(79.8,115.9,.55,.8),(80.2,134.3,.75,.91),(79.85,139.7,.43,.8)]:
  bead(x,yy,s,op)
 # Irregular process marks above and below the pale threads; these are small glyphs, not ticks or intervals.
 l('M19.1 79.2l.8 -1.45 .65 1.38 M43.6 80.95q1.8 2.2 2.9 .56 M108.9 78.95l1.22 -1.45 .67 1.58 M136 81.35l.7 1.25 1.7 -1.16',.4,.97)
 l('M79 33.3l-1.5 1.1 1.1 1.3 M81.15 47.35q2.5 .52 1.15 2.1 M78.85 105.8l-1.6 -.65 .35 1.43 M81.35 134.3l1.64 1.1 .75 -1.28',.39,.89)
 cir(29.3,78.9,.48,.82);cir(56.4,81.3,.49,.85);cir(120.1,78.7,.46,.88);cir(81.3,62.2,.42,.82);cir(78.5,125.9,.44,.77)
 # A tiny asymmetrical constellation printed OUTSIDE the threads, unique to each mode.
 if m==0:
  l('M37 112.6l2.7 -1.95 3.4 .55',.29,.52);cir(37,112.6,.53,.73);cir(39.7,110.65,.45,.7);cir(43.1,111.2,.42,.66)
 if m==1:
  for x,yy in [(34.7,111.8),(38.7,110.5)]:v.append(f'<rect x="{x}" y="{yy}" width="1.75" height="1.15" rx=".18" fill="{t}" opacity=".9"/>')
  l('M42 110.6q2.9 -.3 4 1.2',.35,.56)
 if m==2:
  l('M74.9 78.1A5.5 5.5 0 0 1 77.8 74.9 M82.1 85.1A5.5 5.5 0 0 0 85.1 82',.48,.82,t)
  l('M34.8 112.1a2.2 2.2 0 1 1 2.8 -2.6',.5,.8,t);cir(40.5,111.7,.44,.8)
 # One small warm polar-star glint, not a solid marker; same bright central character in all three modes.
 v.append('<circle cx="80" cy="80" r="5.8" fill="url(#bloom)"/>')
 l('M75.3 80H84.7 M80 75.3V84.7',.40,.9,t)
 l('M77.5 77.5l5 5 M77.75 82.25l4.5 -4.5',.3,.7,t)
 v.append(f'<path d="M80 76.8l.63 2.57 2.57 .63-2.57 .63L80 83.2l-.63-2.57-2.57-.63 2.57-.63Z" fill="{t}" opacity=".97"/>');cir(80,80,.57,1,'#ffedc9')
 defs=f'<defs><radialGradient id="bloom"><stop stop-color="#ffdb95" stop-opacity=".54"/><stop offset=".21" stop-color="{t}" stop-opacity=".41"/><stop offset=".51" stop-color="{t}" stop-opacity=".18"/><stop offset="1" stop-color="#ff7c3d" stop-opacity="0"/></radialGradient></defs>'
 return '<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160" viewBox="0 0 160 160">'+defs+''.join(v)+'</svg>'
def drawmasters():
 for i,n in enumerate(names):
  sp=S/f'{n}.svg';sp.write_text(svg(i));p=W/f'{n}.png'
  subprocess.run(['inkscape',str(sp),'--export-filename='+str(p),'--export-width=1280','--export-height=1280'],check=True,stderr=subprocess.DEVNULL)
  top=Image.open(p).convert('RGBA');a=top.getchannel('A')
  # A translucent dark edge, no rectangular frame. The game already supplies the large circular aperture.
  shade=Image.new('RGBA',top.size,(13,22,31,0));shade.putalpha(a.filter(ImageFilter.MaxFilter(3)).point(lambda v:round(v*.48)));shade.alpha_composite(top)
  (S/f'{n}.png').write_bytes(png(shade.resize((320,320),Image.Resampling.LANCZOS)))
def textures():
 old,meta=packdata();out={};before=[]
 for n,v in old.items():
  im=Image.open(io.BytesIO(v)).convert('RGBA')
  if n.endswith('/horizon24.png'):before=[im.crop((x,y,x+160,y+160))for x in xs]
  im=im.resize((1024,1024),Image.Resampling.NEAREST)
  for m,x in enumerate(xs):im.paste(Image.open(S/f'{names[m]}.png'),(2*x,2*y))
  out[n]=png(im)
 im=Image.open(io.BytesIO(out[next(n for n in out if n.endswith('/horizon24.png'))])).convert('RGBA')
 return out,before,[im.crop((2*x,2*y,2*x+320,2*y+320))for x in xs]
def backgrounds():
 from scenery import plate
 return [plate(True),plate(False)]
def shot(mask,m,background,side):
 sz=side*2;xx=np.arange(sz)-sz*.5+.5; r=sz*.473;rr=np.hypot(xx[:,None],xx[None,:])/r
 base=Image.new('RGB',(sz,sz),(4,6,9));scene=ImageOps.fit(background,(sz,sz));br=np.clip(1-.46*(rr**4)-.24*(rr**10),0,1)
 im=Image.fromarray((np.asarray(scene)*br[:,:,None]).astype('uint8'));ap=Image.fromarray((np.clip((1-rr)*r,0,1)*255).astype('uint8'));base.paste(im,(0,0),ap)
 d=ImageDraw.Draw(base)
 for rad,co,w in [(r+9,'#191e26',3),(r+5,'#121825',2),(r+1,'#252937',2),(r-2,'#151a27',2)]:
  d.ellipse((sz/2-rad,sz/2-rad,sz/2+rad,sz/2+rad),outline=co,width=w)
 dim=round(sz*.82);l=mask.resize((dim,dim),Image.Resampling.LANCZOS);base.paste(l,((sz-dim)//2,(sz-dim)//2),l)
 return base.resize((side,side),Image.Resampling.LANCZOS)
def proof():
 drawmasters();out,b,a=textures();bs=backgrounds();sample=Image.open(ref).convert('RGB')
 im=Image.new('RGB',(1260,1400),'#0c131c');d=ImageDraw.Draw(im)
 def t(x,y,s,z,c='#e5e9ee',bo=False):d.text((x,y),s,font=f(z,bo),fill=c)
 t(38,23,'НИИ МЕРИДИАН     /     ПОЛЯРИС  •  047',13,'#cbb18a',True);t(35,48,'Полярное стекло',45,bo=True)
 t(38,113,'Редакция 09  /  не толще, а тоньше',19,'#a9bbca')
 rw=378;rh=round(rw*sample.height/sample.width);im.paste(sample.resize((rw,rh),Image.Resampling.LANCZOS),(38,187))
 t(38,153,'ПРИСЛАННЫЙ РЕФЕРЕНС',14,'#d6bd98',True)
 t(38,429,'Что изменилось',23,bo=True)
 for j,ss in enumerate(['Тяжёлые балки заменены тонкими','светлыми нитями. В середине теперь','маленький тёплый блик, а не точка','между четырьмя обрубками.','Вокруг него — редкие светлые вкрапления.','Рисунок не закрывает пейзаж.']):t(38,471+j*26,ss,16,'#c0ced8')
 t(38,670,'НА ПАТЧЕ',13,'#cbb18a',True)
 for j,ss in enumerate(['Только текстуры. На макете мягкая','виньетка обозначает игровое стекло.','Фон, рамка и свет сцены не ставятся','в Minecraft как часть патча.']):t(38,700+j*25,ss,15,'#a9b9c8')
 for cx,prefix,desc in [(434,'ART8  /  БЫЛО','Базовое перекрестие'),(839,'ART9  /  СТАЛО','Новая нить и тёплый центр')]:
  t(cx,151,prefix,19,bo=True);t(cx,181,desc,14,'#a3b8c5')
 for m in range(3):
  yy=219+m*366
  for k,q in enumerate([b[m],a[m]]):im.paste(shot(q,m,bs[0],324),(459+405*k,yy))
  t(460,yy+326,'0'+str(m+1)+' / '+md[m].upper(),16,'#b1c5ce',True);t(865,yy+326,'0'+str(m+1)+' / '+md[m].upper(),16,'#e1c8a3',True)
  d.line((440,yy+353,1217,yy+353),fill='#283542')
 t(38,1343,'Три режима показаны на одном художественном фоне. Это сравнение текстур, не скриншоты запущенного Minecraft.',16,'#a8bac6')
 im.save(R/'Polaris-Art9-Comparison.jpg',quality=94,subsampling=0)
 # Single big mobile view.
 hero=shot(a[0],0,bs[0],848);h=Image.new('RGB',(900,965),'#090f17');h.paste(hero,(26,18));d=ImageDraw.Draw(h);d.text((34,880),'ИГЛА    /    ПОЛЯРНОЕ СТЕКЛО 09',font=f(24,True),fill='#e2e6e8');d.text((34,925),'Текстура патча на художественном фоне · не игровой скриншот',font=f(16),fill='#9baaba')
 h.save(R/'Polaris-Art9-Needle.jpg',quality=95,subsampling=0)
 return out,b,a
if __name__=='__main__':proof()
