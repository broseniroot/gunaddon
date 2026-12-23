#!/usr/bin/env python3
"""Reproducible Java 17 offline compile against a legitimately installed Forge 47.4.23 + TaCZ hotfix2. No game binaries bundled."""
from pathlib import Path
import argparse,zipfile,shutil,subprocess,tempfile,os
p=argparse.ArgumentParser();p.add_argument('--server',type=Path,required=True);p.add_argument('--client-srg',type=Path,required=True);p.add_argument('--ecj',type=Path);p.add_argument('--out',type=Path);p.add_argument('--java',default='java');a=p.parse_args();r=Path(__file__).resolve().parents[1];d=r/'private-api/build-classes';shutil.rmtree(d,ignore_errors=True);d.mkdir(parents=True)
cp=os.pathsep.join(str(x.resolve()) for x in [a.client_srg,*sorted((a.server/'libraries').rglob('*.jar')),*sorted((a.server/'mods').glob('tacz-forge*.jar'))]);out=a.out or r/'artifacts/Kordon-Systems.jar';out.parent.mkdir(parents=True,exist_ok=True)
compiler=[a.java,'-jar',str(a.ecj),'-17','-nowarn'] if a.ecj else [a.java,'-m','jdk.compiler/com.sun.tools.javac.Main','--release','17']
subprocess.run([*compiler,'-proc:none','-encoding','UTF-8','-cp',cp,'-d',str(d),*map(str,sorted((r/'src/runtime/java').rglob('*.java')))],check=True)
with zipfile.ZipFile(out,'w') as z:
 def put(n,s):
  i=zipfile.ZipInfo(n,(2023,6,12,0,0,0));i.compress_type=8;i.external_attr=0o100644<<16;z.writestr(i,s)
 put('META-INF/MANIFEST.MF',b'Manifest-Version: 1.0\r\nMixinConfigs: kordon047.mixins.json\r\nImplementation-Title: Kordon Systems 047\r\n\r\n')
 for root in (d,r/'src/main/resources'):
  for f in sorted(root.rglob('*')):
   if f.is_file():put(f.relative_to(root).as_posix(),f.read_bytes())
print('Java 17 OK:',out,out.stat().st_size,'bytes')
