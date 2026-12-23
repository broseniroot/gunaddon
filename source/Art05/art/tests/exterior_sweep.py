"""Dense OBB separator test on independent *visible exterior* parts; excludes legitimate axle/hinge contact."""
from pathlib import Path
import sys,json,argparse
D=Path(__file__).resolve().parents[1];p=argparse.ArgumentParser();p.add_argument('label');p.add_argument('--art',type=Path,default=D);p.add_argument('--hz',type=int,default=80);a=p.parse_args();sys.path.insert(0,str(a.art/'src'))
from stage047 import getg,sample,rotation,transform,ANCH,AN
import numpy as np
from functools import lru_cache
@lru_cache
def data(mode,sup):
 out=[]
 for g in getg(mode,False,sup):
  bs=g['minecraft:geometry'][0]['bones'];names=[n['name'] for n in bs];parts=[]
  for i,b in enumerate(bs):
   for c in b.get('cubes',[]):
    if not c.get('uv') or b['name'] in ('division','ocular_scope','righthand_pos','lefthand_pos'):continue
    h=np.asarray(c['size'])/2
    if h.min()<.025:continue
    m=transform(c.get('pivot',b['pivot']),c.get('rotation',[0.,0.,0.]));vc=m[:3,:3]@(np.array(c['origin'])+h)+m[:3,3];parts.append((i,b['name'],vc,m[:3,:3],h))
  parts=tuple(zip(*parts));out.append((bs,names,np.array(parts[0]),np.array(parts[1]),*[np.array(l) for l in parts[2:]]))
 return out
def meshes(mode,cl,t,sup=False):
 an=sample(cl,t);N=[];P=[];R=[];H=[]
 for k,(bs,ns,idx,names,cc,rot,half) in enumerate(data(mode,sup)):
  m=[]
  for i,b in enumerate(bs):
   n=b['name'];pr=m[ns.index(b['parent'])] if b.get('parent') else (attach if k else np.eye(4));v=an.get(n,{});rr=rotation(b.get('rotation',[0,0,0]))@rotation(v.get('rotation',[0,0,0]));pivot=np.array(b['pivot']);M=np.eye(4);M[:3,:3]=rr;M[:3,3]=pivot+v.get('position',np.zeros(3))-rr@pivot;m.append(pr@M)
  if not k:
   tr=np.eye(4);tr[:3,3]=ANCH;attach=m[ns.index('scope_pos')]@tr
  boo=np.array(m)[idx];P.extend(np.einsum('kij,kj->ki',boo[:,:3,:3],cc)+boo[:,:3,3]);R.extend(boo[:,:3,:3]@rot);N.extend(names);H.extend(half)
 N,P,R,H=np.array(N),np.array(P),np.array(R),np.array(H)
 # Distinguish the designed mating joint from actual clipping of the exposed sensor stay.
 # Exclude the lowest 40% of the stay adjacent to its mounting saddle. Test the long exterior segment independently.
 b=np.where(N=='echo_sensor_base')[0];sensor=P[np.isin(N,['echo_sensor','echo_sensor_lens'])]
 for i in b:
  ax=int(np.argmax(H[i]));ep=R[i,:,ax]*H[i,ax];sign=1. if np.min(np.linalg.norm(sensor-(P[i]+ep),axis=1)) < np.min(np.linalg.norm(sensor-(P[i]-ep),axis=1))else -1.
  h=H[i].copy();h[ax]*=.6;N=np.append(N,'exposed_stay');P=np.vstack([P,P[i]+.4*sign*ep]);R=np.concatenate([R,R[i:i+1]]);H=np.vstack([H,h])
 return N,P,R,H
def pair(N,P,R,H,partsA,partsB):
 I=np.where(np.isin(N,partsA))[0];J=np.where(np.isin(N,partsB))[0];h=np.einsum('kij,kj->ki',abs(R),H)
 mask=(abs(P[I,None]-P[None,J])<h[I,None]+h[None,J]-.012).all(2);x,y=np.where(mask)
 if not len(x):return 0,0,0,()
 ii,jj=I[x],J[y];RA,RB=R[ii].transpose(0,2,1),R[jj].transpose(0,2,1);axes=np.concatenate((RA,RB,np.cross(RA[:,:,None,:],RB[:,None,:,:]).reshape(-1,9,3)),axis=1);ll=np.linalg.norm(axes,axis=2,keepdims=True);axes=axes/np.where(ll>1.e-6,ll,1)
 rad=lambda Q,h:np.einsum('kma,ka->km',abs(axes@Q),h)
 pen=rad(R[ii],H[ii])+rad(R[jj],H[jj])-abs(np.einsum('kmi,ki->km',axes,P[ii]-P[jj]));pen[ll[:,:,0]<1e-6]=1e5;sep=pen.min(1);ix=np.argmax(sep);return int(np.sum(sep>.05)),int(np.sum(sep>.16)),max(0.,float(sep[ix])),(str(N[ii[ix]]),str(N[jj[ix]]))
groups={'sensor_envelope_vs_fixed_optics':(['echo_sensor','echo_sensor_lens'],['scope_front','scope_rear','scope_eyepiece','ads_hide','scope_shade','scope_shade_inner','scope_shade_horn','scope_adjustment','scope_cap','mount']),'left_vs_right_support_and_shoes':(['bipod_left','bipod_foot_left'],['bipod_right','bipod_foot_right']),'top_vs_lower_shell':(['forearm_panel_top'],['forearm_panel_bottom'])}
groups['exposed_sensor_stay_vs_fixed_optics']=(['exposed_stay'],groups['sensor_envelope_vs_fixed_optics'][1])
summary={};details=[]
for s,z in [('needle','echo'),('echo','eclipse'),('eclipse','needle'),('echo','needle'),('needle','eclipse'),('eclipse','echo'),('eclipse','deploy'),('eclipse','retract')]:
 cl='bipod_'+z if z in ['deploy','retract'] else 'mode_'+s+'_to_'+z;T=AN[cl]['animation_length'];ts=np.linspace(0,T,int(np.ceil(T*a.hz))+1);results={}
 for t in ts:
  shapes=meshes(s,cl,t)
  for key,(i,j) in groups.items():
   n,h,d,pairname=pair(*shapes,i,j);v=results.setdefault(key,{'frames_total':0,'meaningful_overlap_frames':0,'deep_frames':0,'worst':0,'pair':[],'worst_t':None});v['frames_total']+=1;v['meaningful_overlap_frames']+=int(n>0);v['deep_frames']+=int(h>0)
   if d>v['worst']:v.update(worst=round(d,6),pair=pairname,worst_t=round(t,4))
 summary[cl]=results
(D/'tests'/('exterior-sweep-'+a.label+'.json')).write_text(json.dumps({'probe_hz':a.hz,'collisions':'Positive volume penetration >0.05 exterior display units; .16 deep. SAT test uses 15 axes of textured cuboids. Intentional base/hinge docking and cosmetic inner skins excluded. Raw outside shape only, not live game.','cases':summary},indent=2));print(a.label,[(k,[(n,z['deep_frames'],z['worst'])for n,z in v.items()])for k,v in summary.items()])
