"""Interior-only sampled arm-core test. No claim of exhaustive polygon collision or live client acceptance."""
from pathlib import Path
import numpy as np,sys,json
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'src'));from stage047 import getg,sample,rotation,transform,ANCH
from collections import Counter
from functools import lru_cache
@lru_cache
def models(mode):
 ds=[]
 for g in getg(mode,False,False):
  b=g['minecraft:geometry'][0]['bones'];parts=[];index={q['name']:i for i,q in enumerate(b)}
  for i,q in enumerate(b):
   for c in q.get('cubes',[]):
    if not c['uv'] or q['name'] in ('righthand_pos','lefthand_pos','division','ocular_scope'):continue
    p=c.get('pivot',q['pivot']);m=transform(p,c.get('rotation',[0,0,0]));h=np.array(c['size'])/2
    if np.min(h)<=.10:continue
    cent=m[:3,:3]@(np.array(c['origin'])+h)+m[:3,3]
    parts.append((i,q['name'],m[:3,:3],cent,h))
  ds.append((b,index,parts))
 return ds
def boxes(mode,n,t):
 anim=sample('static_idle',0)
 for k,x in sample(n,t).items():anim.setdefault(k,{}).update(x)
 output=[];names=[]
 for ig,(bs,index,parts) in enumerate(models(mode)):
  mats=[];parent=np.eye(4)
  if ig:parent=scope
  for b in bs:
   k=b['name'];a=anim.get(k,{});p=np.array(b['pivot']);m=np.eye(4);r=rotation(b.get('rotation',[0,0,0]))@rotation(a.get('rotation',[0,0,0]));m[:3,:3]=r;m[:3,3]=p+a.get('position',np.zeros(3))-r@p
   mats.append((mats[index[b['parent']]] if b.get('parent') else parent)@m)
  if not ig:
   add=np.eye(4);add[:3,3]=ANCH;scope=mats[index['scope_pos']]@add
  for i,bn,rr,cp,h in parts:
   m=mats[i];output.append((m[:3,:3]@rr,m[:3,:3]@cp+m[:3,3],h));names.append(bn)
 return [np.array(x)for x in zip(*output)],names
rows=json.loads((D/'work/native-skins-poses.json').read_text())['samples'];tot=0;hit=Counter();tested=Counter();worst=[];samples=0
for row in rows:
 if 'native_skins' not in row:continue
 n=row['clip'];samples+=1;mode='eclipse' if 'eclipse' in n or n in ('inspect_service','inspect_rare') else 'needle'
 (rot,cent,h),name=boxes(mode,n,row['time'])
 for side,surf in row['native_skins'].items():
  x=np.array(surf[-8:]);ends=(x[:4],x[4:]);hand=np.array(row['rw' if side.endswith('right') else 'lw'])
  # In both stock skin geometries the four coplanar end vertices are emitted contiguously.
  if np.linalg.norm(ends[0].mean(0)-hand)<np.linalg.norm(ends[1].mean(0)-hand):ends=ends[::-1]
  p=[]
  for f in (.10,.25,.42):
   q=ends[0]*(1-f)+ends[1]*f;mid=q.mean(0);p.append(mid);p.extend(mid+(v-mid)*.48 for v in q)
  p=np.asarray(p);local=np.einsum('qpi,qij->qpj',p[None,:,:]-cent[:,None,:],rot);penetration=(h[:,None,:]-abs(local)).min(axis=2);boxesx,pts=np.nonzero(penetration>.10);tot+=len(p);tested[(n,side)]+=len(p)
  if len(pts):
   hit[(n,side)]+=len(set(map(int,pts)));j,k=np.unravel_index(np.argmax(penetration),penetration.shape);worst.append((round(float(penetration[j,k]),3),n,round(row['time'],2),side,name[j],len(set(pts))))
out={'native_frame_poses':samples,'skin_arm_paths':samples*4,'interior_sample_points':tot,'testing':'15 points in central upper 42% of each standard/slim sleeve. Ignores natural hand/grip overlap, helper planes, surfaces shallower than 0.10 display units. Scene hull only, not GPU/unknown custom skins.','sample_points_with_intersection':sum(hit.values()),'worst':sorted(worst,reverse=True)[:12],'counts_by_clip_arm':{f'{a}/{b}':c for (a,b),c in hit.items()}}
(D/'tests/native-upper-arm-intersections.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ('testing','counts_by_clip_arm')},ensure_ascii=False))
