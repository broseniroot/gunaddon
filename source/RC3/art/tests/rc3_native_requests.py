from pathlib import Path
import json,sys,numpy as np
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'src'));from prop import p3
z=json.loads((D/'pack/assets/kordon_precision/animations/polaris.animation.json').read_text())['animations'];o=[]
for c in ('static_idle','draw','first_equip','put_away','bolt_needle','recover_eclipse','reload_tactical','reload_empty','reload_eclipse','check_magazine','inspect_standard','inspect_service','inspect_diagnostic','inspect_rare','mode_needle_to_echo','mode_echo_to_eclipse'):
 T=z[c]['animation_length']
 for t in np.linspace(0,T,int(np.ceil(T*24))+1):
  o.append({'clip':c,'t':round(t,6),'mesh':True,'points':{'rw':['righthand',6,19,8],'lw':['lefthand',-6,19,8],'mag':['magazine',*p3(533,330,-52)],'handle':['bolt_handle',*p3(420,294,75.5)]}})
(D/'work/rc3-native-requests.json').write_text(json.dumps(o));print('Native poses',len(o))
