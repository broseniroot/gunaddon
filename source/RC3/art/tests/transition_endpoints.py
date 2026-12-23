"""Compare every emitted visible-geometry face at both ends of six mode paths and 12 support transitions. Offline test."""
from pathlib import Path
import numpy as np,sys,json
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'src'));from stage047 import rig,AN
from functools import lru_cache
@lru_cache
def capture(mode,clip,t,supported):
 fs=rig(mode,'object',clip,t,arms=False,supported=supported);return np.array([w for w,n,u,tx,k in fs]),[k for w,n,u,tx,k in fs]
def cmp(a,b):
 x,k=capture(*a);y,k2=capture(*b);assert k==k2,(len(k),len(k2))
 e=np.linalg.norm(x-y,axis=2).max(axis=1)
 return float(e.max()),str(k[int(e.argmax())])
out=[]
for a in ('needle','echo','eclipse'):
 for b in ('needle','echo','eclipse'):
  if a==b:continue
  n='mode_'+a+'_to_'+b;t=AN[n]['animation_length']
  for supp in (False,True):
   r1=cmp((a,n,0,supp),(a,'static_idle',0,supp));r2=cmp((a,n,t,supp),(b,'static_idle',0,supp))
   out.append({'clip':n,'supported':supp,'start':r1,'end':r2})
 for n,x,y,baked in [('bipod_deploy',False,True,False),('bipod_deploy_settle',False,True,True),('bipod_retract',True,False,False),('bipod_retract_from_supported',True,False,True)]:
  t=AN[n]['animation_length'];r1=cmp((a,n,0,baked),(a,'static_idle',0,x));r2=cmp((a,n,t,baked),(a,'static_idle',0,y));out.append({'clip':n,'mode':a,'baked':baked,'start':r1,'end':r2})
res={'comparison_count':len(out)*2,'max_vertex_endpoint_delta_model_units':max(max(q['start'][0],q['end'][0]) for q in out),'comparisons':out};(D/'tests/transition-geometry-endpoints.json').write_text(json.dumps(res,indent=2)+'\n');print(res['comparison_count'],res['max_vertex_endpoint_delta_model_units'],sorted(out,key=lambda q:q['end'][0],reverse=True)[:2]);assert res['max_vertex_endpoint_delta_model_units']<.015
