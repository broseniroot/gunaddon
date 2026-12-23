#!/usr/bin/env python3
"""Offline release compiler, Java 17 bytecode against actual Forge/TaCZ and Minecraft SRG bytecode.
Usage python build_local.py --server /path/to/installed-server --client-srg /path/to/client-srg.jar
Requires a JDK 17+ with javac or jdk.compiler. Does not download any libraries or package dependencies.
"""
import argparse,os,sys,shutil,pathlib,json,subprocess,tempfile,zipfile,re
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--server',type=Path,required=True);p.add_argument('--client-srg',type=Path,required=True);p.add_argument('--target',type=Path);p.add_argument('--ecj',type=Path,help='Optional Eclipse JDT compiler JAR (for JRE-only systems)');args=p.parse_args()
s=Path(__file__).resolve().parent
if not args.client_srg.is_file():raise SystemExit('missing private legal client SRG compile input')
# Order: SRG combined client first for client methods/SRG runtime names, Forge universal for patched Forge classes.
lib=args.server/'libraries'; mods=args.server/'mods'; js=[args.client_srg]+sorted(lib.rglob('*.jar'))+sorted(mods.glob('tacz-forge*.jar'))
cp=os.pathsep.join(str(q.resolve()) for q in js)
mapping=json.loads((s/'srg-1.20.1.json').read_text())
build=s/'build';loc=build/'staged';classes=build/'classes';loc.mkdir(parents=True,exist_ok=True);classes.mkdir(parents=True,exist_ok=True)
out=[]
for q in (s/'src/main/java').rglob('*.java'):
 target=loc/q.relative_to(s/'src/main/java');target.parent.mkdir(parents=True,exist_ok=True)
 t=q.read_text()
 for name,new in mapping.items():
  # Match only static/instance field or method access, never import packages of the same spelling.
  lines=t.splitlines(keepends=True)
  # Literals with coincident identifiers are kept intact by the word / dot matches.
  t=''.join(l if l.lstrip().startswith('import ') else re.sub(({'literal':r'(?<=Component)','get':r'(?<=I18n)'}.get(name,'')) + r'\.'+name+r'\b','.'+new,l) for l in lines)
 target.write_text(t);out.append(str(target))
cmd=(['java','-jar',str(args.ecj),'-17','-nowarn'] if args.ecj else ['java','-m','jdk.compiler/com.sun.tools.javac.Main','--release','17'])+['-proc:none','-cp',cp,'-d',str(classes),*out]
subprocess.run(cmd,check=True)
result=args.target if args.target else s/'build/Kordon-Ballistics.jar';result.parent.mkdir(parents=True,exist_ok=True)
with zipfile.ZipFile(result,'w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
 for root in (classes,s/'src/main/resources'):
  for q in sorted(root.rglob('*')):
   if q.is_file():
    info=zipfile.ZipInfo(q.relative_to(root).as_posix(),(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;z.writestr(info,q.read_bytes())
print('OK',result,result.stat().st_size,'compiled from real Minecraft / TaCZ / Forge API')
