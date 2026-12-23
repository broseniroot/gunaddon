"""Canonical self-contained artist files and regression against split native visual layers."""
from build import *
from meshkit import tree_faces
from copy import deepcopy
def assembled(gs,helpers=False):
 out=deepcopy(gs[0]); A=out['minecraft:geometry'][0]['bones']; B=deepcopy(gs[1]['minecraft:geometry'][0]['bones']); s=next(b for b in A if b['name']=='scope_pos')
 off=np.asarray(s['pivot'])
 assert np.allclose(off,ANCH)
 a={b['name'] for b in A}; overlap={b['name'] for b in B} & a
 assert not overlap,overlap
 for b in B:
  if not helpers and b['name'] in ('division','ocular_scope','scope_view','rangefinder_text_show_pos'):continue
  if 'parent' not in b:b['parent']='scope_pos'
  b['pivot']=clamp(np.array(b['pivot'])+off)
  for c in b.get('cubes',[]):
   c['origin']=clamp(np.asarray(c['origin'])+off)
   if 'pivot'in c:c['pivot']=clamp(np.asarray(c['pivot'])+off)
  A.append(b)
 return out
def produce():
 result={}
 for mode in ('needle','echo','eclipse'):
  gs=getg(mode,supported=False); G=assembled(gs)
  texture=Image.open(PACK/'textures/gun/uv/polaris.png');t=np.asarray(texture); a=list(tree_faces(G,t,skip=SKIP));b=compose(gs,texture,mode)
  assert all(aa[-1]==bb[-1] and aa[2]==bb[2] for aa,bb in zip(a,b)) and len(a)==len(b)
  e=max(np.abs(x[0]-y[0]).max() for x,y in zip(a,b));assert e<.000013,e
  aa=np.stack([x[0] for x in a]); texes=[PACK/('textures/gun/uv/polaris'+sf+'.png')for sf,*_ in SKINS.values()]
  an=json.loads((PACK/'animations/polaris.animation.json').read_text())
  po,op=combined(0)
  # Populate human-readable cube labels using the same ordered culled records as the exports.
  po.geom('polaris',uv_for(mode));op.geom('horizon24',uv_for(mode))
  labels={**op.labels,**po.labels}
  item=to_bbmodel(G,texes,'Polaris-047-Complete-'+mode,labels,an);p=ROOT/'sources'/('Polaris-047-Complete-'+mode.upper()+'.bbmodel')
  dump(p,item)
  for k in (0,1):
   views=[(-1,.007,.015),(-.64,.43,.84)];v=views[k];im=render(a,v,(990,345),margin=.965,shadow=False,ss=2)
   im.save(PRE/f'V4-assembled-{mode}-{k}.png')
  result[mode]={'native_composite_faces':len(b),'editable_visible_faces':len(a),'max_coordinate_difference':float(e),'texture_variants':len(item['textures']),'animation_clips':len(item['animations']),'editable_elements':len(item['elements'])}
 dump(ROOT/'tests/assembled-model.json',result)
if __name__=='__main__':produce()
