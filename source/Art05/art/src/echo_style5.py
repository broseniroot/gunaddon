"""ECHO / Art5. An exterior graphic badge for the imaginary Minecraft survey module.
No changes to its transforms, pivot anchors, animations, game data or optical functionality."""
import math
from PIL import Image,ImageDraw
import numpy as np
# Distinct islands in previously unused pixels above the original paint silhouette.
# Outline is hand painted; these are material/ID graphics, not a second lens.
T={'aft':(47,34,52,30),'ramp':(104,34,53,30),'side':(162,34,103,30),'crown':(271,34,55,30),'front':(332,34,36,30),'sole':(373,34,31,27),'edge':(410,34,30,27),'trim':(446,34,56,28)}
def color(a,k=1,add=0):return tuple(np.clip(np.array(a)*k+add,0,255).astype('uint8').tolist())+(255,)
def paint(atlas,p):
 _,ce,gr,am,cu,gl=p
 c=color;ink=c(gr,.49);hard=c(gr,.82);light=c(ce,.89);rim=c(ce,.58);titan=c(ce,.65);bright=c(ce,1.03)
 for key,(u,v,w,h) in T.items():
  im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im)
  # Each tile has its own material field. No glow, no fragment-shader effect.
  for y in range(h):
   base=ce if key in ('crown','edge') else gr
   k=(.79 if key in ('ramp','aft','side','trim') else .9)+.21*(1-y/h);d.line((0,y,w,y),fill=c(base,k))
  if key=='ramp':
   # Frost-coloured, tapered back plate. Split trapezoid enclosing two dashes; no aperture.
   d.polygon([(0,0),(w-1,0),(w-1,h-1),(w-8,h-1),(w-11,8),(7,8),(5,h-1),(0,h-1)],fill=titan)
   d.polygon([(1,0),(w-2,0),(w-7,5),(6,5)],fill=light)
   d.line([(0,28),(4,25),(7,12)],fill=bright,width=2)
   d.polygon([(w-12,11),(w-9,12),(w-6,25),(w-9,25)],fill=c(ce,.52))
   d.polygon([(14,9),(39,9),(39,22),(35,25),(15,25),(12,21)],fill=ink)
   d.line((16,12,27,12),fill=c(am,1.04),width=2);d.line((19,16,30,16),fill=c(am,.83),width=2)
   d.line((19,22,33,22),fill=c(gr,1.4))
  if key=='aft':
   # Sealed rear stamp in the form of two offset horizontal bars (ECHO mark), NOT glass.
   d.polygon([(0,5),(5,0),(w-6,0),(w-1,5),(w-1,h-6),(w-7,h-1),(6,h-1),(0,h-6)],fill=c(ce,.53))
   d.polygon([(3,7),(8,3),(w-8,3),(w-4,7),(w-4,h-8),(w-8,h-5),(7,h-5),(3,h-8)],fill=c(gr,.87))
   d.line([(5,16),(5,8),(9,4),(27,4)],fill=c(ce,.85),width=1)
   d.polygon([(11,10),(27,10),(25,13),(9,13)],fill=c(am,.94));d.polygon([(23,16),(39,16),(37,19),(21,19)],fill=c(am,.79))
   d.line((10,22,18,22),fill=c(ce,.68));d.line((21,22,24,22),fill=c(ce,.62))
  if key=='side':
   d.polygon([(0,h-1),(0,15),(12,6),(45,5),(51,0),(w-1,0),(w-1,11),(83,11),(78,14),(55,14),(45,22),(18,22),(14,h-1)],fill=light)
   d.line([(0,16),(12,7),(43,7)],fill=bright,width=1)
   d.line([(22,25),(44,25),(55,18),(70,18)],fill=titan,width=1)
   d.polygon([(60,18),(86,18),(90,22),(87,25),(60,25)],fill=c(gr,.58))
   for x in (65,74):d.rectangle((x,19,x+4,22),fill=c(am,.94))
   # Original tiny asset label E2, ink applied in the opaque ceramic zone.
   d.line([(20,11),(16,11),(16,17),(20,17)],fill=ink);d.line((16,14,19,14),fill=ink)
   d.line([(22,11),(26,11),(26,14),(22,17),(26,17)],fill=ink)
  if key=='crown':
   d.polygon([(0,0),(w,0),(w,5),(w-7,7),(9,6)],fill=bright)
   d.line([(4,9),(4,h-7),(8,h-3),(16,h-3)],fill=rim,width=2)
   d.line([(46,7),(50,10),(50,21)],fill=rim);d.rectangle((16,8,37,11),fill=c(gr,.83));d.rectangle((19,8,27,9),fill=c(am,.92))
   d.line((10,16,12,16),fill=c(gr,1.13));d.line((10,18,14,18),fill=c(gr,1.13))
  if key=='front':
   # Existing little orange window is kept only on its front. Painted two-tone asymmetry.
   d.rectangle((0,0,w,h),fill=ink)
   d.polygon([(4,5),(8,3),(w-4,3),(w-4,h-6),(w-8,h-3),(4,h-3)],fill=c(gl,.58))
   d.polygon([(7,7),(10,5),(w-7,5),(w-7,11),(16,15),(7,15)],fill=c(gl,.88))
   d.line((9,7,23,7),fill=c(ce,1.03));d.line((9,8,16,8),fill=c(ce,.8));d.line((20,h-6,w-8,h-6),fill=c(gl,1.05))
  if key=='edge':
   d.line((0,2,w-1,2),fill=bright);d.line((2,h-4,w-1,h-4),fill=rim)
  if key=='trim':
   d.line((1,3,w-5,3),fill=titan);d.line((5,7,19,7),fill=rim);d.line((w-18,7,w-9,7),fill=c(am,.89))
  if key=='sole':
   d.line((1,4,w-2,4),fill=c(gr,1.22));d.line((3,h-2,w-2,h-2),fill=ink)
  atlas.paste(im,(u,v))
 return atlas
def uv(base):
 def fn(b,n,c,m,ds,t,vs):
  z=base(b,n,c,m,ds,t,vs)
  if not isinstance(t,str) or not t.startswith('e5/'):return z
  spec=t[3:].split(':');u,v,w,h=T[spec[0]]
  for f,d in z.items():
   if len(spec)>1 and f not in spec[1].split(','):continue
   d.update(uv=[u+.25,v+.25],uv_size=[w-.5,h-.5])
  return z
 return fn
def shape(q):
 p='echo_sensor';lens='echo_sensor_lens'
 q.parts=[v for v in q.parts if v[0] not in (p,lens)]
 x=q.box
 def B(n,u,v,xx,l,h,w,mat,tile=None,rot=None,vs=None,bn=p):x(bn,n,u,v,xx,l,h,w,mat,rot,tile=('e5/'+tile if tile else None),visible=vs)
 # Continuous single slope replaces the old staircase of stacked end faces.
 # Flat underside/ridge deliberately read as a sealed enamel box, not a rear eyepiece.
 B('E5 continuous lower keel',590,88.8,0,114,11.3,26.5,'metal','sole')
 B('E5 rear heel',535,85.7,0,24,14.1,24,'graphite','sole')
 B('E5 ceramic aft wall',524.7,85.2,0,5.0,15.3,25.0,'metal','aft:south')
 def stripe(n,p0,p1,z,th,w,mat,tx,faces):
  u,v=p0;U,V=p1
  # Local longitudinal axis points toward increasing drawing-u (-Z in native art).
  # Negative dy means a roof rising toward the front; its artwork is on the top face.
  B(n,(u+U)/2,(v+V)/2,z,math.hypot(U-u,V-v),th,w,mat,tx,[-math.degrees(math.atan2(V-v,U-u)),0,0],faces)
 stripe('E5 uninterrupted ceramic back bevel',(524.0,78.9),(554.0,58.6),0,4.3,27.2,'graphite','ramp:up',('up','west','east','north','south'))
 # Face the rear over a longer, softly faceted ceramic back instead of a vertical stack.
 # Fill beneath the slope with silhouettes, leaving the oblique smooth outer cap foremost.
 q.plate(p,'E5 taper below shoulder',[(524,82),(529,78),(553,61.5),(564,61.5),(565,89.5),(533,91),(524,88)],-13.4,13.4,'graphite',step=2.2 if not q.lod else 5.7)
 B('E5 forward graphite pod',606.4,75.3,0,97.2,35.2,29.6,'graphite','sole')
 B('E5 continuous high shoulder',585.9,58.8,0,65.0,5.3,29.4,'ceramic_shadow','crown:up')
 stripe('E5 graphite brow taper',(617.9,57.1),(641.4,62.0),0,4.2,29.3,'titan','trim:up',('up','east','west','north','south'))
 for s,f in [(1,'east'),(-1,'west')]:
  B('E5 lateral enamel '+f,591.5,73.7,s*15.15,77.0,23.4,1.25,'graphite','side:'+f,None,(f,'up','down','north','south'))
  if not q.lod:
   stripe('E5 tapered flank inlay '+f,(529.0,83.5),(549.0,69.5),s*13.65,4,1.0,'ceramic_shadow','edge:'+f,(f,'up','down'))
   B('E5 protective corner '+f,639.5,78.0,s*15.6,10.0,19.0,1.8,'metal','trim:'+f,None,(f,'up','down','north','south'))
 # Asymmetric little forward face: put the painted sensor window inside an angular dark hood.
 B('E5 front reveal',652.1,77,0,5.4,25.5,26.9,'rubber','sole')
 B('E5 side-eyed amber window',655.85,76.6,-.4,1.0,22,23,'glass','front:north',None,('north',),lens)
 B('E5 eyebrow',653.3,63.6,0,14,4.3,30.5,'graphite','trim:up')
 B('E5 lower chin',652,89.1,0,11.5,4.2,29.5,'metal','sole')
