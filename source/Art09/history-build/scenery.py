"""Atmospheric original decorative gallery backplate. Not game content, not a game capture."""
from PIL import Image,ImageDraw,ImageFilter
import numpy as np,math,random
def plate(night=True):
 s=1000;y,x=np.indices((s,s),dtype='f');u=x/(s-1);v=y/(s-1);rng=np.random.default_rng(47);rr=random.Random(47)
 cols=([11,19,49],[55,75,119],[172,136,131])if night else([75,106,144],[134,163,181],[235,189,146])
 t=np.clip(v/.68,0,1);a=np.zeros((s,s,3),'f')
 for i in range(3):a[:,:,i]=np.interp(t,[0,.67,1],[cols[j][i]for j in range(3)])
 if night:
  # Undulating, thin vertical curtains in the sky; brightness varies along their folds.
  for j in range(3):
   edge=.11+.15*np.sin((u-.05)*4.8+j*.68)+.065*np.sin(u*8.2+j*.56)+j*.066;hh=v-edge
   wave=np.clip(np.cos(u*9+j*.8)*.28+.64+.1*np.sin(u*26+j)+.07*np.sin(u*66+.7*j)+.05*np.cos(u*150+.6*j),0,1)
   w=(.055+.065*np.clip(np.cos(u*6+j),0,1))
   strength=np.where(hh<0,np.exp(-np.minimum(np.abs(hh/w),17)),np.exp(-np.minimum(hh**2/(.013+j*.008)**2,25)))
   color=np.array([[10,59,64],[23,42,56],[33,14,57]][j]);a+=strength[:,:,None]*wave[:,:,None]*color
 a+=rng.normal(0,1.15,(s,s,1));p=Image.fromarray(np.uint8(np.clip(a,0,255)));d=ImageDraw.Draw(p)
 if night:
  for i in range(1650):
   xx=rr.randrange(s); yy=int(rr.random()**1.35*620); intensity=rr.uniform(.13,.9)*(1-yy/720)
   oc=p.getpixel((xx,yy));co=tuple(int(oc[j]+(225-oc[j])*intensity)for j in range(3));d.point((xx,yy),fill=co)
   if i%31==0:d.point((xx+1,yy),fill=co)
 def ridge(base,amp,seed,c1,c2):
  h=np.arange(s);r=base-(.39*np.sin(h*.009+seed)+.24*np.cos(h*.019+seed*.7)+.16*np.sin(h*.037+seed*1.4)+.11*np.cos(h*.004+3))*amp
  r+=amp*.046*np.sin(h*.063+3*seed)+amp*.014*np.cos(h*.21+6*seed);pts=list(zip(range(s),r.astype('int')));d.polygon([(0,s),*pts,(s,s)],fill=c1)
  for xx in range(1,s-3,2):
   dy=r[xx+2]-r[xx];ln=(.8+max(0,dy)*3.6)*(3+2*np.sin(xx*.031+seed))
   d.line((xx,r[xx]+.7,xx+ln*.65,r[xx]+ln),fill=c2,width=1)
  return r
 def tone(c):
  if night:return c
  return tuple(min(255,int(o*.78+k))for o,k in zip(c,[64,73,72]))
 ridge(490,112,7,tone((72,83,120)),tone((103,115,146)));ridge(550,94,3,tone((61,80,111)),tone((86,107,137)))
 def tree(xx,yy,h,shade,snow):
  w=h*.21;d.line((xx,yy,xx,yy-h*.97),fill=shade,width=max(1,int(w*.13)))
  # Fan-shaped fir boughs, one asymmetric snowcap on each branching tier.
  for t in range(6):
   f=.21+t*.118;ww=w*f;tip=yy-h*(1.05-.115*t);base=yy-h*(.77-.14*t);up=(xx+.08*ww,tip)
   d.polygon([up,(xx+ww*.85,base-ww*.32),(xx+ww,base),(xx+.19*ww,base-ww*.15),(xx+.03*ww,base+ww*.16),(xx-.26*ww,base-.10*ww),(xx-ww,base+.10*ww)],fill=shade)
   d.line([up,(xx-.45*ww,base-.49*ww),(xx-ww*.83,base-.08*ww)],fill=snow,width=max(1,int(h/70)))
 # Valley occupied by the frozen river; dark forests only to the sides.
 for i,(bas,amp,sd,shape,facet,tc,sc) in enumerate([(615,61,11,(51,70,95),(67,86,109),(41,59,75),(70,88,101)),(686,48,21,(89,107,126),(126,142,158),(32,48,63),(74,96,113))]):
  line=ridge(bas,amp,sd,tone(shape),tone(facet))
  for xx in range(0,s,3):
   h=rr.uniform(4,18)+(i+1)*2.2;tree(xx,line[xx]+4,h,tone(tc),tone(sc))
 # Frosted foreground terraces.
 z=np.asarray(p).copy();line=725+35*np.sin(np.arange(s)*.009+1)+28*np.cos(np.arange(s)*.015)
 for xx in range(s):
  j=int(line[xx]);vy=(np.arange(s-j)/(s-j)).reshape(-1,1);cold=np.array(tone((94,113,137)));near=np.array(tone((137,152,164)));z[j:,xx,:]=(cold+(near-cold)*vy+rng.normal(0,1.8,(s-j,1))).clip(0,255)
 p=Image.fromarray(z);d=ImageDraw.Draw(p)
 for i in range(4400):
  xx=rr.randrange(s);yy=rr.randrange(705,s)
  if yy<line[xx]+1:continue
  sz=(yy-670)/160; wid=rr.uniform(1.8,7)*sz;co=tuple(min(255,int(q+rr.uniform(3,11)))for q in p.getpixel((xx,yy)));d.line((xx,yy,xx+wid,yy),fill=co,width=1)
 for yy in range(705,1055,8):
  for _ in range(4):
   xx=rr.randrange(-15,s+15);edge=abs(xx/s-.47)*2; ht=(8+(yy-700)*.35)*rr.uniform(.46,1.2)
   if edge<.09+max(0,yy-725)/850 or ((xx>631 and xx<802)and yy<800):continue
   tree(xx,yy,ht,tone((25,39,51)),tone((99,117,133)))
 # A little expedition lookout, not centered, defined by warm lit windows.
 bx,by=723,694
 for dx in (-17,17):d.line((bx+dx,by-42,bx+dx*1.35,by+2),fill=tone((37,42,52)),width=4)
 d.line((bx-19,by-32,bx+19,by-1),fill=tone((53,57,62)),width=2);d.rectangle((bx-23,by-57,bx+23,by-34),fill=tone((39,46,55)));d.polygon([(bx-29,by-56),(bx-8,by-71),(bx+5,by-74),(bx+30,by-55)],fill=tone((86,99,117)));d.line((bx-28,by-56,bx+3,by-74,bx+29,by-56),width=2,fill=tone((150,160,174)))
 for dx in (-16,-5,10):d.rectangle((bx+dx,by-51,bx+dx+5,by-45),fill=(244,182,102))
 return p
