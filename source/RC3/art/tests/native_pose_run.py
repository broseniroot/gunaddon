"""Actual TaCZ/vanilla CPU geometry, no signed-in game session or screenshots implied."""
from pathlib import Path
import argparse,sys,os,subprocess,json
q=argparse.ArgumentParser();q.add_argument('--server',type=Path);q.add_argument('--client',type=Path);q.add_argument('--client-srg',type=Path);q.add_argument('--ecj',type=Path);q.add_argument('--java');q.add_argument('--requests',type=Path);q.add_argument('--output',type=Path);q.add_argument('--art',type=Path)
k=q.parse_args();d=Path(__file__).resolve().parents[1];r=d.parent.parent;s=k.server or r/'tests/server047';client=k.client or r.parent/'kordon-precision/qa/rc2-client';cs=k.client_srg or r.parent/'kordon-precision/game/audit/official/client-srg.jar';ecj=k.ecj or r.parent/'kordon-precision/qa-tools/ecj.jar';java=k.java or str(r.parent/'kordon13/integration/runtime/java17/bin/java');import zipfile
priv=d/'work/private-native';priv.mkdir(exist_ok=True);j=next((s/'mods').glob('tacz-forge*.jar'))
with zipfile.ZipFile(j)as z:
 for n in z.namelist():
  if n.startswith('META-INF/jarjar/') and n.endswith('.jar'):
   p=priv/Path(n).name
   if not p.exists():p.write_bytes(z.read(n))
ls=sorted([*client.joinpath('libraries').rglob('*.jar'),*s.joinpath('libraries').rglob('*.jar')],key=lambda q:(0 if q.name in ['gson-2.10.1.jar','guava-31.1-jre.jar','lwjgl-3.3.1.jar','fastutil-8.5.9.jar','log4j-api-2.19.0.jar'] else 1,str(q)))
cp=os.pathsep.join(map(str,[cs,j,*priv.glob('*.jar'),*ls]));sf=d/'tests/NativePose047.java';art=k.art or d/'pack/assets/kordon_precision';req=k.requests or d/'work/fk-requests.json';out=k.output or d/'work/native-skins-poses.json'
subprocess.run(['java','-jar',str(ecj),'-17','-proc:none','-nowarn','-cp',cp,'-d',str(priv),str(sf)],cwd=priv,check=True)
pj=subprocess.run([str(java),'-cp',str(priv)+os.pathsep+cp,'NativePose047',str(art),str(req),str(out)],cwd=priv,text=True,capture_output=True);(d/'tests'/('native-pose-runtime-before.log' if 'before' in out.name else 'native-pose-runtime.log')).write_text(pj.stdout+pj.stderr);print((pj.stdout+pj.stderr)[-2300:]);pj.check_returncode()
