"""Art-only native assets. No game actions, measurements, or gameplay parameters."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import io,math,json,random,hashlib,sys,base64,itertools
import numpy as np, fitz
from zipfile import ZipFile
from copy import deepcopy
P=Path(__file__).resolve().parents[1]; SRC=P/'source'; OUT=P/'out'; W=P/'work'; REL=P/'release'
ART5=P.parent/'polaris-art5';sys.path.insert(0,str(ART5/'art5/src'))
from meshkit import tree_faces,to_bbmodel
from raster import render
z=ZipFile(ART5/'release/Kordon-Precision-Art5-Client.zip')
pack=z.read('payload/tacz/Kordon-Precision.zip');g=ZipFile(io.BytesIO(pack));pre='assets/kordon_precision/'
modes=['needle','echo','eclipse'];sx=[5,173,341];sy=68;side=160
tone=['#c5e6e6','#ffb95e','#ebb573'];small=['#83b1bb','#e88b39','#b56e47']
M=[
[('M18 80H43L52 77H64 M96 77H108L117 80H142','t',1.4),('M19 84H36 M124 84H141','s',1),('M77 63L80 54L83 63 M80 54V43','t',1.35),('M75 97L80 104L85 97','s',1.35),('M77 80L80 77L83 80L80 83Z','t',1.2)],
[('M19 69H34L42 75H56 M19 91H34L42 85H56 M104 75H118L126 69H141 M104 85H118L126 91H141','t',1.5),('M23 74H32 M23 86H32 M128 74H137 M128 86H137','s',1.05),('M72 51H78L80 53L82 51H88','s',1.2),('M76 79L79 81 M81 81L84 79','t',1.55)],
[('M25 84A55 55 0 0 1 57 30 M103 30A55 55 0 0 1 135 84','s',1.45),('M31 72A50 50 0 0 1 46 45 M114 45A50 50 0 0 1 129 72','t',1.8),('M21 85L25 89L29 85 M131 85L135 89L139 85','t',1.2),('M55 80H62 M98 80H105 M76 83L80 78L84 83','t',1.4),('M74 39L80 36L86 39','s',1.2)]
]
def compact(d):return json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
def iby(im):b=io.BytesIO();im.save(b,'PNG',optimize=True);return b.getvalue()
def put(n,data):
 f=OUT/n;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(data)
def png(n):return Image.open(io.BytesIO(g.read(n))).convert('RGBA')
def font(pt):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf',pt)
def reticle(i):
 L=M[i];a=['<svg xmlns="http://www.w3.org/2000/svg" width="160" height="160" viewBox="0 0 160 160">']
 for shadow in (True,False):
  for line,col,w in L:
   ink='#15232a' if shadow else tone[i] if col=='t' else small[i]
   a.append('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-opacity="%.2f" stroke-linecap="round" stroke-linejoin="bevel"/>'%(line,ink,w+(1.9 if shadow else 0),(.72 if shadow else (.88 if col=='s' else .98))))
 a.append('</svg>');svg=''.join(a).encode();(SRC/'masters'/f'{modes[i]}.svg').write_bytes(svg)
 doc=fitz.open('svg',svg);pix=doc[0].get_pixmap(matrix=fitz.Matrix(3,3),alpha=True);im=Image.open(io.BytesIO(pix.tobytes('png'))).convert('RGBA').resize((side,side),Image.Resampling.LANCZOS);doc.close()
 return im
def hud():
 imgs=list(map(reticle,range(3)));grid=np.zeros((512,512),bool)
 for n in g.namelist():
  if pre+'geo_models/attachment/' not in n:continue
  geom=json.loads(g.read(n));mode=next((i for i,m in enumerate(modes) if m in n),0)
  for b in geom['minecraft:geometry'][0]['bones']:
   if b['name']=='division':
    assert len(b['cubes'])==1
    for f in b['cubes'][0]['uv'].values():
     assert f=={'uv':[397,411],'uv_size':[64,64]};f.update(uv=[sx[mode],sy],uv_size=[side,side])
   else:
    for c in b.get('cubes',[]):
     for f in c['uv'].values():
      a=np.array(f['uv']);s=np.array(f['uv_size']);x,y=np.floor(np.minimum(a,a+s)).astype(int);xx,yy=np.ceil(np.maximum(a,a+s)).astype(int);grid[max(0,y-2):yy+3,max(0,x-2):xx+3]=1
  put(n,compact(geom))
 for x in sx:assert not np.any(grid[sy-2:sy+side+2,x-2:x+side+2])
 for n in g.namelist():
  if pre+'textures/attachment/uv/' not in n:continue
  im=png(n);raw=np.array(im)
  for x,q in zip(sx,imgs):im.paste(q,(x,sy))
  assert np.array_equal(raw[grid],np.asarray(im)[grid])
  put(n,iby(im))
 return imgs
# Non-functional opaque art tokens, one painted skin per variant. The cap has no internal geometry.
# Each entry: bottom/top in the abstract artist coordinate system, radii, material key.
def bands(rare):
 if rare:
  return [(0,.15,.80,.92,'base'),(.15,.31,.92,.96,'rail'),(.31,.50,.96,.82,'base'),(.50,.94,.82,.85,'enamel'),(.94,2.30,.85,.80,'panel'),(2.30,2.65,.80,.90,'badge'),(2.65,2.95,.90,.63,'collar'),(2.95,3.14,.63,.68,'rail'),(3.14,4.17,.68,.39,'crown'),(4.17,4.47,.39,.32,'tip')]
 return [(0,.23,.84,.98,'base'),(.23,.42,.98,.98,'rail'),(.42,.55,.98,.86,'base'),(.55,1.12,.86,.86,'enamel'),(1.12,2.57,.86,.80,'panel'),(2.57,2.88,.80,.76,'badge'),(2.88,3.18,.76,.65,'collar'),(3.18,3.33,.65,.64,'rail'),(3.33,4.12,.64,.45,'crown'),(4.12,4.52,.45,.28,'tip')]
mats=[{'base':'#584a3a','rail':'#b3a68a','enamel':'#39666e','panel':'#c5a97b','badge':'#dcc39a','collar':'#746d5d','crown':'#c3b99b','tip':'#e4d8ba'},
{'base':'#343a41','rail':'#b36c37','enamel':'#784d36','panel':'#4f5962','badge':'#d78238','collar':'#41464c','crown':'#714b43','tip':'#e3ae71'}]
def rgb(hex): return np.array(tuple(bytes.fromhex(hex.lstrip('#'))))
K=8; tw=31;th=40; pitch=32;rowh=44;txsize=(256,512)
def arttex(rare):
 R=random.Random(47+int(rare));atlas=Image.new('RGBA',txsize);L=bands(rare);a=math.cos(math.pi/K)
 for j,(bt,tp,r0,r1,kind) in enumerate(L):
  for k in range(K):
   tile=Image.new('RGBA',(tw,th));d=ImageDraw.Draw(tile);base=rgb(mats[rare][kind]);light=[1.05,.9,.82,.84,.92,1.07,.97,.94][k]
   for y in range(th):
    ratio=(r1+(r0-r1)*y/(th-1))/max(r0,r1);l=max(0,int((1-ratio)*tw*.5-.10));r=tw-1-l
    for x in range(l,r+1):
     e=min(x-l,r-x); eg=.92 if e==0 else (1.05 if e<2 else 1);wear=1.08 if y<2 and e>2 else .87 if y==th-1 else 1
     rate=light*(.97+.07*math.cos((x/tw-.26)*3))*eg*wear+R.uniform(-.016,.016);tile.putpixel((x,y),(*np.clip(base*rate,0,255).astype('uint8'),255))
   if kind=='panel':
    # Tiny pad-printed marks, matte backing and restrained corner wear, only on selected outer facets.
    if k in (0,4):
     ink=('#4a4b4a' if not rare else '#e2d1ae')
     d.text((5,9),'E' if rare else 'K',font=font(17),fill=ink,stroke_width=0)
     d.line((5,30,21 if rare else 16,30),fill=ink,width=1);d.line((5,32,13,32),fill=ink,width=1)
    if k in (1,5):
     if rare:
      for t in (0,8):d.polygon([(6+t,23),(8+t,23),(14+t,13),(12+t,13)],fill='#e7a469')
     else:
      d.line((8,10,8,28),fill='#655b49',width=1);d.line((10,10,18,10),fill='#655b49',width=1)
    if k in (2,6):
     for t in range(5):d.rectangle((5+t*3,16,5+t*3,23+(t%2)*4),fill='#565653' if not rare else '#aaa18e')
   if kind=='enamel':
    if rare:
     for o in (4,15): d.polygon([(o,30),(o+5,30),(o+13,9),(o+8,9)],fill='#e4a15b')
    elif k in (0,2,4,6):
     d.polygon([(15,9),(21,20),(15,29),(9,20)],fill='#c1c1a1');d.polygon([(15,14),(18,20),(15,24),(12,20)],fill='#45656a')
   if kind=='badge' and k in (0,2,4,6):
    d.rectangle((9,13,21,15),fill='#5c4937');d.rectangle((9,21,16,23),fill='#5c4937')
   if kind=='crown':
    if k in (1,5):d.line((16,7,12,29),fill='#d0ba90' if not rare else '#e4a269',width=2)
   atlas.paste(tile,(k*pitch,j*rowh))
 # Three opaque enamel die-cut endcards, uniformly closed (decorative token glyph, not an interior).
 for k in range(3):
  a0=Image.new('RGBA',(60,60));d=ImageDraw.Draw(a0);rare=bool(rare)
  octa=lambda rad:[(29.5+rad*math.sin((i+.5)*math.tau/K),29.5+rad*math.cos((i+.5)*math.tau/K))for i in range(K)]
  # axis aligned side midpoints are along north/east/etc.
  d.polygon(octa(31.1),fill=('#c99e64' if not rare else '#b57c48')if k!=1 else ('#e4cf9e' if not rare else '#dca16c'))
  d.polygon(octa(27),fill=('#615441' if not rare else '#383e46')if k!=1 else ('#c5b89a' if not rare else '#ac7860'))
  if k==2: # illustrated flattened cap of spent cosmetic
   d.polygon(octa(23),fill='#83775f' if not rare else '#555c62');d.arc((11,11,48,48),176,310,fill='#b0a389' if not rare else '#99745c',width=2)
   d.line((19,33,26,27,32,30,39,22),fill='#383d3d',width=3);d.line((20,35,28,29),fill='#a29379',width=1)
  elif k==0:
   d.line((20,35,29,21,38,35),fill='#b8a17b' if not rare else '#be956e',width=2);d.line((24,34,29,27,34,34),fill='#b8a17b' if not rare else '#be956e',width=2)
  else:d.polygon([(30,18),(35,28),(30,39),(25,28)],fill='#9d917b' if not rare else '#825b51')
  atlas.paste(a0,(k*64,448))
 return atlas
def rounded(x):return [round(float(i),6) for i in x]
def uv(x,y,w,h):return {'uv':[x,y],'uv_size':[w,h]}
def geo(n,rare,spent):
 old=json.loads(g.read(pre+'geo_models/ammo/'+n+'.json'));doc=old['minecraft:geometry'][0];doc['description'].update(texture_width=256,texture_height=512);cs=doc['bones'][0]['cubes']=[];a=math.cos(math.pi/K);s=math.sin(math.pi/K);pieces=bands(rare)[:6 if spent else 10]
 for j,(b,t,ra,rb,kind) in enumerate(pieces):
  w=2*s*max(ra,rb); h=math.hypot(t-b,(rb-ra)*a); tilt=math.degrees(math.atan2((rb-ra)*a,t-b))
  for k in range(K):
   ang=k*math.tau/K;rr=(ra+rb)*a*.5;cx=rr*math.sin(ang);cy=(b+t)*.5;cz=rr*math.cos(ang);cs.append({'origin':rounded((cx-w*.5,cy-h*.5,cz-.001)),'size':rounded((w,h,.001)),'pivot':rounded((cx,cy,cz)),'rotation':rounded((tilt,math.degrees(ang),0)),'uv':{'south':uv(k*pitch,j*rowh,tw,th)}})
 def cap(y,r,face,k):
  # Square UV bounding box of outlined octagon is 2*apothem; artwork has 1.25px transparent border.
  half=r*a*60/57.5;cs.append({'origin':rounded((-half,y-(.001 if face=='up' else 0),-half)),'size':rounded((2*half,.001,2*half)),'uv':{face:uv(k*64,448,60,60)}})
 cap(0,pieces[0][2],'down',0);cap(pieces[-1][1],pieces[-1][3],'up',2 if spent else 1)
 return old
def conv(raw):
 raw=deepcopy(raw)
 for b in raw['minecraft:geometry'][0]['bones']:
  for c in b.get('cubes',[]):
   if not isinstance(c['uv'],list):continue
   u,v=c['uv'];x,y,z=c['size'];rr={'west':(u,v+z,z,y),'north':(u+z,v+z,x,y),'east':(u+z+x,v+z,z,y),'south':(u+2*z+x,v+z,x,y),'up':(u+z,v,x,z),'down':(u+z+x,v,x,z)};c['uv']={s:uv(*f)for s,f in rr.items()}
 return raw
def pose(n,fn):
 # All images are rasterized directly from the Bedrock mesh & game texture.
 m=json.loads(fn(pre+'geo_models/ammo/'+n+'.json'))
 tex=Image.open(io.BytesIO(fn(pre+'textures/ammo/'+n.replace('_shell','')+'.png'))).convert('RGBA')
 return list(tree_faces(conv(m),np.asarray(tex)))
def main():
 hud()
 for rare in (False,True):
  nm='k12_'+('eclipse' if rare else 'standard');tx=arttex(rare);texname=pre+'textures/ammo/'+nm+'.png';put(texname,iby(tx))
  for spent in (False,True):
   n=nm+('_shell' if spent else '');geo0=geo(n,rare,spent);put(pre+'geo_models/ammo/'+n+'.json',compact(geo0))
   bb=to_bbmodel(geo0,[OUT/texname],n);(SRC/(n+'.bbmodel')).write_bytes(compact(bb))
   if not spent:
    faces=pose(n,lambda n:(OUT/n).read_bytes());icon=render(faces,(.56,.39,.92),(112,112),margin=.88,ss=2,shadow=False).rotate(-30,resample=Image.Resampling.BICUBIC,expand=True);icon=icon.crop(icon.getbbox());icon.thumbnail((58,58),Image.Resampling.LANCZOS);slot=Image.new('RGBA',(64,64));slot.alpha_composite(icon,(int((64-icon.width)/2),int((64-icon.height)/2)));put(pre+'textures/ammo/'+nm+'_slot.png',iby(slot))
 print('Authored', len(list(x for x in OUT.rglob('*') if x.is_file())),'game asset overrides')
if __name__=='__main__':main()
