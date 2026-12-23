#!/usr/bin/env python3
"""Resolve native model paths on a user's own authorized installed client. No dependencies are re-shipped."""
from pathlib import Path
import argparse, subprocess, os, zipfile
a=argparse.ArgumentParser();a.add_argument('--server',type=Path,required=True);a.add_argument('--client',type=Path,required=True);a.add_argument('--client-srg',type=Path,required=True);a.add_argument('--art',type=Path,required=True);a.add_argument('--java',default='java');a.add_argument('--ecj',required=True,type=Path);a.add_argument('--tmp',type=Path,required=True);k=a.parse_args();k.tmp.mkdir(parents=True,exist_ok=True)
j=next((k.server/'mods').glob('tacz-forge-*.jar'));extract=k.tmp/'private-jars';extract.mkdir(exist_ok=True)
with zipfile.ZipFile(j) as z:
 for n in z.namelist():
  if n.startswith('META-INF/jarjar/') and n.endswith('.jar'):
   p=extract/Path(n).name
   if not p.exists():p.write_bytes(z.read(n))
libs=[p for root in [(k.client/'libraries'),(k.server/'libraries')] for p in root.rglob('*.jar')]
prio=['gson-2.10.1.jar','guava-31.1-jre.jar','lwjgl-3.3.1.jar','fastutil-8.5.9.jar','log4j-api-2.19.0.jar']
libs.sort(key=lambda q:(0 if q.name in prio else 1,str(q)))
cp=os.pathsep.join(str(q.resolve())for q in [k.client_srg,j,*extract.glob('*.jar'),*libs]);src=Path(__file__).parent/'NativeRigProbe.java';cls=k.tmp/'classes';cls.mkdir(exist_ok=True)
cmd=['java','-jar',str(k.ecj),'-17','-proc:none','-nowarn','-cp',cp,'-d',str(cls),str(src)];x=subprocess.run(cmd,capture_output=True,text=True)
if x.returncode:print(x.stdout+x.stderr);raise SystemExit(x.returncode)
cmd=[str(Path(k.java).absolute()) if '/' in k.java else k.java,'-cp',str(cls.resolve())+os.pathsep+cp,'NativeRigProbe',str(k.art.resolve())]
x=subprocess.run(cmd,capture_output=True,text=True,cwd=k.tmp);print(x.stdout+x.stderr);raise SystemExit(x.returncode)
