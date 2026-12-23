"""Quantify skin geometry and scene-space locator contact from actual native emitted vertices; not a client screenshot."""
import json,sys,os
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'src'));from build import getg,VERTS,rotation
args=sys.argv[1:];src=Path(args[0]) if args else D/'work/native-skins-poses.json';scope='RC1-before' if 'before' in src.name else 'RC2-after'
v=json.loads(src.read_text());R=v['samples'];result={}
for name in ['bolt_needle','recover_eclipse','reload_tactical','reload_empty','reload_eclipse']:
 r=[a for a in R if a['clip']==name];mx=max(x['time'] for x in r);lo,hi=(.28,.74) if name=='bolt_needle' else (.28,.52) if name=='recover_eclipse' else (.21,.86);side,tg=('rw','handle') if name in ['bolt_needle','recover_eclipse']else('lw','mag');ss=[float(np.linalg.norm(np.asarray(x[side])-x[tg]))for x in r if lo<=x['time']/mx<=hi]
 result[name]={'locked_window_samples':len(ss),'median_locator_error':round(float(np.median(ss)),6),'max_locator_error':round(max(ss),6)}
model=getg('needle',False,False)[0]['minecraft:geometry'][0];bone={b['name']:b for b in model['bones']};shapes=0;meshmax=0
if scope.startswith('RC2'):
 for bn,rows in v['static_cube_vertices'].items():
  for cube,raw in zip(bone[bn].get('cubes',[]),rows):
   if not cube['uv']:continue
   pivot=np.array(cube.get('pivot',bone[bn]['pivot']));vs=(np.array(cube['origin'])+VERTS*np.array(cube['size'])-pivot)@rotation(cube.get('rotation',[0,0,0])).T+pivot
   pts=np.asarray(raw).reshape(-1,4,3);valid=[pp for pp in pts if np.max(np.ptp(pp,axis=0))>.0001]
   if not valid:continue
   arr=np.concatenate(valid);x=float(cdist(arr,vs).min(axis=1).max());meshmax=max(meshmax,x);shapes+=1
tsh={}
for arm in ('classic_right','classic_left','slim_right','slim_left'):
 pts=[np.asarray(a['native_skins'][arm]) for a in R if 'native_skins' in a]
 assert len(pts) and min([len(p)for p in pts])>=16
 tsh[arm]={'native_samples':len(pts),'min_distinct_sleeve_and_body_vertices':min(len(p)for p in pts)}
out={'scope':scope,'frame_count':len(R),'contact_errors_in_model_coordinates':result,'native_sampled_skin_vertices':tsh,'static_cuboids_actual_compiled_vertices':shapes,'maximum_compiled_vertex_error_from_art_surfaces':meshmax,'interpretation':'Game art units, not real dimensions; compares wrist control with intentional exterior artistic contact anchor, not visible finger surface. Offline vanilla geometry, no live player/controller/graphics.','notes':'NativePosition/renderer transforms genuinely sampled: hard-clipping not universally excluded, especially with custom skins/modifiers.'}
print(json.dumps(out,ensure_ascii=False));(D/'tests'/('native-probe-'+scope+'.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
if scope.startswith('RC2'):
 assert max(x['max_locator_error'] for x in result.values())<.12,(result,'native FK drift exceeded')
 assert meshmax<.003,(meshmax,'static native mesh-vs-reference basis mismatch')
