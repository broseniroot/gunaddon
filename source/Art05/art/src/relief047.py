"""ART4: external graphic sculpture in illustration coordinates. No new bone, physical spec or gameplay data."""
import math
from PIL import Image,ImageDraw
import numpy as np
from copy import deepcopy
from prop import SC
from meshkit import clamp

# Tiles in the unused upper strip of the 512 art atlas. Deliberately hand-drawn, not scanned.
TILES={'coupler':(2,3,48,27),'heel':(55,3,44,27),'lens_etch':(104,3,84,22),'seal':(195,3,33,26),'rubber_flute':(234,3,63,28),'copper_flute':(302,3,64,28),'satin':(371,3,62,27),'sole':(439,3,63,27),'knob':(2,36,38,38)}
def uv_ext(base):
 def f(b,n,c,m,s,tile,vis):
  u=base(b,n,c,m,s,tile,vis)
  if isinstance(tile,str) and tile.startswith('r4/'):
   key=tile[3:];x,y,w,h=TILES[key]
   for face,z in u.items():
    # Side etch layers face in both directions and are not stretched over peripheral depth.
    if face in ('east','west') or key in ('satin','copper_flute','rubber_flute','sole'):
     z['uv']=[x+.2,y+.2];z['uv_size']=[w-.4,h-.4]
  return u
 return f
def sculpt(a,b):
 lod=a.lod
 # Continuous beveled side planes, modelled rather than faked with a highlight.
 # Cross section is assembled from cuboidal faces. End caps remain closed with the
 # original narrow dark underlay; drawing silhouette and articulation are unchanged.
 def bevel(q,bones,names,minl):
  out=[]
  for bn,n,c,m,ds,t,vis in q.parts:
   u,v,x,L,H,W=ds
   if bn not in bones or not n.startswith(names) or L<minl or H<14 or W<18 or c.get('rotation') or vis is not None:
    out.append((bn,n,c,m,ds,t,vis));continue
   # Build main front face with two bevel facets at either lateral edge. True metadata widths match shape.
   top=min(4.4,H*.18); bot=min(3.5,H*.15); inset=min(4.2,W*.16)
   parts=[]
   def add(label,U,V,X,l,h,w,material,rot,side,til=None):
    q.parts=parts;q.box(bn,n+' / '+label,U,V,X,l,h,w,material,rot,tile=til,visible=side)
   # preserve original broad shell ends, recessed top surface and edge lighting.
   add('centre',u,v,x,L,H,W-2*inset,m,None,('north','south','up','down'),t)
   for sign,face in [(1,'east'),(-1,'west')]:
    sg=sign;topR=math.degrees(math.atan2(inset,top));botR=math.degrees(math.atan2(inset,bot))
    add('flank '+face,u,v+(top-bot)/2,x+sg*W/2,L,H-top-bot,.04,m,None,(face,),t)
    add('upper cut '+face,u,v-H/2+top/2,x+sg*(W/2-inset/2),L,math.hypot(top,inset),.04,'ceramic_edge' if m.startswith('ceramic') else 'graphite',(0,0,sg*topR),(face,))
    add('lower cut '+face,u,v+H/2-bot/2,x+sg*(W/2-inset/2),L,math.hypot(bot,inset),.04,'ceramic_shadow' if m.startswith('ceramic') else 'rubber',(0,0,-sg*botR),(face,))
    # Endcap only on the last inner strip. Microscopic corner bevel triangles intentionally
    # stay filled by the original skin rendered one hundredth of a pixel further inward.
    for side in ('north','south'):
     add('edge closure '+face+side,u+(1 if side=='north' else -1)*(L/2-.045),v+(top-bot)/2,x+sg*(W/2-inset/2),.025,H-top-bot,inset,m,None,(side,))
   out+=parts
  q.parts=out
 if not lod:
  bevel(a,{'stock','receiver','forearm','forearm_panel_top','forearm_panel_bottom'},('Upper ceramic stock','Monocoque face','Long rear shell','Upper independently sliding shell','Lower independently sliding shell'),28)
 # Consolidated nameplate and reduced repeat labels to leave negative space.
 def reletter(q):
  out=[]
  for bn,n,c,m,ds,t,vs in q.parts:
   if not(isinstance(t,tuple) and t[0]=='label'):out.append((bn,n,c,m,ds,t,vs));continue
   key=t[1];u,v,x,L,H,W=ds;sg=1 if x>0 else -1
   if key=='kordon' and sg>0:continue  # reverse marking stays; no duplicate text under moving handle
   V={'maker':(148,253,69,7.8),'model':(710,236,43,11),'polaris':(717,250,57,8),'series':(922,228,65,6),'modbadge':(552,212,41,5.8)}
   if key in V:
    U,Vv,l,h=V[key];old=np.array(q.pt(u,v,x));new=np.array(q.pt(U,Vv,x));size=np.array(c['size'])*[1,h/H,l/L];c=deepcopy(c);center=np.array(c['origin'])+np.array(c['size'])/2+new-old;c['origin']=clamp(center-size/2);c['size']=clamp(size);ds=(U,Vv,x,l,h,W)
   out.append((bn,n,c,m,ds,t,vs))
  q.parts=out
 reletter(a)
 # Shorten & register both sides of the sliding dark insignia. In ECLIPSE it now rests on
 # the existing fixed ceramic contour instead of hovering across the newly exposed copper gap.
 for i,(bn,n,c,m,ds,t,vs) in enumerate(a.parts):
  if n in ('Recessed narrow vent','Vent lip','Vent'):
   u,v,x,L,H,W=ds;newu=855.4 if n=='Vent lip' else 855.;newl=62.2 if n=='Vent lip' else 65.
   cc=deepcopy(c);cc['size'][2]=round(newl*SC,5);cc['origin'][2]=round(a.pt(newu,v,x)[2]-cc['size'][2]/2,5)
   a.parts[i]=(bn,n,cc,m,(newu,v,x,newl,H,W),t,vs)
 if lod:return
 # A sculpted, faceted exterior control with a soft barrel shape replaces the old 5x3 stepped brick.
 # Polygon ring is built from single-face decorative quads, not closed functional internals.
 from scipy.spatial.transform import Rotation as Rot
 a.parts=[row for row in a.parts if not row[1].startswith(('Control end facet','Faceted graphite distal face'))]
 for seg,(x0,x1,r0,r1) in enumerate([(16,25,15,20),(25,36,20,20.9),(36,43,20.9,18.8),(43,48.8,18.8,14.8)]):
  for j in range(8):
   theta=(j+.5)*math.pi/4
   v=294-(r0+r1)/2*math.cos(theta);u=420-(r0+r1)/2*math.sin(theta)
   angle=math.atan2(r1-r0,x1-x0)
   rot=Rot.from_euler('x',theta)*Rot.from_euler('z',angle)
   er=rot.as_euler('xyz',degrees=True).tolist();t='r4/satin' if seg==0 else None
   a.box('bolt_handle',f'R4 ceramic knob {seg}:{j}',u,v,(x0+x1)/2,2*max(r0,r1)*math.tan(math.pi/8),.09,math.hypot(x1-x0,r1-r0),'metal' if seg in (0,3) else 'graphite',er,tile=t,visible=('up',))
 a.box('bolt_handle','R4 graphite polygon end',420,294,48.86,30.8,30.8,.09,'graphite',tile='r4/knob',visible=('east',))
 # Dark inner seam follows the existing moving upper external shell; in the open state
 # it becomes its underside rather than leaving a free-floating stripe across the gap.
 a.box('forearm_panel_top','R4 shadow lip',897.5,243.75,0,137.5,3.55,36.5,'graphite',visible=('east','west','down','north','south'))
 # Pressure-moulded top pad: three bands of different widths, inset seam and soft side cheek welt.
 X=a.box
 for sg,face in [(1,'east'),(-1,'west')]:
  side=(face,'up','north','south')
  X('cheek_rest','R4 raised cheek welt '+face,157,218,sg*21.3,118,15,2.4,'rubber',(0,0,sg*7),tile='r4/rubber_flute',visible=side)
  X('buttpad','R4 series heel tile '+face,48,324,sg*22.7,17,57,1.8,'metal',tile='r4/heel',visible=side)
  # Deliberately asymmetric illustration: worker's metal reverse label vs quiet serial stripe on obverse.
  X('receiver','R4 exterior corner seal '+face,657,253,sg*20.9,15,16,1.3,'metal',tile='r4/seal',visible=side)
  X('forearm','R4 raised shoulder rail '+face,685,224,sg*16.9,35,5.2,4.5,'ceramic_edge',(0,0,sg*20),visible=side)
  X('forearm_panel_bottom','R4 fore skid '+face,916,268,sg*18.8,71,6.8,3.7,'ceramic_shadow',(0,0,-sg*22),visible=side)
  X('stock','R4 inset bridge edge '+face,277,310,sg*17,30,3.7,1.1,'amber',(34,0,0),visible=(face,))
  # Marked coupler bosses: scaled asymmetrically so both halves still read at actual first-person size.
  for u in (464,582):
   b.box('ads_hide','R4 saddle graphic '+face+str(u),u,158,sg*(29.9 if sg>0 else 25.4),19,17,1.1,'graphite',tile='r4/coupler',visible=side)
  b.box('scope_rear','R4 crown datum '+face,541,157,sg*18.9,35,11,.48,'graphite',tile='r4/lens_etch',visible=(face,))
  X('bipod_root','R4 raised cap '+face,736 if sg>0 else 903,297,sg*30.65,16,15,1.4,'graphite',tile='r4/coupler',visible=side)
  X('magazine','R4 floor bumper '+face,529,357,sg*19.38,80,4.2,1.0,'rubber',tile='r4/sole',visible=(face,))
  b.box('scope_front','R4 satin witness facet '+face,668,157,sg*35.8,23,11,1,'metal',tile='r4/lens_etch',visible=(face,))
 # Differing longitudinal surfaces (visible mostly in first-person & 3/4; not a flat side-view repaint).
 for u,L in [(113,28),(157,49),(211,36)]:
  X('cheek_rest','R4 stable crown cushion '+str(u),u,185.1,0,L,4,30,'rubber',tile='r4/rubber_flute',visible=('up','east','west','north','south'))
 for u,L in [(702,48),(765,49)]:
  X('forearm','R4 faceted top shoulder '+str(u),u,216.5,0,L,3.4,24,'ceramic_shadow',tile='r4/satin',visible=('up','east','west','north','south'))
 # Copper stack artwork on pre-existing trim and its decorative exposed edge. No internal mechanism.
 for i,(bn,n,c,m,ds,t,vs) in enumerate(a.parts):
  if n.startswith('Copper highlight rib'):a.parts[i]=(bn,n,c,m,ds,'r4/copper_flute',vs)
 # Etched optic bands get directional brushed feedback instead of homogeneous flat gray.
 for i,(bn,n,c,m,ds,t,vs) in enumerate(b.parts):
  if ('Titan objective band facet' in n or 'Brushed ocular band facet' in n) and t is None:b.parts[i]=(bn,n,c,m,ds,'r4/satin',vs)

def surface(A,skin,pals):
 ce=np.array(pals[1]);gr=np.array(pals[2]);am=np.array(pals[3]);cu=np.array(pals[4]);gl=np.array(pals[5]);ink=np.array([29,32,35])
 def col(c,f=1,off=0):return tuple(int(x) for x in np.clip(c*f+off,0,255))+(255,)
 # Transparent enamel micro-detail authored at illustration resolution, then mip-safe averaged.
 layer=Image.new('RGBA',(1254,410));d=ImageDraw.Draw(layer)
 def line(pts,c,w):d.line(pts,fill=c,width=w,joint='curve')
 def seam(pts):
  line([(x+1,y+2)for x,y in pts],col(ce,1.075),2);line(pts,col(ce,.64),2)
 def chip(x,y,arr):
  for dx,dy,l in arr:
   line([(x+dx,y+dy+1),(x+dx+l,y+dy)],col(ce,1.14),2)
   line([(x+dx,y+dy),(x+dx+l*.68,y+dy-1)],col(ce,.52),2)
 # Deliberate panel runs (do not trace every possible edge); worn corners + short stress seams.
 seam([(82,244),(88,251),(91,264),(100,271),(125,271)])
 seam([(134,279),(159,282),(178,289)])
 seam([(215,304),(227,309),(241,309)])
 seam([(322,263),(371,263),(383,268),(399,268)])
 seam([(508,223),(512,216),(526,216)])
 seam([(576,267),(587,278),(604,279)])
 seam([(638,218),(650,229),(672,229)])
 seam([(667,267),(687,269),(705,269)])
 seam([(752,228),(796,228),(803,235),(814,235)])
 seam([(753,265),(771,261),(805,261)])
 seam([(826,225),(837,220),(859,220)])
 seam([(911,265),(950,265),(960,254)])
 for a,b in [(231,306),(272,297),(615,278),(786,258),(945,263),(858,222),(342,265)]:
  chip(a,b,[(-7,2,4),(1,-1,3),(6,2,1),(8,-2,3)])
 # Dark gasket underneath broad bays, serial plate on otherwise unused fore face.
 d.polygon([(757,240),(764,234),(811,234),(814,237),(814,251),(809,255),(758,255)], fill=col(ce,.86))
 line([(759,252),(808,252),(812,249)],col(ce,1.07),2)
 for i,ll in enumerate([15,22,8]):
  line([(774+(i%2)*3,237+i*4),(774+(i%2)*3+ll,237+i*4)],col(gr,1.26),2)
 for x,y in [(92,250),(235,295),(358,255),(514,260),(636,264),(675,256),(806,245),(947,259),(955,225)]:
  d.polygon([(x-3,y-2),(x+2,y-3),(x+4,y),(x+1,y+3),(x-3,y+2)],fill=col(ce,.58))
  line([(x-1,y+1),(x+2,y-1)],col(ce,.93),1)
 # Stock graphic: two colour-separated factory chevrons and a cut in the paint.
 line([(309,246),(259,313)],col(am,1.12,6),3);line([(336,248),(289,308)],col(am,.70),3)
 for x,y in [(323,252),(301,276),(283,300)]:line([(x,y),(x+4,y-1)],col(ce,.86),2)
 small=layer.resize((502,164),Image.Resampling.LANCZOS);A.alpha_composite(small,(2,0))
 # Custom ceramic paints, two material types and small callouts on isolated atlas islands.
 dr=ImageDraw.Draw(A);rng=np.random.default_rng(413)
 for key,(x,y,w,h) in TILES.items():
  back=cu if key=='copper_flute' else ce*.50+gr*.50 if key=='satin' else gr*.81
  yy,xx=np.mgrid[:h,:w];edge=np.minimum.reduce([xx,yy,w-1-xx,h-1-yy])
  k=(.86+.10*np.minimum(edge,4)/4+.13*(1-yy/h));k+=.08*((yy==1)|(xx==1))
  if key=='rubber_flute':k+=np.maximum(0,np.cos((xx+yy*.29)*.73))*.19
  if key=='copper_flute':k+=.20*np.cos((xx-.11*yy)*.43)+.11*np.sin(yy/h*np.pi)
  if key=='satin':k+=.09*(yy%3==0)+.04*np.sin(xx*.11)
  if key=='sole':k+=.12*(xx%7<2)-.09*(yy%5==0)
  tex=np.uint8(np.clip(k[:,:,None]*back+rng.normal(0,1.1,(h,w,1)),0,255));img=Image.fromarray(tex).convert('RGBA');dr=ImageDraw.Draw(img)
  if key=='knob':
   img=Image.new('RGBA',(w,h));dr=ImageDraw.Draw(img);cx=cy=18.5
   pts=[(cx+19.2*math.cos((j+.5)*math.pi/4),cy+19.2*math.sin((j+.5)*math.pi/4))for j in range(8)]
   dr.polygon(pts,fill=col(gr,.83));dr.line(pts[:4],fill=col(gr,.99),width=1)
   for p,c in [([(3,14),(12,3),(25,2),(19,10),(10,17)],1.32), ([(20,10),(26,4),(34,11),(34,20),(25,20)],1.04), ([(9,17),(18,10),(24,20),(18,27),(9,26)],.95), ([(10,27),(18,28),(26,21),(34,20),(29,31),(20,35),(12,33)],.68)]:dr.polygon(p,fill=col(gr,c))
   dr.line((7,11,13,5),fill=col(gr,1.6),width=1)
  if key in ('coupler','seal'):
   cx=w//2;cy=h//2;rr=min(w,h)*.36
   for rr,c in [(rr+2,col(ce,.61)),(rr,col(gr,.53)),(rr-2,col(gr,1.46)),(rr-4,col(gr,.72))]:
    dr.polygon([(cx+rr*math.cos((j+.5)*math.pi/4),cy+rr*math.sin((j+.5)*math.pi/4))for j in range(8)],fill=c)
   dr.line((cx-3,cy+2,cx+3,cy-2),fill=col(ce,.77),width=2)
   if key=='seal':dr.rectangle([2,3,5,7],fill=col(am))
  if key=='heel':
   for i,l in enumerate([12,18,7]):dr.line((5,6+i*5,5+l,6+i*5),fill=col(ce,.65),width=2)
   for i in (31,35,38):dr.line((i,6,i,21),fill=col(gr,1.6),width=1)
  if key=='lens_etch':
   for i in range(12):dr.line((5+i*6,13,5+i*6,13-(8 if i%3==0 else 4)),fill=col(ce,.8),width=1)
   dr.polygon([(24,18),(27,14),(30,18)],fill=col(am))
  A.paste(img,(x,y))
 # Reflected polar sky and angular amber falloff; static artwork, not a reflective shader.
 W=52;yy,xx=np.mgrid[:W,:W];x=(xx-25.5)/25.5;y=(yy-25.5)/25.5;r=(x*x+y*y)**.5
 f=.47+.45*np.exp(-((x-.14)**2+(y-.38)**2)*2.8)-.14*np.clip(r,0,1)
 facet=((xx//6+2*(yy//8))%4-1.5)*.036
 band=np.maximum(0,1-abs((y+.43+x*.24))/.079)*np.clip((.86-r)*4,0,1)
 ar=(f+facet)[:,:,None]*gl+band[:,:,None]*(np.array([128,138,146]) if skin in ('object','rust','solar') else np.array([140,153,166]))
 ar+=np.where((r>.71)&(r<.79),.11,0)[:,:,None]*gl
 A.paste(Image.fromarray(np.uint8(np.clip(ar,0,255))),(172,421));return A
