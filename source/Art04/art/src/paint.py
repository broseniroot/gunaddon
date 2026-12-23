"""Hand-authored masks, type, decals, surface treatments and five palettes for the 047 UV atlas.
Clipped and stochastic wear is a supporting paint layer; the markings and panel art are placed by hand."""
from prop import *
from mark047 import LABELS
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
import numpy as np,random
SKINS={'object':('',(214,208,195),(52,54,60),(215,137,37),(163,75,32),(234,151,38)),'white':('_white',(225,230,229),(49,65,74),(117,158,173),(123,96,65),(179,208,211)),'dark':('_dark',(74,79,90),(47,52,65),(108,124,130),(83,74,67),(145,194,202)),'rust':('_rust',(164,135,81),(61,62,59),(231,179,51),(153,75,44),(226,147,41)),'solar':('_solar',(50,47,48),(34,34,41),(171,126,77),(135,81,44),(193,135,57))}
NAMES=['ceramic','ceramic_edge','ceramic_shadow','graphite','metal','rubber','titan','amber','copper','copper_lit','copper_dark','glass','serial','white']
def rgb(c,s=1,off=0):return tuple(max(0,min(255,round(x*s+off))) for x in c)
def ff(sz,bold=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',sz)
def make_atlas(skin,st='needle',layers=False):
 suff,ce,gr,am,cu,gl=SKINS[skin];mat={'ceramic':ce,'ceramic_edge':rgb(ce,1.06,3),'ceramic_shadow':rgb(ce,.81),'graphite':gr,'metal':rgb(gr,.76),'rubber':rgb(gr,.57,1),'titan':rgb(ce,.54,12),'amber':am,'copper':cu,'copper_lit':rgb(cu,1.19,8),'copper_dark':rgb(cu,.69),'glass':gl,'white':(255,255,255),'serial':rgb(gr,.70)}
 A=Image.new('RGBA',(512,512),(0,0,0,0));R=random.Random(4722);vtop=0
 # Front/obverse plate UV chart in the drawing's own orthographic coordinates.
 for side in (0,1):
  coat=Image.new('RGB',(1254,410),ce);d=ImageDraw.Draw(coat)
  for i in range(11):
   cf=rgb(ce,1-i*.011);d.rectangle((0,228+i*16,1254,248+i*16),fill=cf)
  # Inset structural facets; completely original authored pigment, not sampled from images.
  for xy,delta in [([(69,228),(91,248),(96,272),(91,347),(83,363),(71,357)],.78), ([(109,372),(207,310),(207,316),(126,386),(91,388)],.82), ([(222,309),(288,308),(278,326),(212,326)],.76), ([(325,273),(464,267),(478,274),(473,285),(326,287)],.81), ([(586,274),(647,274),(658,284),(641,291),(592,289)],.86), ([(674,270),(727,269),(742,260),(820,261),(823,276),(738,281),(710,291),(665,287)],.86), ([(893,265),(930,264),(942,252),(972,251),(967,272),(951,280),(889,280)],.81)]:
   d.polygon(xy,fill=rgb(ce,delta))
  # Distinct stock label & original manufacturer stencil; option skin changes material, not the shape.
  d.polygon([(305,244),(344,244),(282,322),(242,322)],fill=am)
  d.line([(303,245),(338,245)],fill=rgb(am,1.18),width=3)
  for u in (75,228,501,665,819,962):d.line((u,223,u+2,233),fill=rgb(ce,.66),width=2)
  d.line([(86,272),(124,272),(142,279),(165,279),(190,288)],fill=rgb(ce,.90),width=3)
  for x in (65,106,175,277,391,489,512,630,686,750,824,954,971):
   y=256 if x<490 else 216 if x<640 else 263;d.ellipse((x-2,y-2,x+2,y+2),fill=rgb(ce,.6)); d.line((x-1,y+1,x+1,y-1),fill=rgb(ce,.85))
  # Original eighth-point polar star.
  for radius,factor in [(16,.55),(11,.23)]:
   points=[]
   for i in range(16):
    a=-pi/2+i*pi/8; defr=radius if i%4==0 else radius*.78 if i%2==0 else radius*factor;points.append((191+cos(a)*defr,266+sin(a)*defr))
   d.polygon(points,fill=rgb(am,.80 if radius==16 else 1.14))
  def label(x,y,txt,sz,fill,bold=False,wide=1.):
   fo=ff(sz,bold);w=round(fo.getlength(txt))+7;v=Image.new('RGBA',(w,sz+10));dd=ImageDraw.Draw(v);dd.text((2,-1),txt,fill=fill,font=fo,stroke_width=0); v=v.resize((max(1,round(w*wide)),sz+10));v=ImageOps.mirror(v) if side else v
   coat.paste(v,(x,y),v)
  # Crescent badge, not a simple full-moon decal. Matte paint, flipped orientation on reverse.
  d.ellipse((526,216,568,258),fill=rgb(gr,.61));d.ellipse((539 if not side else 518,220,574 if not side else 553,252),fill=ce)
  if skin=='white':
   for i in range(100):
    u=R.randrange(25,978);v=R.randrange(201,397);d.rectangle([u,v,u+R.randrange(4,30),v+R.randrange(3,8)],fill=rgb(ce,.93))
  if skin=='rust':
   for (u,v) in [(815,271),(970,246),(83,319),(599,286),(220,314),(291,273),(385,276),(520,211)]:
    for i in range(9):
     x=u+R.gauss(0,6);y=v+R.gauss(0,3);d.ellipse((x,y,x+R.randrange(2,6),y+R.randrange(1,4)),fill=(108,69,45))
  if skin=='solar':
   d.ellipse((528,218,567,257),outline=am,width=3);d.arc((522,211,572,262),154,255,fill=rgb(am,.8),width=2);label(707,239,'АРХИВ / 047',6,am,True)
  # restrained contact wear in painted corners and thin scratches, authored hotspots.
  for u,v in [(65,229),(74,344),(122,375),(153,277),(203,303),(260,316),(323,269),(396,252),(475,277),(516,209),(585,279),(636,222),(663,264),(720,276),(820,260),(891,270),(965,246),(970,231),(969,260)]:
   for _ in range(10 if skin!='rust' else 19):
    x=u+R.gauss(0,8);y=v+R.gauss(0,3);l=R.randint(1,5);d.line((x,y,x+l,y-R.random()*2),fill=rgb(ce,R.choice([.58,.72,1.12])),width=R.choice([1,1,2]))
  # Resize to a 502 × 164 painted side island. Do not repaint outside the prop.
  a=np.array(coat).astype(float);rr=np.random.default_rng(47+side);a+=rr.normal(0,1.8,(410,1254,1));layer=Image.fromarray(np.clip(a,0,255).astype('uint8')).resize((502,164),Image.Resampling.LANCZOS)
  A.paste(layer,(2,side*165))
 # A second paint chart is dedicated to dark parts: machined shoulder shell, polymer panels,
 # rubber mouldings, drybrushing and markings, never repurposing reference photograph pixels.
 dark=Image.new('RGB',(1254,410),gr);dd=ImageDraw.Draw(dark)
 def block(poly,c):dd.polygon(poly,fill=c)
 def ln(pts,c,w=2):dd.line(pts,fill=c,width=w,joint='curve')
 def reg(x,y,X,Y,m,outline=None,w=1):dd.rectangle((x,y,X,Y),fill=m,outline=outline,width=w)
 # Hard bevel / shoulder pad. Segmented edge reads separately from the polymer.
 reg(15,195,81,400,rgb(gr,.66));reg(26,201,51,389,rgb(gr,.85));reg(49,207,58,386,rgb(gr,1.19));reg(62,218,76,381,rgb(gr,.61))
 for y in range(219,385,19):
  reg(18,y,45,y+7,rgb(gr,.56));ln([(17,y-1),(44,y-1)],rgb(gr,1.16),2)
 # Pad surfaces are original hand-painted compound panels rather than a repeated square material.
 block([(78,203),(93,187),(234,187),(248,198),(244,213),(231,215),(215,238),(89,238),(80,229)],rgb(gr,1.08))
 block([(83,202),(94,189),(233,188),(239,194),(223,200),(126,203)],rgb(gr,1.36))
 block([(83,225),(216,226),(230,211),(242,208),(234,221),(216,241),(90,240)],rgb(gr,.75))
 ln([(94,191),(180,190),(198,190)],rgb(gr,1.49),2)
 for x in (114,199):
  ln([(x+4,191),(x,199),(x-1,225)],rgb(gr,.63),3);ln([(x+7,191),(x+4,199),(x+2,220)],rgb(gr,1.23),2)
 # Magazine ribs: bevel highlight, shadow trench, service index, floorplate.
 reg(474,277,590,363,rgb(gr,.75));reg(478,285,583,297,rgb(gr,.59));reg(486,302,579,350,rgb(gr,1.02));reg(484,351,583,359,rgb(gr,1.16))
 for x in (489,518,552,574):
  reg(x,303,x+3,349,rgb(gr,.58));ln([(x+4,304),(x+4,348)],rgb(gr,1.32),1)
 ln([(485,354),(577,354)],rgb(gr,1.55),2);reg(481,359,581,364,rgb(gr,.68))
 # Grip original diamond rub and raised spine / front notches.
 block([(323,278),(377,281),(375,298),(362,320),(349,373),(301,380),(298,369)],rgb(gr,.76))
 block([(335,291),(365,294),(358,309),(351,324),(341,369),(312,372),(319,342)],rgb(gr,1.19))
 for y in range(307,365,7):
  x=int(330-(y-307)*.286);ln([(x,y),(x+11,y+5)],rgb(gr,.92),1);ln([(x+7,y+4),(x+13,y-1)],rgb(gr,.95),1)
 reg(295,377,368,392,rgb(gr,.87));reg(297,383,346,390,rgb(gr,1.22));ln([(298,379),(366,379)],rgb(gr,1.36),2)
 # Traditional faceted knob with six visible planes / tonal variation in the dark areas.
 for c,poly in [(rgb(gr,.73),[(400,287),(406,278),(427,275),(440,288),(438,302),(426,313),(407,311),(398,301)]),(rgb(gr,1.49),[(401,288),(409,279),(423,279),(418,286),(407,293)]),(rgb(gr,1.18),[(419,286),(425,279),(435,285),(437,297),(428,297)]),(rgb(gr,1.01),[(406,293),(418,286),(427,297),(420,304),(408,305)]),(rgb(gr,.64),[(407,305),(420,304),(429,299),(437,296),(434,306),(425,312),(410,312)])]:block(poly,c)
 # Geometry trim slots, butt liner, fore module and carbon stock. No real mechanisms depicted.
 for u,v,uu,vv in [(98,281,188,294),(104,354,117,362),(330,224,375,238),(371,207,505,216),(471,279,711,289),(689,281,973,294)]:
  reg(u,v,uu,vv,rgb(gr,.73));ln([(u,v),(uu,v)],rgb(gr,1.32),2)
 # Main raised fore central bridge and cold-grey rail tracks. Casing on knob remains worn, not glossy.
 reg(981,225,1164,251,rgb(gr,.84));reg(990,226,1164,231,rgb(gr,1.16));ln([(998,228),(1128,228)],rgb(gr,1.44),2)
 reg(1164,219,1240,257,rgb(gr,.79));reg(1169,218,1234,223,rgb(gr,1.34))
 for xx in (1188,1209,1228):reg(xx,227,xx+9,246,rgb(gr,.37));ln([(xx,248),(xx+9,248)],rgb(gr,1.2),2)
 # Volumetric studio relief, stochastic matter is subtle and deterministic.
 ar=np.array(dark).astype(float);ar+=np.random.default_rng(947).normal(0,1.7,(410,1254,1));layer=Image.fromarray(np.uint8(np.clip(ar,0,255))).resize((502,164),Image.Resampling.LANCZOS);A.paste(layer,(2,165))
 # 16 authored material swatches, 45x34 each; edge grime, tooling and local highlights generated over hand colors.
 for i,m in enumerate(NAMES):
  ox=2+(i%10)*50; oy=332+(i//10)*39;w=46;h=35;base=np.asarray(mat[m]);Y,X=np.mgrid[:h,:w];edge=np.minimum.reduce([X,w-1-X,Y,h-1-Y]);rng=np.random.default_rng(4700+i)
  ao=np.clip(edge/4,0,1);illum=(-.060*(1-ao)-.042*(Y/h)+.046*(Y==1)+.035*(X==1));noise=rng.normal(0,1.4 if m!='rubber' else 1.8,(h,w));track=np.sin(Y*1.9)*.9 if m in ('titan','metal') else ((X%5==0)&(Y%4<2))*1.4 if m=='rubber' else 0
  arr=base[None,None,:]*(1+illum[:,:,None])+(noise+track)[:,:,None];sq=Image.fromarray(np.clip(arr,0,255).astype('uint8'));dd=ImageDraw.Draw(sq)
  if m not in ('glass','white'):
   for _ in range(8 if m in ('metal','graphite','titan') else 4):
    x=R.randint(1,44);y=R.choice([1,2,32,33]);dd.line((x,y,min(44,x+R.randint(1,4)),y),fill=rgb(mat[m],1.16,5))
  if m=='white':dd.rectangle((0,0,45,34),fill=(255,255,255))
  A.paste(sq,(ox,oy))
 # Dedicated hand-painted neutral, series and eclipse indicators. Round/square shapes in texture maintain design at scale.
 dd=ImageDraw.Draw(A)
 for idx,mode in enumerate(('needle','echo','eclipse')):
  u=2+idx*53;v=419;dd.rectangle((u,v,u+50,v+50),fill=(0,0,0,0));shell=rgb(gr,.65)
  if mode=='echo':
   dd.rounded_rectangle((u+2,v+10,u+48,v+40),radius=3,fill=rgb(ce,.5),outline=rgb(ce,1.06),width=1);dd.rectangle((u+5,v+13,u+45,v+36),fill=shell)
   for x in [u+10,u+29]:dd.rectangle((x,v+18,x+10,v+30),fill=rgb(am,1.12));dd.rectangle((x+2,v+20,x+7,v+27),fill=rgb(gl,1.12))
  else:
   dd.ellipse((u+1,v+1,u+49,v+49),fill=rgb(ce,.45),outline=rgb(ce,1.08),width=2)
   dd.ellipse((u+4,v+4,u+46,v+46),fill=shell,outline=rgb(gr,1.3),width=1)
   if mode=='needle':dd.rectangle((u+8,v+24,u+42,v+27),fill=(219,231,228))
   else:dd.ellipse((u+7,v+7,u+43,v+43),outline=am,width=6)
 # Scope glass island faceted amber interior, painted rings intentionally not glowing.
 u,v=172,421; yy,xx=np.mgrid[0:52,0:52];x=(xx-24)/25;y=(yy-27)/25;rr=np.sqrt(x*x+y*y); k=.39+.64*(1-np.clip(rr,0,1))+.15*np.exp(-((x-.1)**2+(y+.25)**2)/.3);k+=((xx//7+yy//9)%3-.8)*.026
 pix=np.clip(np.array(gl)[None,None,:]*k[:,:,None],0,255).astype('uint8');A.paste(Image.fromarray(pix),(u,v))
 # Receiver reverse face display masks; runtime HUD provides live numbers, placeholder text never numeric fiction.
 for i,(m,g) in enumerate((('NEEDLE','—'),('ECHO','▪▪'),('ECLIPSE','○'))):
  u=242;v=411+i*31;dd.rounded_rectangle((u,v,u+94,v+28),radius=3,fill=(23,25,28),outline=rgb(ce,.51),width=2);dd.text((u+4,v+2),'KSV-12   /   047',font=ff(7,True),fill=rgb(ce,.70));dd.text((u+4,v+11),m,font=ff(13,True),fill=(159,207,210) if i==0 else am)
 # Transparent crosshair outside center. Native mask controls its actual visibility.
 cx,cy=429,443;dd.line((cx-29,cy,cx-4,cy),fill=(190,216,222,210),width=1);dd.line((cx+4,cy,cx+29,cy),fill=(190,216,222,210),width=1);dd.line((cx,cy-29,cx,cy-4),fill=(190,216,222,210),width=1);dd.line((cx,cy+4,cx,cy+29),fill=(190,216,222,210),width=1)
 for j in (-21,-14,-7,7,14,21):dd.line((cx+j,cy-2,cx+j,cy+2),fill=(171,194,199,200));dd.line((cx-2,cy+j,cx+2,cy+j),fill=(171,194,199,200))
 dd.point((cx,cy),fill=(232,157,66,230))
 for j,m in enumerate(NAMES):
  xx=4+j*35;yy=477;co=mat[m];hh=15;offset=8
  dd.polygon([(xx+offset,yy),(xx+30-offset,yy),(xx+30,yy+offset),(xx+30,yy+30-offset),(xx+30-offset,yy+30),(xx+offset,yy+30),(xx,yy+30-offset),(xx,yy+offset)],fill=co)
 # A six-facet hand-painted control-end detail.
 u,v=489,479;dd.polygon([(u+5,v),(u+15,v),(u+20,v+5),(u+20,v+15),(u+14,v+20),(u+5,v+20),(u,v+14),(u,v+6)],fill=rgb(gr,.90))
 dd.polygon([(u+5,v),(u+15,v),(u+15,v+5),(u+9,v+10),(u+1,v+6)],fill=rgb(gr,1.35));dd.polygon([(u+19,v+7),(u+19,v+14),(u+14,v+19),(u+9,v+10)],fill=rgb(gr,.64))
 # 3D text is rendered by TaCZ above the plain glass. The art fallback only shows a micro-printed model mark in its fixed top bezel.
 dd.rectangle((420,168,509,224),fill=(13,18,21));dd.rectangle((422,170,507,222),outline=rgb(gr,.65),width=1)
 for iy in range(174,221,4):dd.line((425,iy,505,iy),fill=(15,21,24))
 dd.line((425,173,445,173),fill=(31,46,50))
 for key,txt,bn,pu,pv,xx,ww,hh,(u,v,w,h) in LABELS:
  sz=h if key=='047' else h-3;f=ff(sz,True);bb=ImageDraw.Draw(Image.new('L',(1,1))).textbbox((0,0),txt,font=f)
  pix=Image.new('RGBA',(bb[2]-bb[0]+4,bb[3]-bb[1]+4),(0,0,0,0));dr=ImageDraw.Draw(pix);dr.text((2-bb[0],2-bb[1]),txt,font=f,fill=(rgb(am,1.45,17) if skin in ('solar','dark') else rgb(gr,.58))+(255,))
  pix=pix.resize((w,h),Image.Resampling.LANCZOS);dd.rectangle((u-1,v-1,u+w,v+h),fill=(0,0,0,0));A.paste(pix,(u,v))
 from relief047 import surface
 return surface(A,skin,SKINS[skin])
def uv_for(mode):
 def inner(b,n,c,m,s,tile,vis):
  u,v,x,l,h,w=s; out={};idx=['needle','echo','eclipse'].index(mode)
  if b=='scope_eyepiece' and n=='Rear stepped ring endface south':return {}  # Rear look-through cosmetic cap was occluding the actual amber artwork
  for f in vis or ('north','east','south','west','up','down'):
   if isinstance(tile,tuple) and tile[0]=='label': a,b0,sx,sy=next(j[-1]for j in LABELS if j[0]==tile[1])
   elif isinstance(tile,tuple) and tile[0]=='cap': a,b0,sx,sy=4+NAMES.index(tile[1])*35,477,30,30
   elif tile=='knob':a,b0,sx,sy=489,479,20,20
   elif isinstance(tile,tuple) and tile[0]=='glass' and f in ('south','north'):
    _,y0,wr=tile; ww=48*wr; xx=198-ww*.5;yy=447+24*y0;sy=50*h/(h*7);a,b0,sx,sy=xx,yy-sy*.5,ww,sy
   elif tile=='mode' and f in ('east','west'):
    a,b0,sx,sy=2+idx*53,419,50,50
   elif tile=='display' and f in ('east','west'):
    a,b0,sx,sy=420,168,89,56
   elif tile=='reticle':a,b0,sx,sy=397,411,64,64
   elif f in ('east','west') and m in ('graphite','metal','rubber') and b in ('stock','cheek_rest','buttpad','grip','magazine','trigger','bolt_handle','muzzle','receiver','forearm','bipod_root') and (not c.get('rotation') or max(map(abs,c['rotation']))<.1):
    a,b0,sx,sy=2+(u-l*.5)*.4,165+(v-h*.5)*.4,l*.4,h*.4
    if f=='west':a+=sx;sx=-sx
   elif tile=='side' and f in ('east','west') and m.startswith('ceramic'):
    a,b0,sx,sy=2+(u-l*.5)*.4,(v-h*.5)*.4+0,l*.4,h*.4
    if f=='west':a+=sx;sx=-sx
   else:
    mi=NAMES.index(m) if m in NAMES else 3;ox=2+mi%10*50;oy=332+mi//10*39
    a,b0,sx,sy=ox+.3,oy+.3,45.3,34.3
   out[f]={'uv':[round(a,3),round(b0,3)],'uv_size':[round(sx,3),round(sy,3)]}
  return out
 from relief047 import uv_ext
 return uv_ext(inner)
