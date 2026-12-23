"""Order-dependent visible texels, measured on the exported game meshes. Not a gameplay capture."""
from pathlib import Path
import argparse,sys,json,collections,os
D=Path(__file__).resolve().parents[1];p=argparse.ArgumentParser();p.add_argument('label');p.add_argument('--art',type=Path,default=D);p.add_argument('--quick',action='store_true');a=p.parse_args()
sys.path.insert(0,str(a.art/'src'));from stage047 import rig,ANCH,AN;from raster import fit,proj,pixels,norm
from prop import p3
from functools import lru_cache
from build import getg,combined,uv_for
@lru_cache
def sourcenames(mode):
 names=[]
 for q,g in zip(combined(0),getg(mode,False,False)):
  q.geom('lookup',uv_for(mode))
  for b in g['minecraft:geometry'][0]['bones']:
   k=b['name']
   if k in ('division','ocular_scope','lefthand_pos','righthand_pos'):continue
   for i,c in enumerate(b.get('cubes',[])):
    names.extend([(k+':'+q.labels.get((k,i),k)+':'+face)for face in c.get('uv',{})])
 return names
import numpy as np
from PIL import Image
def examine(faces,view,size,c,s,names):
 assert len(names)==len(faces)
 W,H=size;camera=fit(np.stack([v[0]for v in faces]),view,size,.93,center=c,span=s);deep=np.full((H,W),-1.e6);first=np.full((H,W),-1,np.int32);last=first.copy();fpx=np.zeros((H,W,3),np.uint8);lpx=fpx.copy()
 for i,(w,n,uv,tx,k) in enumerate(faces):
  if np.dot(n,camera[2])<.005:continue
  q=pixels(proj(w,camera),W,H)
  if not q:continue
  sl,u,v,m,z=q;dd=deep[sl];mask=m&(z>=dd-.00008)
  if not mask.any():continue
  j,h=np.nonzero(mask);U,V=u[j,h],v[j,h];ux,uy=uv['uv'];sx,sy=uv['uv_size'];co=tx[np.clip((uy+sy*V).astype(int),0,tx.shape[0]-1),np.clip((ux+sx*U).astype(int),0,tx.shape[1]-1)]
  active=co[:,3]>127;j,h,co=j[active],h[active],co[active,:3]
  # Only equal exposed surfaces; occluded faces are replaced by the nearest opaque texel.
  take=z[j,h]>dd[j,h]+.00008;first[sl][j[take],h[take]]=i;fpx[sl][j[take],h[take]]=co[take];last[sl][j,h]=i;lpx[sl][j,h]=co;dd[j,h]=np.maximum(dd[j,h],z[j,h])
 delta=np.abs(fpx.astype(np.int16)-lpx).max(2);amb=(first!=last)&(first>=0)&(delta>=3)
 lst=collections.Counter()
 for (i,j),k in zip(*np.unique(np.stack((first[amb],last[amb]),axis=1),axis=0,return_counts=True)):
  lst[(names[i],names[j])]+=int(k)
 rgb=np.where((first>=0)[:,:,None],fpx,np.array([209,212,204],np.uint8)).astype('uint8');rgb[amb]=[220,44,103]
 normals=np.asarray([q[1]for q in faces]);ids=np.flatnonzero(amb);flat1=first.ravel()[ids];flat2=last.ravel()[ids];parallel=np.abs(np.einsum('ij,ij->i',normals[flat1],normals[flat2]))>.999999
 return {'pixels':int((first>=0).sum()),'ambiguous':int(amb.sum()),'also_coplanar_parallel':int(parallel.sum()),'owners':[(x,y,n)for (x,y),n in lst.most_common(100)]},Image.fromarray(rgb)
def run():
 cases=[]
 for mode in ['needle','echo','eclipse']:
  for side in [1,-1]:
   cases.append((mode,'static_idle',0,side,mode+'-static-'+str(side)))
 if not a.quick:cases.extend([('needle','mode_needle_to_echo',.34,1,'N-E'),('echo','mode_echo_to_eclipse',.56,-1,'E-E'),('eclipse','bipod_deploy',.25,-1,'open-foot'),('needle','reload_tactical',1.28,-1,'mag')])
 stats={};q=a.art/'work'
 for mode,clip,t,sg,name in cases:
  fs=rig(mode,'object',clip,t,False,supported=False);r,img=examine(fs,(sg,.13,-.19),(960,318),p3(623,248,0),70.,sourcenames(mode));stats[name]=r
  if 'needle-static' in name:img.save(D/'work'/('surface-'+a.label+'-'+name+'.png'))
 dest=D/'tests'/('surface-order-'+a.label+'.json');dest.write_text(json.dumps({'scope':'At 960x318/model, nearest exposed texels through 10 specified external poses/views, depth tolerance 0.00008 studio units, min RGB difference 3. No universal graphics claims.','cases':stats,'total_compared_model_pixel_samples':sum(n['pixels']for n in stats.values()),'total_order_dependent_different_pixels':sum(n['ambiguous']for n in stats.values())},indent=2));print(a.label,{k:r['ambiguous'] for k,r in stats.items()},flush=True)
if __name__=='__main__':run()
