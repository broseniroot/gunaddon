#!/usr/bin/env python3
"""Apply installed original Sponge Mixin to actual target class bytes, in memory. Does not initialize a Forge game or start GL."""
import argparse,os,subprocess,tempfile
from pathlib import Path
q=argparse.ArgumentParser()
for k in ['server','client-srg','systems']:q.add_argument('--'+k,type=Path,required=True)
q.add_argument('--java',default='java');q.add_argument('--ecj',type=Path);a=q.parse_args();P=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as td:
 t=Path(td);lib=a.server/'libraries';lst=sorted(lib.rglob('*.jar'),key=lambda v:(0 if v.name in ('asm-9.6.jar','asm-util-9.6.jar','asm-tree-9.6.jar','asm-commons-9.6.jar','asm-analysis-9.6.jar','guava-31.1-jre.jar','gson-2.10.1.jar') else 1,str(v)))
 cp=os.pathsep.join(str(i.resolve())for i in [t,a.systems,a.client_srg,next((a.server/'mods').glob('tacz-forge*.jar')),*lst]);compiler=[a.java,'-jar',str(a.ecj),'-17','-nowarn'] if a.ecj else ['javac','--release','17']
 meta=t/'META-INF/services';meta.mkdir(parents=True)
 for iface,svc in [('IMixinService','Stand'),('IGlobalPropertyService','Props')]: (meta/('org.spongepowered.asm.service.'+iface)).write_text('kordon.qa.PresentationWeave$'+svc+'\n')
 subprocess.run([*compiler,'-proc:none','-cp',cp,'-d',str(t),str(P/'tests/mixin-qa/PresentationWeave.java')],cwd=t,check=True)
 subprocess.run([a.java,'-Xmx480M','-cp',cp,'kordon.qa.PresentationWeave'],cwd=t,check=True)
