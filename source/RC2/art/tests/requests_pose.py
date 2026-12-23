from pathlib import Path
import numpy as np,json,sys
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'src'));from prop import p3
data=json.loads((D/'pack/assets/kordon_precision/animations/polaris.animation.json').read_text())['animations'];lst=[]
for clip,dt in [('static_idle',.23),('bolt_needle',.04),('recover_eclipse',.07),('reload_tactical',.08),('reload_empty',.08),('reload_eclipse',.08),('inspect_standard',.14),('inspect_service',.15),('inspect_diagnostic',.15),('inspect_rare',.16)]:
 D0=data[clip]['animation_length'];ts=np.linspace(0,D0,int(np.ceil(D0/dt))+1)
 for i,t in enumerate(ts):
  p={'rw':['righthand',6,19,8],'lw':['lefthand',-6,19,8],'mag':['magazine',*p3(533,330,-52)],'handle':['bolt_handle',*p3(420,294,75.5)]}
  obj={'clip':clip,'t':t,'points':p}
  if i%5==0 or i==len(ts)-1:obj['mesh']=True
  lst.append(obj)
(D/'work/fk-requests.json').write_text(json.dumps(lst));print(len(lst),'requested native instants')
