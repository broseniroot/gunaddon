"""CPU-side visualization of serialized game rig & TaCZ clip keyframes. No game screenshots simulated."""
from build import *
from meshkit import transform
from PIL import ImageFilter
from copy import deepcopy
from functools import lru_cache
from math import radians,tan
import io
AN=json.loads((PACK/'animations/polaris.animation.json').read_text())['animations']
def sample(clip,t):
 def ev(a):
  if isinstance(a,list): return np.asarray(a,dtype=float)
  seq=sorted((float(x),np.asarray(y,float)) for x,y in a.items())
  if t<=seq[0][0]:return seq[0][1]
  for (a,x),(b,y) in zip(seq,seq[1:]):
   if a<=t<=b:return (x*(b-t)+y*(t-a))/(b-a)
  return seq[-1][1]
 return {k:{a:ev(z)*(np.array([-1.,1.,-1.]) if a=='rotation' else 1.) for a,z in v.items()} for k,v in AN[clip]['bones'].items()}
@lru_cache
def read(mode,skin,supported=None):
 gs=getg(mode,supported=supported);t=np.asarray(Image.open(PACK/('textures/gun/uv/polaris'+SKINS[skin][0]+'.png')))
 data=[]
 for j,g in enumerate(gs):
  bones=g['minecraft:geometry'][0]['bones'];bd={b['name']:b for b in bones};parts=[]
  for b in bones:
   k=b['name']
   if k in ('division','ocular_scope'):continue
   for c in b.get('cubes',[]):
    if not c['uv']:continue
    cr=transform(c.get('pivot',b['pivot']),c.get('rotation',[0,0,0]))
    pts=((np.array(c['origin'])+VERTS*np.array(c['size']))@cr[:3,:3].T+cr[:3,3])
    for face,uv in c['uv'].items():
     normal=np.asarray({'north':[0,0,-1],'south':[0,0,1],'east':[1,0,0],'west':[-1,0,0],'up':[0,1,0],'down':[0,-1,0]}[face],float)
     parts.append((k,face,pts[FACE_IDS[face]],cr[:3,:3]@normal,uv))
  data.append((bd,parts))
 return data,t
def rig(mode,skin,clip,t,arms=True,offline_screen=False,supported=None):
 pp=sample('static_idle',0);sp=sample(clip,t)
 for k,v in sp.items():pp.setdefault(k,{}).update(v)
 items,tex=read(mode,skin,supported)
 gl,screen=aux(mode)
 faces=[];cache={}
 for idx,(bone,parts) in enumerate(items):
  dc={}
  if idx==1:
   P=cache['scope_pos'];O=np.eye(4);O[:3,3]=ANCH;parent=P@O
  else:parent=np.eye(4)
  def tr(n):
   if not n:return parent
   if n not in dc:
    B=bone[n];a=pp.get(n,{});rot=rotation(B.get('rotation',[0.,0,0]))@rotation(a.get('rotation',[0.,0,0]));sc=np.array(a.get('scale',[1,1,1]));p=np.array(B['pivot'])
    m=np.eye(4);m[:3,:3]=rot@np.diag(sc);m[:3,3]=p+np.array(a.get('position',[0.,0,0]))-m[:3,:3]@p;dc[n]=tr(B.get('parent'))@m
   return dc[n]
  for n in bone:tr(n)
  for k,face,w,no,uv in parts:
   arm=k in ('righthand_pos','lefthand_pos')
   if arm and not arms:continue
   m=tr(k);wg=w@m[:3,:3].T+m[:3,3];ng=m[:3,:3]@no;ng/=np.linalg.norm(ng) or 1.
   if arm: tx=gl;u={'uv':[0,0], 'uv_size':[31,75] if face not in ('up','down') else [31,15]}
   else:tx=tex;u=uv
   faces.append((wg,ng,u,tx,k))
  if idx==0:cache=dc
 return faces
@lru_cache
def aux(mode):
 # Authored preview skin for actual native player-arm proxies; never changes real player skin.
 im=Image.new('RGBA',(32,76),(67,76,71,255));d=ImageDraw.Draw(im);d.rectangle((0,0,31,18),fill=(42,44,39));d.rectangle((0,10,31,15),fill=(53,58,54));d.line([(0,17),(10,20),(27,20),(31,17)],fill=(104,90,62),width=3)
 d.rectangle((0,20,31,26),fill=(55,58,52));d.rectangle((0,25,31,29),fill=(82,79,67));d.rectangle((0,30,31,75),fill=(77,85,78))
 for y in range(34,73,9):
  d.line((0,y,10,y+3,24,y+2,31,y-1),fill=(65,73,66),width=3);d.line((0,y-1,10,y+1,24,y+1),fill=(88,94,84),width=1)
 d.line((26,28,26,74),fill=(98,98,80),width=2)
 return np.asarray(im),None
def perspective(faces,eye,target,size=(780,435),fov=72,up=(0,1,0)):
 # Authentic perspective of serialized exterior geometry. Near clipping and reciprocal-z UV interpolation.
 eye=np.array(eye,float);forward=np.asarray(target)-eye;forward/=np.linalg.norm(forward);right=np.cross(forward,up);right/=np.linalg.norm(right);up2=np.cross(right,forward);B=np.stack([right,up2,forward],axis=1)
 W,H=size;fl=H/2/tan(radians(fov)/2);deep=np.zeros((H,W),float);dest=np.zeros((H,W,4),np.uint8)
 key=np.array([.54,.76,.35]);fill=np.array([-.66,.32,-.51])
 for w,n,uv,tx,k in faces:
  if (eye-w[0])@n<=.001: continue
  pos=(w-eye)@B;a,b=uv['uv'];x,y=uv['uv_size'];tt=np.array([[a,b],[a+x,b],[a+x,b+y],[a,b+y]],float);v=np.column_stack((pos,tt))
  if min(pos[:,2])<.22:
   if max(pos[:,2])<.22:continue
   o=[]
   for A,Z in zip(v,np.roll(v,-1,axis=0)):
    if A[2]>=.22:o.append(A)
    if (A[2]>=.22)!=(Z[2]>=.22):o.append(A+(Z-A)*((.22-A[2])/(Z[2]-A[2])))
   v=np.asarray(o)
   if len(v)<3:continue
  sq=1/v[:,2];pix=np.column_stack((W*.5+fl*v[:,0]*sq,H*.5-fl*v[:,1]*sq))
  col=.78+.35*max(0,n@key)+.21*max(0,n@fill)+.05*max(0,n[1])
  for t in range(1,len(v)-1):
   ids=[0,t,t+1];xy=pix[ids];x0=max(0,int(np.floor(xy[:,0].min())));x1=min(W,int(np.ceil(xy[:,0].max())));y0=max(0,int(np.floor(xy[:,1].min())));y1=min(H,int(np.ceil(xy[:,1].max())))
   if x1<=x0 or y1<=y0:continue
   a,b,c=xy;v1=b-a;v2=c-a;det=v1[0]*v2[1]-v1[1]*v2[0]
   if abs(det)<.02:continue
   yyy,xxx=np.ogrid[y0:y1,x0:x1];ix=xxx+.5-a[0];iy=yyy+.5-a[1];b1=(ix*v2[1]-iy*v2[0])/det;b2=(iy*v1[0]-ix*v1[1])/det;b0=1-b1-b2
   ds=deep[y0:y1,x0:x1];q0,q1,q2=sq[ids];iZ=b0*q0+b1*q1+b2*q2;valid=(b0>=0)&(b1>=0)&(b2>=0)&(iZ>ds+.0000001)
   iy,ix=np.nonzero(valid)
   if not len(ix):continue
   WW=np.stack([b0[iy,ix]*q0,b1[iy,ix]*q1,b2[iy,ix]*q2],axis=1)/iZ[iy,ix,None];uvs=WW@v[ids,3:];co=tx[np.clip(uvs[:,1].astype(int),0,tx.shape[0]-1),np.clip(uvs[:,0].astype(int),0,tx.shape[1]-1)]
   keep=co[:,3]>80;ix=ix[keep];iy=iy[keep];ds[iy,ix]=iZ[iy,ix];pixel=dest[y0:y1,x0:x1];pixel[iy,ix,:3]=np.clip(co[keep,:3]*col,0,255);pixel[iy,ix,3]=255
 return Image.fromarray(dest)
def first(preset):
 # Native camera target axes: longitudinal game direction -Z, art-local camera (same bone as idle_view).
 _,tx=read('needle','object');nodes=read('needle','object')[0][0][0];node=nodes['idle_view'];eye=np.asarray(node['pivot']);center=eye+rotation(node.get('rotation',[0,0,0]))@np.array([0,0,-8.])
 if preset=='native':return eye,center
 if preset=='inspect':return p3(64,93,131),p3(620,212,-8)
 # Extra wider atelier camera displays the full artistic performance, not a supposed in-game screenshot.
 return p3(38,96,148),p3(750,198,-26)
def bg(size,seed=47):
 # Authored pixel-art set; no Minecraft screenshot, textures or game session used.
 import random
 W,H=size;r=random.Random(seed);sc=2.;w,h=int(W/sc),int(H/sc);a=np.empty((h,w,3),np.uint8)
 for y in range(h):
  f=y/h;a[y]=[113+92*f,142+68*f,155+47*f]
 im=Image.fromarray(a);d=ImageDraw.Draw(im);hy=int(h*.46)
 for idx in range(3):
  p=hy-idx*3;xx=-5;ps=[(-5,h),(-5,p)]
  while xx<w+3:
   xx+=r.randint(11,28);ps.append((xx,p+r.randint(-15,21)+idx*6))
  ps.extend([(w+3,h)]);d.polygon(ps,fill=(138-idx*11,155-idx*10,156-idx*9))
 for i in range(98):
  x=r.randint(-5,w+5);y=r.randint(hy-9,hy+26);ht=r.randint(11,36);color=(100,125,126) if y<hy+8 else (90,115,116)
  for z in range(3):
   top=y-ht+z*.22*ht;b=y-ht+(z+2.1)*.25*ht;ra=(z+2)*ht*.047;d.polygon([(x,top),(x-ra,b),(x+ra,b)],fill=color)
 d.polygon([(0,hy+25),(w*.35,hy+17),(w*.61,hy+34),(w*.87,hy+25),(w,hy+19),(w,h),(0,h)],fill=(179,190,185))
 for i in range(66):
  x=r.randrange(w);y=r.randint(hy+31,h);z=r.randint(4,18);d.line((x,y,x+z,y),fill=r.choice([(167,178,177),(195,206,198),(184,196,194)]))
 return im.resize(size,Image.Resampling.NEAREST)
def fp_sheet():
 panels=[]
 for idx,(mode,title,clip,fr,which) in enumerate([('needle','01 / ИГЛА','static_idle',0,'native'),('echo','02 / ЭХО','idle',1.6,'native'),('eclipse','03 / ЗАТМЕНИЕ','idle',1.1,'native')]):
  fs=rig(mode,'object',clip,fr,True);eye,t=first(which);r=ImageOps.mirror(perspective(fs,eye,t,(760,400),72));bk=bg(r.size);bk.paste(r,(0,0),r);d=ImageDraw.Draw(bk);d.rectangle((10,10,156,40),fill=(31,42,47));d.text((18,14),title,font=ff(14,True),fill=(226,230,223))
  panels.append(bk);bk.save(PRE/('F-'+mode+'-native-anchor.jpg'),quality=92)
 sheet=Image.new('RGB',(760*2,400*2+64),(224,223,213));sheet.paste(panels[0],(0,0));sheet.paste(panels[1],(760,0));sheet.paste(panels[2],(0,400))
 eye,t=first('inspect');fs=rig('needle','object','inspect_diagnostic',2.55,True);r=perspective(fs,eye,t,(760,400),60);bk=bg(r.size);bk.paste(r,(0,0),r);sheet.paste(bk,(760,400));d=ImageDraw.Draw(sheet);d.text((20,812),'F / Рендер экспортированного рига и ключей • первые три кадра: idle_view модели • четвёртый: камера осмотра',font=ff(17,True),fill=(40,50,51));d.text((20,839),'Не скриншоты Minecraft. Рукава и студийный пейзаж созданы для проверки позы; в игре используется скин игрока.',font=ff(15),fill=(75,83,82));sheet.save(PRE/'F-01-perspective-and-hands.jpg',quality=92)
def g_sheet():
 cases=[('echo','mode_echo_to_eclipse',[0,.24,.54,.81,1,1.30],'01 / Трансформация: ЭХО → ЗАТМЕНИЕ'),('needle','bolt_needle',[0,.16,.32,.49,.66,.84],'02 / Рука и анимированный затвор'),('needle','reload_tactical',[0,.58,.96,1.55,2.14,2.8],'03 / Рука и магазин'),('eclipse','inspect_service',[0,.96,2.65,3.45,5.1,8.0],'04 / Осмотр: сервисная панель')]
 sheet=Image.new('RGB',(1500,4*190+70),(220,221,214));dr=ImageDraw.Draw(sheet);dr.text((22,14),'G / Хореография   •   реальные позы из нативного файла анимации',font=ff(22,True),fill=(39,46,48))
 for i,(mode,clip,frames,title) in enumerate(cases):
  y=52+i*190;dr.text((21,y),title,font=ff(13,True),fill=(47,55,57))
  for j,t in enumerate(frames):
   fs=rig(mode,'object',clip,t,i>0);center=p3(610,247,0);span=73;view=(.77,.30,-.38)
   if i==1:center=p3(435,254,18);span=28;view=(1,.12,.22)
   if i==2:center=p3(511,300,-9);span=30;view=(-.83,.12,.30)
   if i==3:center=p3(495,221,-11);span=43;view=(-.77,.48,.19)
   r=render(fs,view,(242,133),center=center,span=span,ss=1,shadow=False);x=j*250+4;bgc=Image.new('RGB',r.size,(203,205,200));bgc.paste(r,(0,0),r);sheet.paste(bgc,(x,y+23));dr.text((x+2,y+157),f'{t:.2f} s',font=ff(11),fill=(64,69,68))
 sheet.save(PRE/'G-01-actual-rig-poses.jpg',quality=94)
if __name__=='__main__':
 if 'fp' in sys.argv:fp_sheet()
 if 'motion' in sys.argv:g_sheet()
