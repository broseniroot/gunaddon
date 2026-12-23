"""Generate original UV atlases: brush grain, tinted lenses, baked edge light, regional pixel camos and four-ray identity."""
from meshkit import *
from PIL import ImageFont,ImageDraw
from math import ceil
BASE={'rubber':'#323336','ribber':'#252627','poly':'#45484b','body':'#474c50','edge':'#676c70','panel':'#3e444a','lip':'#73787a','steel':'#444b50','silver':'#939a9e','black':'#292d30','brushed':'#64696c','knurl':'#494c50','heel':'#4d5458','amber':'#d4863c','cheek':'#4b4c50','check':'#36383a','ruler':'#44484a','crest':'#585d60','stripes':'#44484b','serial':'#373c40','screw':'#282e32','magazine':'#4d5358','groove':'#333a3e','mag_label':'#474c50','num':'#51575b','front_glass':'#5b3c27','back_glass':'#263941','white':'#ffffff','sleeve':'#000000','reticle':'#dcd2a7','dialprint':'#40474d','cloth_tab':'#685e4b'}
PAINT={'body','edge','panel','poly','lip','cheek','crest','stripes','ruler','num','serial'}
# Meridian treats negative space as its identity. Terrain marks are fictional vector contours, not a real map.
BASE.update({'armorface':'#595f5e','ceramic':'#a3a59c','prism_mark':'#424a49','body':'#42494a','panel':'#3b4141','edge':'#5e6667','lip':'#707777','poly':'#494c48','brushed':'#777c79','copper':'#b47e54','atlasplate':'#343c3d','atlassign':'#3d4646','scopechart':'#404745','magmap':'#303735','front_glass':'#79522e'})
PAINT.update({'atlasplate','atlassign','scopechart','armorface'})
def cartouche(im,face,kind,skin,seed):
 W,H=im.size
 if W<8 or H<3 or face not in ('west','east'):return im
 # Render with supersampling, then downsample into the actual UV. No decals are external files.
 SS=3;v=im.resize((W*SS,H*SS),Image.Resampling.NEAREST);q=ImageDraw.Draw(v);w,h=v.size
 pal={'graphite':('#b8b3a0','#7a837d','#5b6863','#b58158','#d9d7c5','#3a4442'),'taiga':('#a8a98a','#747b60','#5e6854','#baa27d','#d0c9a1','#404b36'),'night':('#bdcbd1','#6d8590','#54717d','#c18663','#e1e3dd','#334957')}[skin];txt,medium,low,copper,white,back=pal
 def stroke(pts,col,width=.48):q.line([(int(x*w),int(y*h))for x,y in pts],fill=col,width=max(1,round(width*SS)),joint='curve')
 def label(x,y,t,size,col,anch='lm'):
  f=ImageFont.truetype(FONT,max(5,round(h*size)));q.text((round(w*x),round(h*y)),t,font=f,fill=col,anchor=anch,stroke_width=0)
 def star(x,y,s):
  cx=x*w;cy=y*h;r=s*h;short=r*.60; inn=.19*r
  poly=[(cx,cy-r),(cx+inn*.64,cy-inn*.60),(cx+short,cy),(cx+inn*.72,cy+inn*.47),(cx,cy+r*.72),(cx-inn*.57,cy+inn*.48),(cx-short*.77,cy),(cx-inn*.67,cy-inn*.63)]
  q.polygon(poly,fill=copper);q.line([(cx,cy-r*.73),(cx,cy),(cx-short*.51,cy)],fill=white,width=max(1,SS//2))
 if kind in ('atlasplate','atlassign'):
  for n in range(6):
   # Asymmetric, nested, hand-shaped horizon contours. Artwork clipped to a recessed tile.
   pts=[];rad=.078+n*.09
   for t in np.linspace(0,math.tau,128):
    vign=1+.125*math.sin(3*t+.40)+.107*math.cos(5*t-1.10)+.070*math.sin(7*t+.5)
    px=.287+rad*.88*vign*math.cos(t)+.065*math.sin(t*2)+.016*n
    py=.53+rad*1.74*vign*math.sin(t)+.06*math.cos(2*t+.2)
    pts.append((px,py))
   for i in range(1,len(pts)):
    x,y=pts[i];x0,y0=pts[i-1]
    if .037<x<.59 and .07<y<.91 and .037<x0<.59 and .07<y0<.91:stroke([pts[i-1],pts[i]],medium if n%2==0 else low,.48 if n%2 else .79)
  # Three ivory route witness points, only the small enamel medallion; the asymmetric crest is off centre.
  stroke([(.12,.72),(.256,.56),(.408,.66)],txt,.67)
  for xx,yy in ((.12,.72),(.256,.56),(.408,.66)):q.ellipse((int(w*xx)-2,int(h*yy)-2,int(w*xx)+2,int(h*yy)+2),fill=white)
  star(.305,.345,.32)
  stroke([(.594,.14),(.568,.79)],copper,.62);label(.633,.38,'КСВ–12'if kind=='atlasplate'else'ПОЛЯРИС',.26,white);label(.634,.66,'БЕЛЫЙ СЛЕД'if kind=='atlasplate'else'M · 017',.135,txt)
  stroke([(.630,.83),(.855,.83)],medium,.42);stroke([(.866,.83),(.913,.83)],copper,.63)
  # A few reflected nicks on the enamel; distinct wear per finish rather than random neon noise.
  for n in range({'graphite':3,'taiga':7,'night':2}[skin]):
   x=.067+(.1245*n+.023)% .48; y=.1+(.144*n+.55)% .81;stroke([(x,y),(x+.018,y-.025)],txt,.31)
 elif kind=='magmap':
  for j in range(5):
   x=.22+j*.123;stroke([(x,.26),(x+.065,.62)],txt if j<3 else medium,.9)
  stroke([(.21,.75),(.76,.75)],medium,.5)
 elif kind=='prism_mark':
  stroke([(.31,.26),(.77,.26),(.74,.37),(.31,.7),(.31,.26)],txt,.70);stroke([(.39,.65),(.68,.39)],copper,.59)
 elif kind=='scopechart':
  label(.13,.48,'СЕВЕР / 24',.34,white);stroke([(.62,.55),(.89,.55)],low,.34)
  for j in range(4):x=.70+j*.05;stroke([(x,.41),(x,.51)],txt,.41)
 return v.resize((W,H),Image.Resampling.LANCZOS)
def rgb(c):return np.fromiter(bytes.fromhex(c[1:]),dtype=float)
try: FONT='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf';ImageFont.truetype(FONT,8)
except:FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def tile(d,k,lab,c,m,face,W,H,skin):
 seed=13+sum((i+1)*ord(t) for i,t in enumerate(k+lab+face))%14563;rng=np.random.default_rng(seed); y,x=np.mgrid[:H,:W];X=(x+.5)/W;Y=(y+.5)/H
 base=np.broadcast_to(rgb(BASE[m]),(H,W,3)).copy()
 # Voxel-space camo samples continuous projected scene coordinates; no reference-image pixels.
 orig=np.array(c['origin']);size=np.array(c['size']); idx=FACE_IDS[face];v=orig+VERTS[idx]*size; coord=v[0,None,None,:]+X[:,:,None]*(v[1]-v[0])+Y[:,:,None]*(v[3]-v[0]); zz=(coord[:,:,2]);yy=coord[:,:,1];xx=coord[:,:,0]
 if d.scope: zz+=24-.62*39;yy+=7.1+.62*2.98
 if skin!='graphite' and m in PAINT:
    if skin=='taiga':p=np.array([[75,80,62],[93,97,68],[60,67,52],[111,96,69],[54,57,51],[113,110,83]],float)
    else:p=np.array([[192,199,201],[208,210,210],[166,178,185],[62,78,102],[43,56,78],[127,143,156]],float)
    gx=np.floor(zz*2)/2;gy=np.floor(yy*1.8)/1.8;gz=np.floor(xx*1.7)/1.7
    a=np.sin(gx*.44+gy*.71+.39*gz)+.40*np.sin(.94*gx-gy*.43)+.23*np.cos(gy*2.2+gx*.81)
    if skin=='night':
       # bold slanted expedition stripes broken by smaller pixels
       diag=((gx+.73*gy+1.44*np.sin(gy*1.5+gx*.22))%16); indexes=np.where(diag<3.2,np.where(a>.35,4,3),np.where(a>1.,5,np.where(a>.52,2,np.where(a<-.7,1,0))))
    else:indexes=np.where(a>1.10,4,np.where(a>.59,3,np.where(a>-.10,0,np.where(a>-.8,1,np.where(a>-1.15,2,5)))))
    base=p[indexes]+(rgb(BASE[m])-rgb(BASE['body']))[None,None,:]*.41
 if skin=='taiga' and k=='fore' and m in PAINT:
    band=(((zz+9.8+yy*.30)%7.0)<.83)&(zz< -9)&(zz>-18); woven=(np.sin(zz*18+yy*7)*5+np.sin(xx*20+yy*21)*4)
    base=np.where(band[:,:,None],np.array([95,92,65])+woven[:,:,None],base)
 if m=='cloth_tab':
    base[:]=[93,85,66] if skin=='graphite' else [81,82,58] if skin=='taiga' else [106,111,123]
    weave=np.where((x+y)%3==0,9,-3)+np.where((2*x-y)%4==0,-7,0);base+=weave[:,:,None]
 if m in ('front_glass','back_glass'):
    # Flat octagonal optics: thin honey-toned coatings by day, cold glass on the winter finish only.
    px=(X-.5)*2;py=(Y-.5)*2;rr=np.sqrt(px**2+py**2);gl=np.exp(-((px+.35)**2/.18+(py+.33)**2/.20))
    edge=np.exp(-((np.maximum(abs(px),abs(py))+.31*np.minimum(abs(px),abs(py))-.89)/.075)**2)
    if skin=='night':pal=((20,39,54),(41,80,98),(157,195,210))
    elif skin=='taiga':pal=((38,39,27),(76,76,37),(171,153,80))
    else:pal=((39,31,26),(100,69,38),(199,156,101))
    if m=='back_glass':pal=(tuple(int(v*.70)for v in pal[0]),tuple(int(v*.57)for v in pal[1]),tuple(int(v*.78)for v in pal[2]))
    reflection=np.exp(-((py+.55*px+.21)/.067)**2)*np.exp(-((px+.40)/.46)**2)
    base=np.array(pal[0])+(.38+.21*(1-np.minimum(rr,1.0))+gl*.58)[:,:,None]*np.array(pal[1])+(edge*.35+reflection*.32)[:,:,None]*np.array(pal[2])
 noise=rng.standard_normal((H,W))*(1.35 if m not in ('black','rubber') else 1.10)
 if m in ('body','brushed','silver','steel','magazine','crest','num','edge','panel'):noise+=rng.normal(0,1.3,(H,1));noise+=(np.sin(zz*6+yy*.42)*.78)
 if m in ('knurl','check','ribber'):noise+=np.where((np.floor(x*.7)+np.floor(y*.9))%4==0,-8,0);noise+=np.where((x+y*1.8)%6<1.6,5,0)
 if m not in ('front_glass','back_glass','reticle','sleeve','white'):
    rim=np.minimum(np.minimum(x,W-1-x),np.minimum(y,H-1-y));noise+=np.where(rim<.5,5,0)+np.where((y==H-2)&(H>6),-2,0)
    # Broken, narrow exterior edge wear, deliberately restrained.
    if min(W,H)>6:noise+=np.where((rim<1)&(rng.uniform(size=(H,W))>.74),11,0)
 base=np.clip(base+noise[:,:,None],0,255).astype('uint8');im=Image.fromarray(base).convert('RGBA'); dr=ImageDraw.Draw(im)
 if face in ('east','west') and m in ('crest','stripes','serial','mag_label','ruler','num') and W>=9 and H>=3:
    if m=='crest':
       sx=W*(.37 if face=='west' else .63);sy=H*.51;rx=min(W*.17,H*.34);ry=H*.44;col='#e49549' if skin!='night' else '#cf7b39'
       dr.polygon([(sx,sy-ry),(sx+.22*rx,sy-.28*ry),(sx+rx,sy),(sx+.24*rx,sy+.19*ry),(sx,sy+ry),(sx-.20*rx,sy+.22*ry),(sx-rx,sy),(sx-.18*rx,sy-.24*ry)],fill=col)
       dr.line((sx,sy-ry*.64,sx,sy+ry*.45),fill='#efd2a3',width=1)
       dr.ellipse((2,H-4,3,H-3),fill='#2f3639');dr.ellipse((W-5,1,W-4,2),fill='#32393b')
    if m=='stripes':
       for n in (0,1):
        i=(.27+.30*n)*W; ww=max(2,W*.11);dr.polygon([(i,0),(i+ww,0),(i-H*.69+ww,H),(i-H*.69,H)],fill='#c98949')
    if m=='ruler':
       for i in range(2,W-2,3):dr.line((i,0,i,1+(i%2)),fill='#8b8b79')
    if m in ('serial','mag_label','num'):
       text={'serial':'K P / 0 1 7','mag_label':'05','num':'12'}[m];f=ImageFont.truetype(FONT,max(5,min(H-2,int(W/(.55*len(text))))));dr.text((W/2,H/2),text,font=f,anchor='mm',fill=('#b3aca0' if skin!='night' else '#e3e7e3'))
 if m in ('front_glass','back_glass'):
    mask=((np.maximum(abs(px),abs(py))+.15*np.minimum(abs(px),abs(py)))<1.).astype(np.uint8)*255;im.putalpha(Image.fromarray(mask))
 if m=='dialprint':
    im=Image.new('RGBA',(W,H));dr=ImageDraw.Draw(im);cx=(W-1)/2;cy=(H-1)/2;rad=.47*min(W,H)
    dr.ellipse((cx-rad,cy-rad,cx+rad,cy+rad),fill='#4c5155',outline='#747676',width=1);rr=rad*.77
    dr.ellipse((cx-rr,cy-rr,cx+rr,cy+rr),fill='#363a3d',outline='#555c60',width=1)
    dr.line((cx,cy-rr*.83,cx,cy-rr*.30),fill='#d99856',width=max(1,W//19))
    for i in range(1,13):
      phi=i*np.pi/6
      dr.line((cx+math.sin(phi)*rad*.84,cy+math.cos(phi)*rad*.84,cx+math.sin(phi)*rad*.96,cy+math.cos(phi)*rad*.96),fill='#adb0a7')
 if m in ('atlasplate','atlassign','magmap','scopechart','prism_mark'):im=cartouche(im,face,m,skin,seed)
 if m=='reticle':
    im=Image.new('RGBA',(W,H));dr=ImageDraw.Draw(im);cx,cy=W//2,H//2; ink=(37,40,38,236);lt=(190,198,177,205);acc=(222,155,66,236)
    # Fictional polar-star game reticle; no calibrated measurements, scales or unit conversions.
    for sign in (-1,1):
      dr.line((cx+sign*W*.45,cy,cx+sign*W*.10,cy),fill=ink,width=max(2,W//75));dr.line((cx+sign*W*.18,cy,cx+sign*W*.032,cy),fill=lt,width=1)
      dr.line((cx,cy+sign*H*.38,cx,cy+sign*H*.035),fill=ink,width=1)
      for ix in range(1,5):
       pos=round(cx+sign*ix*W*.055);dr.line((pos,cy-2,pos,cy+2),fill=lt,width=1)
    dr.polygon([(cx,cy-4),(cx+1,cy-1),(cx+3,cy),(cx+1,cy+1),(cx,cy+4),(cx-1,cy+1),(cx-3,cy),(cx-1,cy-1)],fill=acc)
    for i in range(1,4):g=int(W*.025*i);py=cy+int(H*.065*i);dr.line((cx-g,py,cx+g,py),fill=lt,width=1)
 return im
def unwrap(d):
 fs=[]
 for k,lab,c,m,hi,only in d.parts:
    faces=only if only else FACES
    for face in faces:
       a=np.array(c['size']); sx,sy={'north':(a[0],a[1]),'south':(a[0],a[1]),'east':(a[2],a[1]),'west':(a[2],a[1]),'up':(a[0],a[2]),'down':(a[0],a[2])}[face]
       special=hi and face in ('east','west')
       sc=(8.7 if m in ('atlasplate','atlassign') else 6.4 if m in ('scopechart','magmap') else 5.0) if special else 2.55
       W=max(2,ceil(sx*sc));H=max(2,ceil(sy*sc));W,H=(128,128) if m=='reticle' else (64,64) if m in ('front_glass','back_glass') else (32,32) if m=='dialprint' else (W,H)
       fs.append((W,H,k,lab,c,m,face))
 # Row bins sorted by height, padding prevents neighboring UVs at atlas edges.
 for sz in (256,512,768,1024):
    bins=[]; coords=[];max_y=0
    for W,H,k,lab,c,m,f in sorted(fs,key=lambda a:-a[1]):
       placed=False
       for j,(x,y,h) in enumerate(bins):
          if x+W+2<=sz and H+2<=h:
             coords.append((x+1,y+1,W,H,k,lab,c,m,f));bins[j]=(x+W+2,y,h);placed=True;break
       if not placed:
          if max_y+H+2>sz or W+2>sz:break
          coords.append((1,max_y+1,W,H,k,lab,c,m,f));bins.append((W+2,max_y,H+2));max_y+=H+2
    if len(coords)==len(fs):break
 else:raise RuntimeError('Atlas overflow')
 for x,y,W,H,k,lab,c,m,f in coords:c.setdefault('uv',{})[f]={'uv':[x,y],'uv_size':[W,H]}
 return sz,coords
def paint(d,sz,coords,path,skin):
 im=Image.new('RGBA',(sz,sz),(49,52,52,255))
 for x,y,W,H,k,lab,c,m,f in coords:
    ti=tile(d,k,lab,c,m,f,W,H,skin)
    im.paste(ti,(x,y))
    im.paste(ti.crop((0,0,1,H)),(x-1,y));im.paste(ti.crop((W-1,0,W,H)),(x+W,y))
    im.paste(ti.crop((0,0,W,1)),(x,y-1));im.paste(ti.crop((0,H-1,W,H)),(x,y+H))
 im.save(path,optimize=True)
