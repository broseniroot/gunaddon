"""Compare only presentation structure with legitimately installed TaCZ artwork. No upstream assets copied."""
from pathlib import Path
import json,zipfile,hashlib,sys
d=Path(__file__).resolve().parents[1];p=next((d.parent.parent/'tests/server047/mods').glob('tacz-forge*.jar'));f='assets/tacz/custom/tacz_default_gun/assets/tacz/animations/m700.animation.json'
with zipfile.ZipFile(p)as z:native=json.loads(z.read(f))['animations']
pre=json.loads((d.parent.parent/'revis-rc2/art/pack/assets/kordon_precision/animations/polaris.animation.json').read_text())['animations'];post=json.loads((d/'pack/assets/kordon_precision/animations/polaris.animation.json').read_text())['animations'];out={}
def channels(a):
 def moving(z):
  if not isinstance(z,dict) or len(z)<2:return False
  return len({json.dumps(v,sort_keys=True)for v in z.values()})>1
 return {b:sorted(k for k,v in x.items()if moving(v))for b,x in a['bones'].items() if any(moving(v)for v in x.values())}
for n in ['draw','put_away','inspect','reload_tactical','reload_empty']:
 out[n]={nm:{'seconds':v.get(n,{}).get('animation_length'),'moving_channels':channels(v[n])} for nm,v in [('installed_TaCZ',native),('047_RC2',pre),('047_RC3',post)]if n in v}
(d/'tests/installed-reference-presentation.json').write_text(json.dumps({'installed_jar':p.name,'example_resource':f,'comparison':out,'scope':'Structural staging and channel separation, not a numeric score of artistic quality. No upstream texture or animation keys redistributed.'},indent=2))
print('Draw: ',{k:list(v['moving_channels'])for k,v in out['draw'].items()});print('Reload: ',{k:list(v['moving_channels'])for k,v in out['reload_tactical'].items()})
