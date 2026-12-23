#!/usr/bin/env python3
"""Native TaCZ and vanilla mesh CPU regression; give full paths to your owned Forge, client and original art, no game redistributed."""
import argparse,os,subprocess,tempfile,zipfile
from pathlib import Path
q=argparse.ArgumentParser()
for k in ['server','client','client-srg','before','after','out']:q.add_argument('--'+k,type=Path,required=True)
q.add_argument('--binding-only',action='store_true');q.add_argument('--base-lua',type=Path);q.add_argument('--ecj',type=Path);q.add_argument('--java',default='java');a=q.parse_args();P=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as td:
 t=Path(td);j=next((a.server/'mods').glob('tacz-forge*.jar'));nested=[]
 queue=[j]
 while queue:
  with zipfile.ZipFile(queue.pop()) as z:
   for n in z.namelist():
    if n.startswith('META-INF/jarjar/') and n.endswith('.jar'):
     f=t/Path(n).name
     if f.exists():continue
     f.write_bytes(z.read(n));nested.append(f);queue.append(f)
 libs=sorted([*(a.client/'libraries').rglob('*.jar'),*(a.server/'libraries').rglob('*.jar')],key=lambda p:(0 if p.name in ['gson-2.10.1.jar','guava-31.1-jre.jar','lwjgl-3.3.1.jar','fastutil-8.5.9.jar','log4j-api-2.19.0.jar']else 1,str(p)))
 cp=os.pathsep.join(str(p.resolve())for p in [a.client_srg,j,*nested,*libs]);c=[a.java,'-jar',str(a.ecj),'-17','-nowarn']if a.ecj else['javac','--release','17'];src=P/'tests/NativeLayers047.java'
 subprocess.run([*c,'-proc:none','-cp',cp,'-d',str(t),str(src),str(P/'tests/NativeBinding047.java')],check=True,cwd=t)
 if not a.binding_only:subprocess.run([a.java,'-Xmx600M','-cp',str(t)+os.pathsep+cp,'NativeLayers047',str(a.before.resolve()),str(a.after.resolve()),str(a.out.resolve())],cwd=t,check=True)

 if a.base_lua:subprocess.run([a.java,"-Xmx560M","-cp",str(t)+os.pathsep+cp,"NativeBinding047",str(a.after.resolve()),str(a.base_lua.resolve()),str((P/"pack/assets/kordon_precision/scripts/polaris047.lua").resolve())],cwd=t,check=True)
