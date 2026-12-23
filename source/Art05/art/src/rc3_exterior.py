"""Studio-only transform/visual hierarchy for the 047 Minecraft prop. No functional construction geometry."""
from scipy.spatial.transform import Rotation as Rot
import numpy as np
from prop import p3,SC
from meshkit import rotation,clamp
LEG_ART={'bipod_left':[-111.,4.,11.],'bipod_right':[112.,3.,-11.]}
def feet_inverse(a):return clamp(Rot.from_matrix(rotation(a).T).as_euler('xyz',degrees=True))
def supports():return {**{b:{'rotation':v} for b,v in LEG_ART.items()},**{b.replace('bipod_','bipod_foot_'):{'rotation':feet_inverse(v)}for b,v in LEG_ART.items()}}
def prepare(a,b):
 # The upper module is stowed on the *far exterior side*, never inside the main glass/casing.
 # Both rigid moving pieces orbit the same painted display hinge; the lens follows the pod.
 hinge=b.pt(527,141,-20)
 for n in ('echo_sensor','echo_sensor_base'):b.b[n]['pivot']=list(hinge)
 b.parts=[v for v in b.parts if not(v[0]=='echo_sensor_base' and ('strut' in v[1].lower() or 'sensor link' in v[1].lower()))]
 p=np.array([558.,141.,-20.]);q=np.array([598.,90.,-5.]);mid=(p+q)/2;v=p3(*p)-p3(*q);z=v/np.linalg.norm(v);x=np.array([1.,0.,0.]);x-=x@z*z;x/=np.linalg.norm(x);y=np.cross(z,x);er=Rot.from_matrix(np.stack([x,y,z],axis=1)).as_euler('xyz',degrees=True)
 b.box('echo_sensor_base','Fold-out sensor stay',*mid,np.linalg.norm(v)/SC,12.5,14,'graphite',clamp(er),d=0)
 if not b.lod:
  for side,face in [(1,'east'),(-1,'west')]:
   for u,v,ll,hh,mat in [(560,67,12,2.6,'amber'),(560,71,7,1.9,'amber'),(601,64,14,1.6,'graphite'),(601,67.5,9,1.4,'graphite')]:
    b.box('echo_sensor','Survey hood enamel index '+str((side,u,v)),u,v,side*17.70,ll,hh,.12,mat,visible=(face,))
 b.box('ads_hide','Fixed survey cradle',558,143,-15,19,11,25,'metal',d=0)
 # Separate the two support legs at the mesh, joint AND child shoe instead of overlapping their graphics.
 for n in ('bipod_left','bipod_foot_left','bipod_right','bipod_foot_right'):
  k=1 if n.endswith('left') else -1;a.b[n]['pivot'][0]+=k*11*SC
 l=[]
 for bn,n,c,mat,ds,tile,vis in a.parts:
  if bn in ('bipod_left','bipod_foot_left','bipod_right','bipod_foot_right','bipod_root'):
   k=(1 if ds[2]>0 else -1) if bn=='bipod_root' else (1 if bn.endswith('left') else -1);shift=k*11*SC
   c['origin'][0]=round(c['origin'][0]+shift,5)
   if 'pivot' in c:c['pivot'][0]=round(c['pivot'][0]+shift,5)
   ds=tuple([*ds[:2],ds[2]+k*11,*ds[3:]])
  l.append((bn,n,c,mat,ds,tile,vis))
 a.parts=l
 # Tiny authored depth separations for two pieces intentionally joined along a seam. No per-frame work.
 for prop in [a,b]:
  for bn,n,c,mat,ds,tile,vis in prop.parts:
   shift=np.zeros(3);shrink=np.zeros(3)
   if n in ('Guard rear','Rear guard','Curved control return'):shrink[0]=.065
   if n=='Carbon inner diagonal':shrink[0]=.105
   if n=='Magazine release':shift[0]=.044
   # Two coincident painted terminal polygons became visible only in the new RC3 inspection angle.
   # The rubber graphic has a 0.045-model-unit lip; do not change its hand parent, keys or UV.
   if n=='Magazine shoe':shift[2]=.045
   # Stacked pixel-art prisms on the lens end are meant to overlap at their seams, but not
   # to put distinct painted end polygons on exactly the same plane. Inset per face index.
   if n.startswith(('Ocular physical bezel facet ','Rear stepped ring facet ','Titan objective band facet ')):
    shrink[2]=.008*(1+int(n.rsplit(' ',1)[-1]))
   if n.startswith('Ceramic sensor hood.'):shift[1]=.081
   if n in ('Sensor outer flank','Sensor inner flank'):shrink[2]=.061
   if n.startswith(('Faceted black bezel facet','Fine grip ring facet','Brushed ocular band facet')) and int(n.rsplit(' ',1)[-1])%2:shrink[2]=.034
   if n.startswith('Asymmetric visor brow.'):shift[1]=.019
   if not (np.any(shift) or np.any(shrink)):continue
   c['origin']=clamp(np.array(c['origin'])+shift+shrink*.5);c['size']=clamp(np.array(c['size'])-shrink)
   if 'pivot' in c:c['pivot']=clamp(np.array(c['pivot'])+shift)
