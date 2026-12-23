#!/usr/bin/env python3
"""Portable read-only JVM/ABI/Lua verification. Never starts a server or scans a user's client installation."""
from pathlib import Path
import argparse,tempfile,subprocess,os,json,zipfile
p=argparse.ArgumentParser()
for key in ('client-srg','tacz','asm','systems','base-lua','luaj-core','luaj-jse','merged-pack'):p.add_argument('--'+key,type=Path,required=True)
p.add_argument('--ecj',type=Path);p.add_argument('--java',default='java');p.add_argument('--javac',default='javac');a=p.parse_args()
E=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
 T=Path(tmp);CP=os.pathsep.join(str(i.resolve()) for i in (a.asm,a.luaj_core,a.luaj_jse));compiler=[a.java,'-jar',str(a.ecj),'-17','-proc:none','-nowarn'] if a.ecj else [a.javac,'--release','17','-proc:none']
 src=E/'src/runtime/java/dev/kordon/p047'
 subprocess.run(compiler+['-encoding','UTF-8','-cp',CP,'-d',tmp]+[str(src/(n+'.java')) for n in ('Rules','Machine','View047','Forecast047','Surface047','Presentation047')]+[str(E/'tests'/(n+'.java')) for n in ('View047Test','MachineTest','LagHarness','ClientABICheck','LuaCueProbe','Presentation047Test')],check=True)
 run=lambda name,*args:subprocess.run([a.java,'-cp',tmp+os.pathsep+CP,name,*map(str,args)],check=True)
 run('Presentation047Test');run('View047Test');run('MachineTest');run('LagHarness');run('ClientABICheck',a.client_srg,a.tacz,a.systems)
 key='assets/kordon_precision/animations/polaris.animation.json';lua='assets/kordon_precision/scripts/polaris047.lua'
 if a.merged_pack.is_dir(): art=json.loads((a.merged_pack/key).read_text());own=(a.merged_pack/lua).read_bytes()
 else:
  with zipfile.ZipFile(a.merged_pack) as z:art=json.loads(z.read(key));own=z.read(lua)
 (T/'durations.lua').write_text('return {'+','.join('["%s"]=%g'%(k,v['animation_length']) for k,v in art['animations'].items())+'}')
 (T/'dispatcher.lua').write_bytes(own)
 run('LuaCueProbe',a.base_lua,T/'dispatcher.lua',T/'durations.lua',E/'tests/presentation_trace.lua')
