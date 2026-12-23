#!/usr/bin/env python3
"""Build an isolated QA-only mod against the real 047 jar, Forge 1.20.1 and TaCZ; never included in the runtime package."""
from pathlib import Path
import os,subprocess,zipfile,tempfile,argparse
p=argparse.ArgumentParser();p.add_argument('--server',type=Path,required=True);p.add_argument('--client-srg',type=Path,required=True);p.add_argument('--systems',type=Path,required=True);p.add_argument('--ecj',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args();base=Path(__file__).resolve().parent
cp=os.pathsep.join(map(str,[a.systems.resolve(),a.client_srg.resolve(),*a.server.resolve().joinpath('libraries').rglob('*.jar'),*a.server.resolve().joinpath('mods').glob('tacz-forge*.jar')]))
with tempfile.TemporaryDirectory() as tmp:
 cmd=['java','-jar',str(a.ecj),'-17','-nowarn'] if a.ecj else ['javac','--release','17']
 subprocess.run([*cmd,'-encoding','UTF-8','-proc:none','-cp',cp,'-d',tmp,str(base/'Real047.java')],check=True)
 with zipfile.ZipFile(a.out,'w',8) as z:
  z.write(base/'mods.toml','META-INF/mods.toml')
  for f in Path(tmp).rglob('*.class'):z.write(f,f.relative_to(tmp))
print('Private QA only:',a.out)
