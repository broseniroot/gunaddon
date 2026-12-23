from art import *
from PIL import ImageFilter,ImageOps
from raster import norm,fit,proj
import time
N=32
wmodes=['Игла','Эхо','Затмение'];items=['k12_standard','k12_standard_shell','k12_eclipse','k12_eclipse_shell'];names=['K-12 Standard','Standard · гильза','K-12 Eclipse','Eclipse · гильза'];b64=lambda b:base64.b64encode(b).decode()
def font2(sz,bold=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',sz)
def writejpg(im,n):im.convert('RGB').save(REL/n,quality=95,subsampling=0)
def retassets():
 result=[[],[]]
 for mod in modes:
  path=pre+'geo_models/attachment/horizon24'+('' if mod=='needle' else '_'+mod)+'_geo.json'
  for i,fn in enumerate((g.read,lambda n:(OUT/n).read_bytes())):
   b=next(b for b in json.loads(fn(path))['minecraft:geometry'][0]['bones'] if b['name']=='division')
   u=next(iter(b['cubes'][0]['uv'].values()));(x,y),(w,h)=u['uv'],u['uv_size'];tx=Image.open(io.BytesIO(fn(pre+'textures/attachment/uv/horizon24.png'))).convert('RGBA');result[i].append(tx.crop((x,y,x+w,y+h)))
 return result
ret=retassets()
land=Image.open(io.BytesIO(base64.b64decode(json.loads((P.parent/'polaris-motionstudio/work/data.json').read_text())['land']))).convert('RGB')
dark=ImageOps.colorize(land.convert('L'),'#1b232b','#617c83')
def photo(mode,ver,bg=0,sz=(460,260)):
 w,h=sz;im=Image.new('RGB',sz,(13,21,24));sc=4;cx=w//2;cy=h//2;r=int(h*.47);base=(dark if bg else land);mask=Image.new('L',sz);d=ImageDraw.Draw(mask);d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=255)
 opt=ImageOps.fit(base,sz,centering=(.5,.53));im.paste(opt,(0,0),mask);draw=ImageDraw.Draw(im);draw.ellipse((cx-r-1,cy-r-1,cx+r+1,cy+r+1),outline='#4c575b',width=1)
 l=int(r*1.32);layer=ret[ver][mode].resize((l,l),Image.Resampling.NEAREST if ver==0 else Image.Resampling.LANCZOS);im.paste(layer,(cx-l//2,cy-l//2),layer)
 f=font(max(7,int(r*.067)));ink=['#bedfe5','#e8a44e','#d5953d'][mode];a=max(5,int(r*.1));u=max(1,h//260)
 def txt(x,y,t,an='la'):draw.text((int(x),int(y)),t,font=f,fill=ink,stroke_fill='#343b37',stroke_width=1,anchor=an)
 txt(cx-r*.64,cy-r*.57,wmodes[mode].upper());txt(cx+r*.64,cy-r*.57,'6×','ra');txt(cx-r*.64,cy+r*.48,'T '+['23','38','75'][mode]);txt(cx+r*.64,cy+r*.48,['5/5','4/5','2/3'][mode],'ra');txt(cx,cy+r*.34,'— бл.','ma')
 if mode==0:
  for s in (-1,1):draw.rectangle((cx+s*a,cy+3*u,cx+s*a+u-1,cy+5*u-1),fill=ink)
 if mode==1:
  for dx in (-6,4):draw.rectangle((cx+int(dx*r/100),cy+a,cx+int(dx*r/100)+u*2,cy+a+u),fill=ink)
 if mode==2:
  for j in range(20):
   t=j*math.pi/10-math.pi/2;x=cx+round(math.cos(t)*a);y=cy+round(math.sin(t)*a);draw.rectangle((x,y,x+u-1,y+u-1),fill=ink if j<11 else '#775c42')
 return im
def bgpanel(sz):
 w,h=sz;yy,xx=np.mgrid[:h,:w];d=np.exp(-(((xx-w*.5)/(w*.69))**2+((yy-h*.5)/(h*.68))**2));rgb=np.clip(np.array([13,20,23])+d[:,:,None]*np.array([24,27,27]),0,255).astype('uint8');im=Image.fromarray(rgb);dd=ImageDraw.Draw(im)
 for x in range(19,w-10,22):
  for y in range(16,h-10,22):dd.point((x,y),fill='#34413f')
 return im
def render_item(faces,j,sz=(250,250),rot=16):
 t=j/N*math.tau+.51;v=(math.sin(t),.44,math.cos(t));m=render(faces,v,sz,margin=.81,ss=1,shadow=False).rotate(-rot,Image.Resampling.BICUBIC);return m
def tile(faces,j,sz=(250,250)):
 im=bgpanel(sz).convert('RGBA');m=render_item(faces,j,sz);im.alpha_composite(m);return im.convert('RGB')
def webp(im,q=86):
 b=io.BytesIO();im.save(b,'WEBP',quality=q,method=3);return b64(b.getvalue())
def build():
 data={'ret':[[b64(iby(v)) for v in rr]for rr in ret],'scene':[webp(land,93),webp(dark,93)],'items':[[],[]],'slots':[[],[]],'photos':[[[webp(photo(m,v,b,(580,338)),91) for b in range(2)]for m in range(3)] for v in range(2)]}
 still=[[None]*4 for i in range(2)];slots=[[],[]]
 for ver,fn in enumerate((g.read,lambda n:(OUT/n).read_bytes())):
  for k,n in enumerate(items):
   faces=pose(n,fn);row=[]
   for j in range(N):
    im=render_item(faces,j,(252,252));row.append(webp(im,90))
   data['items'][ver].append(row);still[ver][k]=render_item(faces,0,(365,330)); 
   if not n.endswith('shell'):
    by=fn(pre+'textures/ammo/'+n+'_slot.png');data['slots'][ver].append(b64(by));slots[ver].append(Image.open(io.BytesIO(by)).convert('RGBA'))
 print('rendered',2*4*N,'native turntable frames')
 (W/'gallery-data.json').write_bytes(compact(data))
 def label(im,xy,t,sz=17,b=False,c='#edf0e7'):
  ImageDraw.Draw(im).text(xy,t,fill=c,font=font2(sz,b))
 w=1232;im=Image.new('RGB',(w,1164),'#10191d');d=ImageDraw.Draw(im)
 label(im,(40,28),'ПОЛЯРИС  /  ГРАФИКА ИГРОВОГО ИНТЕРФЕЙСА',15,True,'#97b7b2');label(im,(38,57),'Три состояния стекла',44,True)
 label(im,(42,120),'ART5   /   ДО',16,True,'#a5afa9');label(im,(630,120),'ART6   /   ПОСЛЕ',16,True,'#efb77c')
 for m in range(3):
  y=155+m*316
  for ver,x in enumerate((40,631)):
   d.rectangle((x,y,x+560,y+300),fill='#152025');im.paste(photo(m,ver,m==2,(560,261)),(x,y));label(im,(x+13,y+269),str(m+1).zfill(2)+'   '+wmodes[m],17,True,'#d8e0da')
 label(im,(40,1117),'Рендер штатной маски из атласа. Пейзаж и числа служат для сравнения, это не скриншот Minecraft.',15,False,'#a4b4b0');writejpg(im,'Polaris-Art6-Glass.jpg')
 im=Image.new('RGB',(w,1034),'#10191d');label(im,(40,24),'ПОЛЯРИС  /  ИГРОВЫЕ ПРЕДМЕТЫ',15,True,'#97b7b2');label(im,(38,49),'Два выпуска серии K-12',41,True)
 label(im,(40,111),'Верхний ряд: Art5. Нижний: Art6. Предметы и гильзы показаны в одинаковом художественном освещении.',16,False,'#adc1bb')
 for ver in (0,1):
  for k in range(4):
   x=40+k*291;y=159+ver*360;im.paste(bgpanel((274,290)),(x,y));m=still[ver][k].copy();m.thumbnail((270,286),Image.Resampling.LANCZOS);im.paste(m,(x+(274-m.width)//2,y+(290-m.height)//2),m);label(im,(x+12,y+13),'A'+str(5+ver)+'  /  '+('I' if k<2 else 'II'),12,True,'#96a7a4');label(im,(x+3,y+300),names[k],18,True);label(im,(x+4,y+325),('Обычная серия' if k<2 else 'Спецсерия'),13,False,'#a5afa9')
 label(im,(40,897),'Слоты инвентаря',20,True);label(im,(40,931),'Слева Art5 · справа Art6',14,False,'#a5afa9')
 for k in range(2):
  for ver in (0,1):
   x=400+k*325+ver*113;y=879;im.paste(bgpanel((92,92)),(x,y));icon=slots[ver][k].resize((76,76),Image.Resampling.NEAREST);im.paste(icon,(x+8,y+8),icon)
 writejpg(im,'Polaris-Art6-K12.jpg')
if __name__=='__main__':build()
