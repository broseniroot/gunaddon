"""Art5: purely visual paint and exterior silhouette corrections. All coordinates are studio artwork;
this pass only produces pixels and cube surfaces. No functional values or new animated joints."""
import numpy as np, math
from PIL import Image,ImageDraw,ImageFont
from echo_style5 import color
T={'grip':(204,371,47,35),'stamp':(255,371,37,35),'joint':(297,371,58,35),'rimface':(360,371,35,35),'logo':(400,371,36,35),'lip':(440,371,64,35)}
def uv6(base):
 def edit(b,n,c,m,ds,t,vs):
  z=base(b,n,c,m,ds,t,vs)
  if not isinstance(t,str) or not t.startswith('fix5/'):return z
  key,_,mask=t[5:].partition(':');u,v,w,h=T[key]
  for f,field in z.items():
   if mask and f not in mask.split(','):continue
   field.update(uv=[u+.4,v+.4],uv_size=[w-.8,h-.8])
  return z
 return edit
def paint6(A,p,skin):
 _,ce,gr,am,cu,gl=p;c=color
 for key,(u,v,w,h) in T.items():
  I=Image.new('RGBA',(w,h));d=ImageDraw.Draw(I)
  if key in ('grip','joint','lip'):
   for y in range(h):d.line((0,y,w-1,y),fill=c(gr,.86+.21*(1-y/h)))
  if key=='grip':
   poly=[(1,5),(5,2),(31,2),(44,9),(42,27),(36,32),(11,32),(3,25)]
   d.polygon(poly,fill=c(gr,.78));d.line(poly+poly[:1],fill=c(gr,1.32),width=1)
   for i in range(4):
    y=9+5*i;d.line((10,y+3,28,y),fill=c(gr,1.49),width=2);d.line((10,y+5,28,y+2),fill=c(gr,.52),width=1)
   d.line((34,9,39,10),fill=c(ce,.64));d.line((35,13,38,13),fill=c(gr,1.32))
  if key=='joint':
   d.polygon([(0,4),(6,1),(44,1),(57,8),(57,29),(50,33),(15,33),(0,25)],fill=c(gr,1.12))
   d.line([(2,8),(8,4),(42,4),(53,9)],fill=c(gr,1.63),width=1)
   d.line([(6,24),(15,29),(42,29)],fill=c(gr,.64),width=2)
   for step in (0,5):d.line((16+step,8,12+step,14),fill=c(ce,.58),width=2)
  if key=='stamp':
   # Sharp north star laid out directly in its own tile; no duplicate blurry baked mark beneath.
   outline=[(18,1),(21,12),(29,7),(25,15),(35,17),(24,20),(28,27),(21,23),(17,33),(14,23),(6,27),(10,20),(1,17),(11,14),(7,8),(15,12)]
   d.polygon(outline,fill=c(am,.90));d.polygon([(18,2),(19,16),(15,17)],fill=c(ce,1.32,8));d.polygon([(18,17),(33,17),(23,20)],fill=c(am,1.32));d.polygon([(18,18),(17,31),(14,23)],fill=c(am,.69))
  if key=='rimface':
   pts=[(10,0),(24,0),(34,10),(34,24),(24,34),(10,34),(0,24),(0,10)]
   d.polygon(pts,fill=c(gr,.76));d.polygon([(2,10),(11,2),(23,2),(29,8),(20,12),(7,15)],fill=c(gr,1.32));d.polygon([(7,15),(20,12),(28,17),(21,26),(11,29),(4,23)],fill=c(gr,1.07))
   d.line([(3,10),(11,3),(21,3)],fill=c(gr,1.65));d.line([(12,30),(21,27),(27,20)],fill=c(gr,.71))
  if key=='logo':
   # Non-circular, unmistakable crescent maker mark, intentionally different from the round state lamp.
   d.polygon([(25,2),(16,3),(10,6),(7,12),(7,20),(12,27),(22,31),(29,29),(33,25),(28,32),(21,34),(12,32),(5,27),(2,20),(2,12),(6,6),(14,2)],fill=c(am if skin in ('solar','rust','dark') else gr,1.03))
   d.polygon([(24,7),(25,11),(29,12),(25,13),(24,17),(23,13),(19,12),(23,11)],fill=c(ce if skin in ('solar','rust','dark') else am,1.3,6))
  if key=='lip':
   d.line((3,6,w-5,6),fill=c(gr,1.52),width=2);d.line((5,h-7,w-4,h-7),fill=c(gr,.61))
   for x in (7,12,18):d.line((x,11,x-3,17),fill=c(gr,1.12),width=2)
  A.paste(I,(u,v))
 return A
def shape(q,o):
 # Real cap on BOTH visible sides of the flat paint end. The formerly hollow silhouette had only an east end face.
 if not q.lod:
  for xx,sg in ((16.12,'west'),(48.95,'east')):
   q.box('bolt_handle','A5 solid reverse '+sg,420,294,xx,32,32,.11,'graphite',tile='fix5/rimface:'+sg,visible=(sg,))
 # Lift the purely cosmetic end away from the negative space; the silhouette from either side
 # must not read as a floating closed loop inside the guard. Existing local joint/pivot is untouched.
 from prop import SC
 from copy import deepcopy
 for i,(bn,n,c,m,ds,t,vs) in enumerate(q.parts):
  if bn!='bolt_handle' or n in ('Lever mount','Handle','External lever'):continue
  u,v,x,L,H,W=ds
  sz=np.array(c['size']);origin=np.array(c['origin']);old=np.array(q.pt(420,294,0));new=np.array(q.pt(426,267,0))
  size=sz*np.array([1,.86,.86]);center=origin+sz/2;center=new+(center-old)*[1,.86,.86]
  cc=deepcopy(c);cc['origin']=list(np.round(center-size/2,5));cc['size']=list(np.round(size,5))
  if 'pivot' in cc:cc['pivot']=list(np.round(new+(np.asarray(cc['pivot'])-old)*[1,.86,.86],5))
  q.parts[i]=(bn,n,cc,m,(426+(u-420)*.86,267+(v-294)*.86,x,L*.86,H*.86,W),t,vs)
 q.parts=[rr for rr in q.parts if not(rr[0]=='bolt_handle' and rr[1] in ('Handle','External lever'))]
 q.beam('bolt_handle','A5 shortened graphic neck',(439,228),(426,267),14.4,15.,'titan',xx=27)
 # One angled guard, not an open square with an unrelated loose curved slash in it.
 q.parts=[p for p in q.parts if p[0] not in ('grip','trigger')]
 D=q.beam;X=q.box
 for i,(a,b,t,w) in enumerate([((367,281),(378,310),10.7,21),((378,309),(392,323),10.4,21.7),((391,323),(452,323),10.4,22.3),((451,323),(464,312),10.2,21.5),((464,313),(467,282),10.,20.6)]):
  D('trigger','A5 negative space contour '+str(i),a,b,t,w,'graphite')
 for i,(a,b,t,w) in enumerate([((396,279),(400,290),7.0,12),((400,289),(398,299),6.4,11),((398,298),(404,303),5.3,10.3)]):
  D('trigger','A5 rounded control silhouette '+str(i),a,b,t,w,'metal')
 # Smooth tilted spine plus bounded, stepped nose/heel. No extruding decorative ribs.
 D('grip','A5 grip body',(351,281),(325,380),49.8,34.5,'rubber')
 D('grip','A5 top bevel',(352,277),(346,300),49.2,31,'graphite')
 D('grip','A5 lower chamfer',(328,370),(326,379),50.6,32.7,'graphite')
 D('grip','A5 terminal bevel',(325,378),(324,385),53.1,33.,'rubber')
 D('grip','A5 terminal heel',(324,384),(323.5,388),49.5,31.,'metal')
 if not q.lod:
  for sg,f in [(1,'east'),(-1,'west')]:
   D('grip','A5 lateral inlay '+f,(350,303),(334,365),33.6,1.5,'graphite',xx=sg*17.6,tile='fix5/grip:'+f)
 # Keep the animated diagonal graphic joined to a painted capped threshold in both poses.
 # These are decorative cosmetics on an existing skin, not a new physical component.
 for i,(bn,n,c,m,ds,t,vs) in enumerate(o.parts):
  if n=='Fold-out sensor stay':o.parts[i]=(bn,n,c,m,ds,'fix5/joint',vs)
 # Stencil name and star: increase original ratio & size, use separate atlas island.
 for i,(bn,n,c,m,ds,t,vs) in enumerate(list(q.parts)):
  if not(isinstance(t,tuple) and t[0]=='label'):continue
  if t[1] not in ('maker','047','series'):continue
  u,v,x,L,H,W=ds
  U,V,ll,hh={'maker':(151,254,96,12),'047':(253,265,48,23),'series':(920,229,64,6)}[t[1]]
  # Rebuild on correct exterior and discard the old tag after collecting replacements.
  q.box(bn,'A5 sharp '+n,U,V,x,ll,hh,W,m,tile=t,visible=vs);q.parts[i]=None
 q.parts=[p for p in q.parts if p]
 for sg,f in [(1,'east'),(-1,'west')]:
  q.box('stock','A5 original star '+f,188,277,sg*15.56,24.5,24.5,.15,'serial',tile='fix5/stamp:'+f,visible=(f,))
 q.box('receiver','A5 crescent corporate identity',545,238,20.48,39,39,.16,'serial',tile='fix5/logo:east',visible=('east',))
 # Graphic-only shade ends: eliminate square transparent cards protruding edge-on.
 # Native end-cap silhouette is bounded with 9 slim octagonal strips instead of an oversized square plane.
 prev=list(o.parts);o.parts=[]
 for row in prev:
  bn,n,c,m,ds,t,vs=row
  if not (isinstance(t,tuple) and t[0]=='cap' and bn in ('scope_front','scope_rear','scope_eyepiece','ads_hide')):o.parts.append(row);continue
  if n=='Rear stepped ring endface south':continue
  u,v,x,L,H,W=ds;N=7 if not o.lod else 3
  for j in range(N):
   y0=-1+2*j/N;y1=-1+2*(j+1)/N;half=1-.565*max(0,(max(abs(y0),abs(y1))-.414)/.586)
   o.box(bn,'A5 bound '+n+' '+str(j),u,v+(y0+y1)*H/4,x,L,H/N,W*half,m,visible=vs)
# The two outlines for the small cut-outs are drawn once, then shared between the side print and the
# outward-facing ruled surfaces. This avoids visible gaps where tilted boxes had merely touched corners.
OUTLINES={
 'arch':('trigger',[(365,279),(373,278),(381,306),(392,315),(398,317),(447,317),(453,315),(459,309),(462,284),(462,278),(472,278),(471,286),(469,312),(466,317),(457,324),(451,328),(396,328),(389,326),(376,316),(372,309)],22,'graphite',(227,412,159,56)),
 'stroke':('trigger',[(391,279),(397,278),(403,287),(403,293),(400,298),(403,300),(406,301),(405,305),(399,306),(394,302),(393,297),(396,291),(396,288)],11,'metal',(468,408,40,63))}
def ink(A,p):
 _,ce,gr,am,cu,gl=p
 for k,(bn,xy,W,mat,(x,y,w,h)) in OUTLINES.items():
  P=np.asarray(xy);low=P.min(0);ext=P.max(0)-low;I=Image.new('RGBA',(w*3,h*3));d=ImageDraw.Draw(I)
  coords=[tuple(v) for v in ((P-low)/ext*[(w-1)*3,(h-1)*3]+[1,1]).astype(int)]
  d.polygon(coords,fill=color(gr,.91));d.line(coords+[coords[0]],fill=color(gr,.83),width=3)
  path=coords[1:9] if k=='arch' else coords[1:5]
  d.line(path,fill=color(gr,1.37),width=6,joint='curve')
  A.paste(I.resize((w,h),Image.Resampling.LANCZOS),(x,y))
 return A
def finish(q):
 from math import atan2,degrees,hypot
 q.parts=[row for row in q.parts if row[0]!='trigger']
 for key,(bn,poly,W,mat,rect) in OUTLINES.items():
  P=np.asarray(poly);lo=P.min(0);hi=P.max(0);u,v=(lo+hi)/2;l,h=hi-lo
  for s,f in [(1,'east'),(-1,'west')]:q.box(bn,'A5 unified silhouette '+key+' '+f,u,v,s*(W/2),l,h,.03,mat,tile='ink5/'+key,visible=(f,))
  # enforce clockwise screen winding
  if sum(int(x*y2-y*x2) for (x,y),(x2,y2) in zip(P,np.roll(P,-1,axis=0)))<0:P=P[::-1]
  for j,((u,v),(U,V)) in enumerate(zip(P,np.roll(P,-1,axis=0))):
   du=U-u;dv=V-v;q.box(bn,'A5 joined perimeter '+key+str(j),(u+U)/2,(v+V)/2,0,hypot(du,dv),.055,W,mat,[-degrees(atan2(dv,du)),0,0],tile='fix5/lip:up',visible=('up',))
 # Paint treatment of the moving shell underlap, not a floating rail.
 for i,(bn,n,c,m,ds,t,vs) in enumerate(q.parts):
  if n=='R4 shadow lip':q.parts[i]=(bn,n,c,m,ds,'fix5/lip',vs)
def uv_ink(base):
 def fn(b,n,c,m,ds,t,vs):
  out=base(b,n,c,m,ds,t,vs)
  if isinstance(t,str) and t.startswith('ink5/'):
   x,y,w,h=OUTLINES[t[5:]][-1]
   for f,u in out.items():
    u['uv']=[x+.25 if f=='east' else x+w-.25,y+.25];u['uv_size']=[w-.5 if f=='east' else -w+.5,h-.5]
  return out
 return fn
def flank(o):
 # Folded diagonal in feedback #1: a hard-sided dark rectangle is replaced with facets,
 # two matte end cuffs and quiet inlay. The joint, travel & conservative size remain unchanged.
 from prop import SC
 from meshkit import rotation,clamp
 from scipy.spatial.transform import Rotation as R
 from copy import deepcopy
 src=next(p for p in o.parts if p[1]=='Fold-out sensor stay');o.parts.remove(src)
 bn,n,c,mat,ds,t,vs=src;mx=rotation(c['rotation']);mid=np.array(c['pivot']);w,h,L=np.asarray(c['size']);x0,y0=w/2,h/2
 # small solid interior for closed ends and a conservative moving exterior QA probe
 core=deepcopy(c);snew=np.asarray(c['size'])*[.77,.75,1];core['size']=clamp(snew);core['origin']=clamp(mid-snew/2);o.parts.append((bn,'A5 connected end',core,mat,ds,'fix5/joint',('north','south','west','east','up','down')))
 def face(name,ctr,basis,dims,m,t):
  sz=np.asarray(dims);mp=mid+mx@ctr;rot=R.from_matrix(mx@basis).as_euler('xyz',degrees=True);cc={'origin':clamp(mp-sz/2),'size':clamp(sz),'pivot':clamp(mp),'rotation':clamp(rot)}
  o.parts.append((bn,name,cc,m,ds,t,('up',)))
 for s,(qa,qb,k,mt) in enumerate([(0,.13,.92,'graphite'),(.13,.22,1.0,'metal'),(.22,.80,.95,'graphite'),(.80,.88,1.0,'metal'),(.88,1,.92,'graphite')]):
  # x/y clockwise; top face UV remains hand-pixelled.
  W=x0*k;H=y0*k;bx=W*.34;by=H*.34
  pts=np.array([(-W+bx,H),(W-bx,H),(W,H-by),(W,-H+by),(W-bx,-H),(-W+bx,-H),(-W,-H+by),(-W,H-by)])
  for j,(a,b) in enumerate(zip(pts,np.roll(pts,-1,axis=0))):
   v=b-a;d=np.linalg.norm(v);v/=d; xx=np.array([*v,0]);yy=np.array([-v[1],v[0],0]);basis=np.stack([xx,yy,np.cross(xx,yy)],axis=1)
   pm=np.r_[(a+b)/2,((qa+qb)/2-.5)*L]
   m='titan' if s in (1,3) and j in (0,1,7) else mt
   tile='fix5/joint:up' if s==2 and j in (0,2) else 'fix5/lip:up' if s==2 else None
   face('A5 chamfered graphic link %s/%s'%(s,j),pm,basis,[d,.002,(qb-qa)*L],m,tile)
