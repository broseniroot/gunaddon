"""Root-local grip choreography and native Y-basis conversion; game artwork only."""
import numpy as np
from scipy.spatial.transform import Rotation as R
from meshkit import rotation,clamp
from prop import p3
SIG=np.array([-1.,1.,-1.]);Z=np.zeros(3)
def native_angle(a):return clamp(np.asarray(a)*SIG)
def geoplane(g):
 from copy import deepcopy
 k=deepcopy(g)
 for b in k['minecraft:geometry'][0]['bones']:
  for x in [b]+b.get('cubes',[]):
   if 'rotation' in x:x['rotation']=native_angle(x['rotation'])
 return k
def vt(track,t,base=Z):
 if track is None:return np.array(base,float)
 if isinstance(track,list):return np.asarray(track,float)
 ss=sorted((float(k),np.asarray(v)) for k,v in track.items());ii=np.searchsorted([z[0] for z in ss],t,side='right')
 if not ii:return ss[0][1]
 if ii==len(ss):return ss[-1][1]
 u,x=ss[ii-1];v,y=ss[ii];return x+(y-x)*(t-u)/(v-u)
def raise01(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def plateau(f,a,b,c,d):return raise01((f-a)/(b-a))*(1-raise01((f-c)/(d-c)))
def remap_hands(M):
 # Pivots are artist coordinates read by the native game exporter, not sizes of a real-world object.
 P={'gun_body':p3(430,250),'bolt':p3(438,229),'bolt_handle':p3(438,228,18),'magazine':p3(531,288)}
 def tr(n,rows,tm,v):
  p=P[n];o=rows.get(n,{});return p+vt(o.get('position'),tm)+rotation(vt(o.get('rotation'),tm))@(v-p)
 for n,c in M.items():
  rows=c['bones']
  if not ('righthand' in rows or 'lefthand' in rows) or n=='static_idle':continue
  t=c['animation_length']
  for s in ['righthand','lefthand']:
   if not rows.get(s,{}).get('position'):continue
   old=rows[s]['position'];times={0,t}
   if isinstance(old,dict):times.update(map(float,old))
   track_bones=('gun_body','bolt_handle','bolt') if 'right' in s else ('gun_body','magazine')
   for bn in track_bones:
    for k in ('rotation','position'):
     v=rows.get(bn,{}).get(k)
     if isinstance(v,dict):times.update(map(float,v))
   relevant=any(bn in rows for bn in track_bones)
   if not relevant:continue
   times.update(np.linspace(0,t,max(2,int(np.ceil(t*20))+1)))
   wrist=np.array([6 if s=='righthand' else -6,19,8.]);coords={}
   for tm in sorted(times):
    f=tm/t;pt=wrist+vt(old,tm);wt=0;tar=pt
    if n.startswith('reload_') and 'magazine' in rows and s=='lefthand':
     wt=plateau(f,.12,.21,.86,.96);tar=tr('magazine',rows,tm,p3(533,330,-52))
    if n in ('bolt_needle','recover_eclipse') and s=='righthand':
     wt=plateau(f,*( (.10,.28,.74,.92) if n=='bolt_needle' else (.08,.28,.52,.71) ));tar=tr('bolt',rows,tm,tr('bolt_handle',rows,tm,p3(420,294,75.5)))
    vtgt=(1-wt)*pt+wt*tar
    if s=='righthand' and n in ('reload_tactical','reload_empty','reload_eclipse','check_magazine'):
     vtgt=vtgt+np.array([.365*plateau(f,0,.055,.94,1.),0.,0.]) # clearance for outer Steve sleeve, retaining intentional palm contact
    if n=='recover_eclipse' and s=='righthand':vtgt=vtgt+np.array([.22*plateau(f,.12,.18,.20,.24),0.,0.])
    ans=tr('gun_body',rows,tm,vtgt)-wrist;coords[f'{tm:.4f}']=clamp(ans)
   rows[s]['position']=coords
def encode_motion(M):
 for name,c in M.items():
  for bn,row in c['bones'].items():
   if 'rotation' not in row or bn in ('lefthand','righthand'):continue # official hand Euler axes are already native
   v=row['rotation'];row['rotation']={k:native_angle(x)for k,x in v.items()} if isinstance(v,dict) else native_angle(v)
def delta_from_baked(rest,cur):
 return clamp(R.from_matrix(rotation(rest).T@rotation(cur)).as_euler('xyz',degrees=True))
def route_sleeves(M):
 # Preserve original hand roll, wrist targets and all timings. Direct the upper sleeve away from the case.
 # Input is the native hand convention; the non-hand drawing transform is converted later.
 for cl in M.values():
  for bn,sg,base in [('righthand',1,[101,15,-169]),('lefthand',-1,[105,-23,-151])]:
   row=cl['bones'].get(bn,{})
   if 'rotation' not in row:continue
   v=row['rotation'];last=None
   def adjust(a):
    nonlocal last
    a=np.array(a);A=rotation(a*SIG);d=A@np.array([0.,-1.,0.]);d0=rotation(np.array(base)*SIG)@np.array([0.,-1.,0.])
    target=np.array([sg*.52,-.51,.73])+.13*(d-d0);target/=np.linalg.norm(target);axis=np.cross(d,target);lm=np.linalg.norm(axis)
    Q=R.from_rotvec(axis/lm*np.arctan2(lm,np.clip(d@target,-1,1))).as_matrix() if lm>1e-8 else np.eye(3)
    e=R.from_matrix(Q@A).as_euler('xyz',degrees=True)*SIG
    ref=last if last is not None else a
    cand=[e,np.array([e[0]+180,180-e[1],e[2]+180])]
    cand=[ref+((q-ref+180)%360)-180 for q in cand];last=min(cand,key=lambda q:np.linalg.norm(q-ref));return clamp(last)
   row['rotation']=adjust(v) if isinstance(v,list) else {k:adjust(v[k])for k in sorted(v,key=float)}
