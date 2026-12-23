"""Rebuild owned game overlay and editable workbooks in a fresh empty directory, never writing live files."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess,shutil,sys,hashlib,json,os
root=Path(__file__).resolve().parents[1];target=root/'pack'
def hs(dir):return {p.relative_to(dir).as_posix():hashlib.sha256(p.read_bytes()).hexdigest()for p in sorted(dir.rglob('*'))if p.is_file()}
with TemporaryDirectory(prefix='k047-art-rebuild-')as td:
 tmp=Path(td);shutil.copytree(root/'src',tmp/'src',ignore=shutil.ignore_patterns('__pycache__','*.pyc'));env=dict(os.environ,OPENBLAS_NUM_THREADS='1')
 for q in ('gun/hud','gun/slot','attachment/slot'):(tmp/'pack/assets/kordon_precision/textures'/q).mkdir(parents=True,exist_ok=True)
 for args in [[sys.executable,'src/motion047.py'],[sys.executable,'-c','import sys;sys.path.insert(0,"src");from build import export;export()'],[sys.executable,'src/publish_plates.py','icons-only']]:
  subprocess.run(args,cwd=tmp,env=env,check=True,stdout=subprocess.DEVNULL)
 h,g=hs(target),hs(tmp/'pack');rr={'match':h==g,'file_count':len(g),'changed_or_missing':[k for k in sorted(set(h)|set(g)) if h.get(k)!=g.get(k)],'bbmodels':{}}
 for n in ['polaris.bbmodel','horizon24.bbmodel']:
  a=(root/'sources'/n).read_bytes();b=(tmp/'sources'/n).read_bytes();rr['bbmodels'][n]={'same':a==b,'sha256':hashlib.sha256(a).hexdigest()}
 assert h==g and all(v['same']for v in rr['bbmodels'].values()),rr
(root/'tests/art-rebuild.json').write_text(json.dumps(rr,indent=2)+'\n');print(json.dumps(rr))
