"""Image-space rear-lens occlusion regression against current actual exported model; not a TaCZ ADS test."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from stage047 import *
from publish_plates import stamp
tests=[]
for mode in ('needle','echo','eclipse'):
 fs=rig(mode,'object','static_idle',0,False);eye=p3(131,157,0);d=np.asarray([0.,0.,-1.]);mode_samples=[]
 for dx,dy in ((0,0),(.18,0),(-.18,0),(0,.18),(0,-.18)):
  P=eye+np.asarray([dx,dy,0]);hits=[]
  for w,n,uv,tx,k in fs:
   den=d@n
   if den>=-.0001:continue
   l=((w[0]-P)@n)/den
   if l<0:continue
   a=w[1]-w[0];b=w[3]-w[0];A=np.column_stack([a,b]);ab=np.linalg.lstsq(A,(P+l*d)-w[0],rcond=None)[0]
   if ab.min()<-.00001 or ab.max()>1.00001:continue
   u=uv['uv'][0]+ab[0]*uv['uv_size'][0];v=uv['uv'][1]+ab[1]*uv['uv_size'][1];c=tx[int(v),int(u)]
   if c[3]>80:hits.append((l,k,float(u),float(v),c.tolist()))
  _,k,u,v,c=min(hits);assert k=='scope_eyepiece' and 172<=u<=224 and 421<=v<=473 and c[0]>1.4*c[2]
  mode_samples.append({'offset':[dx,dy],'first_surface':k,'uv':[round(u,2),round(v,2)],'rgba':c})
 tests.append({'mode':mode,'samples':mode_samples})
(ROOT/'tests/rear-glass.json').write_text(json.dumps(tests,indent=2));print('15/15 unobstructed amber ocular pixels')
fs=rig('needle','object','static_idle',0,False);r=render(fs,(.61,.19,.78),(1040,410),center=p3(372,159,0),span=16.5,ss=2,shadow=True)
stamp(r,'09  /  Задняя линза','Задний торец не скрывает янтарную вставку • реальная внешняя геометрия, не HUD').save(PRE/'09-ocular-corrected.jpg',quality=94)
