"""Art8 / Меридиан. Purely cosmetic, abstract artwork for a Minecraft UI."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
from zipfile import ZipFile,ZIP_DEFLATED
import io,json,base64,hashlib,subprocess
P=Path(__file__).resolve().parents[1]; root=P.parent
S=P/'masters'; W=P/'work'; R=P/'release'; src=P/'src'
A7=root/'polaris-art7'; A6=root/'polaris-art6'; A5=root/'polaris-art5'
md=['Игла','Эхо','Затмение']; names=['needle','echo','eclipse']; inks=['#ddf3f4','#ffcb78','#db9a52']
y=68; xs=[5,173,341]
png=lambda a: encode(a,'PNG',optimize=True)
def encode(a,fmt,**kw):
 o=io.BytesIO();a.save(o,fmt,**kw);return o.getvalue()
def f(sz,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',sz)
def mono(sz):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',sz)
def wt(p,d):
 with ZipFile(p,'w',ZIP_DEFLATED,compresslevel=8) as z:
  for n,b in sorted(d.items()):z.writestr(n,b)
def packdata():
 out=ZipFile(A7/'release/Kordon-Precision-Art7-Still-Client-Patch.zip')
 meta=json.loads(out.read('manifest.json'));d7=ZipFile(io.BytesIO(out.read('graphics.zip')))
 return {n:d7.read(n) for n in d7.namelist()},meta
def svg(m):
 # A simple four-arm game cross. No calibration marks, numbers, or trajectory scales.
 c=inks[m];h,v,dp=[(4,4,0.85),(5,5,0.95),(7,7,0.70)][m]; left,right,top,btm=[(9,151,15,149),(9,151,21,147),(12,148,17,147)][m]
 strokes=[]
 def line(d,w,opacity=1):strokes.append(f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="{w}" opacity="{opacity}" stroke-linecap="butt" />')
 line(f'M{left} 80H{80-h} M{80+h} 80H{right} M80 {top}V{80-v} M80 {80+v}V{btm}',1.0)
 # Small stepped changes of weight at the far ends, never measuring marks.
 if m==0: line('M9 80H29 M131 80H151 M80 130V149',2.0,.8)
 if m==1:
  line('M9 80H36 M124 80H151 M80 130V147',1.75,.8)
  # Two separated amber inlay bars on the outer housing, away from the centre.
  line('M139 74H143 M146 74H150',1.5,.8)
 if m==2:
  line('M12 80H32 M128 80H148 M80 129V147',2.3,.9)
  strokes.append('<circle cx="80" cy="80" r="5" fill="none" stroke="currentColor" stroke-width="0.85"/>')
 strokes.append(f'<circle cx="80" cy="80" r="{dp}" fill="currentColor"/>')
 content=''.join(strokes)
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160" viewBox="0 0 160 160"><g color="{c}">{content}</g></svg>'
def drawmasters():
 for i,n in enumerate(names):
  sp=S/f'{n}.svg';sp.write_text(svg(i));p=W/f'{n}.png'
  subprocess.run(['inkscape',str(sp),'--export-filename='+str(p),'--export-width=960','--export-height=960'],check=True,stderr=subprocess.DEVNULL)
  # Subtle print keyline keeps the same tint readable on pale snow; flatten to a transparent texture.
  from PIL import ImageFilter
  top=Image.open(p).convert('RGBA'); alpha=top.getchannel('A'); pad=alpha.filter(ImageFilter.MaxFilter(9)).point(lambda p: round(p*.83)); shade=Image.new('RGBA',top.size,(22,30,34,0));shade.putalpha(pad);shade.alpha_composite(top);actual=shade.resize((160,160),Image.Resampling.LANCZOS)
  (S/f'{n}.png').write_bytes(png(actual))
def textures():
 old,meta=packdata(); out={}; before=[];after=[]
 for n,v in old.items():
  im=Image.open(io.BytesIO(v)).convert('RGBA')
  if n.endswith('/horizon24.png'): before=[im.crop((x,y,x+160,y+160)) for x in xs]
  for i,x in enumerate(xs):
   im.paste(Image.open(S/f'{names[i]}.png').convert('RGBA'),(x,y))
  out[n]=png(im)
 im=Image.open(io.BytesIO(out[next(n for n in out if n.endswith('/horizon24.png'))])).convert('RGBA')
 after=[im.crop((x,y,x+160,y+160))for x in xs];return out,before,after
def backgrounds():
 orig=Image.open(io.BytesIO(base64.b64decode(json.loads((root/'polaris-motionstudio/work/data.json').read_text())['land']))).convert('RGB')
 return [orig,ImageOps.colorize(orig.convert('L'),'#142129','#587077')]
def shot(mask,m,background,side):
 sz=side*2; base=Image.new('RGB',(sz,sz),'#121b20'); glow=Image.new('L',(sz,sz))
 import numpy as np
 r=sz*.465; a=np.arange(sz)-sz*.5+.5; rr=np.hypot(a[:,None],a[None,:])/r
 bright=np.clip(1-.56*(rr**3),0,1); scene=ImageOps.fit(background,(sz,sz),centering=(.51,.48))
 im=Image.fromarray((np.asarray(scene)*bright[:,:,None]).astype('uint8'))
 aperture=Image.fromarray((np.clip((1-rr)*r,0,1)*255).astype('uint8'));base.paste(im,(0,0),aperture)
 d=ImageDraw.Draw(base)
 for rad,co,w in [(r+4,'#495455',2),(r+2,'#222c2d',2),(r,'#6a6c62',2),(r-3,'#191f20',2)]:
  d.ellipse((sz/2-rad,sz/2-rad,sz/2+rad,sz/2+rad),outline=co,width=w)
 def txt(x,y,s,an='mm'):
  d.text((x*sz,y*sz),s,anchor=an,fill=inks[m],font=mono(round(sz*.022)),stroke_width=2,stroke_fill='#263136')
 # Fixed peripheral display is illustrative only. UI code not changed, no modeled timing or simulated tests.
 txt(.295,.238,['ИГЛА','ЭХО','ЗАТМЕНИЕ'][m]);txt(.735,.238,'6×')
 txt(.29,.755,['T 023','T 038','T 075'][m]);txt(.735,.755,['05/05','04/05','02/03'][m])
 dim=round(sz*.825);layer=mask.resize((dim,dim),Image.Resampling.LANCZOS)
 base.paste(layer,((sz-dim)//2,(sz-dim)//2),layer)
 return base.resize((side,side),Image.Resampling.LANCZOS)
def proof():
 drawmasters();out,b,a=textures();bs=backgrounds();ref=Image.open(root/'polaris-visual-art4/refs/02-Polaris-047-First-Person.png').convert('RGB')
 descriptions=['Тонкое бело-голубое перекрестие, малая точка.','Янтарные нити, два штриха у края.','Тёмный янтарь, тонкая окружность в центре.']
 im=Image.new('RGB',(1216,1150),'#10191d');d=ImageDraw.Draw(im)
 def t(x,y,s,z,c='#e5e7df',bo=False):d.text((x,y),s,font=f(z,bo),fill=c)
 t(32,22,'НИИ МЕРИДИАН   /   ПРОТОТИП 047',13,'#c8ac82',True);t(29,45,'Горизонт-24',43,bo=True);t(31,105,'Классическая игровая сетка  ·  художественная редакция 08',21,'#acb8b6')
 for x,lab,sub in [(32,'01   РЕФЕРЕНС','Фрагменты исходного листа'),(440,'02   БЫЛО / ART7','Установленный вариант «Штиль»'),(841,'03   СТАЛО / ART8','По разделу 14 ТЗ, не с PNG')]:
  t(x,166,lab,17,bo=True);t(x,192,sub,15,'#a2b0ab')
 sx=[310,395,320]; sy=[15,420,846]
 for i in range(3):
  yy=234+i*285
  # Reproduce the actual reference, never reconstruct an ADS view from this crop.
  ry=[35,434,845][i]; x0=[495,675,525][i]
  refcut=ref.crop((x0,ry,x0+475,ry+180)).resize((369,140),Image.Resampling.LANCZOS)
  im.paste(refcut,(32,yy+38));t(32,yy+3,md[i].upper(),21,inks[i],True)
  t(32,yy+188,descriptions[i],14,'#d1d9d4')
  for col,m in enumerate([b[i],a[i]]):
   q=shot(m,i,bs[0],265);im.paste(q,(475+402*col,yy-1))
  d.line((32,yy+273,1184,yy+273),fill='#354145')
 t(32,1106,'PNG оригинала показывает стекло снаружи. Справа игровые текстуры на общем макете, не скриншоты из Minecraft.',15,'#b2bebb')
 im.save(R/'Polaris-Art8-Comparison.png',optimize=True)
 return out,b,a
if __name__=='__main__':proof()
