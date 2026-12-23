from pathlib import Path
import json,subprocess,os
a=Path(__file__).resolve().parents[1];t=a/'tests';pkg=Path(os.environ.get('KORDON_BASE',a.parent.parent))
l=t/'asset_durations.lua';aa=json.loads((a/'pack/assets/kordon_precision/animations/polaris.animation.json').read_text())['animations'];l.write_text('return {'+','.join('["%s"]=%g'%(k,v['animation_length']) for k,v in aa.items())+'}')
jv=[str(pkg/'engine/private-api'/('luaj-'+x+'-3.0.8-figura.jar')) for x in ('core','jse')];cp=os.pathsep.join(jv);out=a/'work/test-java';out.mkdir(exist_ok=True)
import shutil
ecj=os.environ.get('ECJ_JAR',str(pkg.parent/'kordon-precision/qa-tools/ecj.jar'))
compiler=['javac'] if shutil.which('javac') else ['java','-jar',ecj,'-17','-proc:none','-nowarn']
subprocess.run(compiler+['-cp',cp,'-d',str(out),str(t/'LuaPresentationTrace.java')],check=True)
res=subprocess.run(['java','-cp',str(out)+os.pathsep+cp,'LuaPresentationTrace',str(pkg/'tests/server047/tacz/tacz_default_gun/assets/tacz/scripts/default_state_machine_v2.lua'),str(a/'integration/polaris047.lua'),str(l),str(t/'presentation_trace.lua')],capture_output=True,text=True);(t/'NATIVE-LUA-PRESENTATION.log').write_text(res.stdout+res.stderr);print(res.stdout or res.stderr);res.check_returncode()
