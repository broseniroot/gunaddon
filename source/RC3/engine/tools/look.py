import re,sys,json,os,pathlib
from pathlib import Path
d=Path(__file__).resolve().parents[1]/'private-api'
cache=d/'lookup.json'
if not cache.exists():
 p=Path(os.environ.get("P047_MAPPINGS","./WORKSPACE/kordon-precision/game/audit/official")); x={'__file__':str(p/'names.py')};exec((p/'names.py').read_text().split("classes={")[0],x);r={}
 for (cl,n,par),(t,ob) in x['signatures'].items():
  if not cl.startswith('net.minecraft.'):continue
  desc='('+''.join(x['desc'](a) for a in par.split(',') if a)+')'+x['desc'](t) if par is not None else None
  try: s=x['srg'][x['obf'][cl],ob,desc]
  except KeyError:continue
  if s.startswith(('m_','f_')):r.setdefault(cl,[]).append((n,par,s))
 cache.write_text(json.dumps(r))
lookup=json.loads(cache.read_text()); args=sys.argv[1:]
if args:
 for c,q in zip(args[::2],args[1::2]):
  for k,l in lookup.items():
   if k.endswith('.'+c) or k==c: 
    print(k); print('\n'.join(f'{n}({par}) {s}' if par!=None else f'{n} {s}' for n,par,s in l if n in q.split(',')))
