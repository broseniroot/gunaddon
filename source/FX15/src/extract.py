"""Extract only the approved art for the cylindrical corridor film; no game logic or private profiles."""
from pathlib import Path
import json,zipfile,hashlib,argparse
P=Path(__file__).resolve().parent; inp=P/'original';inp.mkdir(exist_ok=True)
def main():
 ap=argparse.ArgumentParser();ap.add_argument('gunpack');a=ap.parse_args();log={}
 with zipfile.ZipFile(a.gunpack) as z:
  paths={'body.json':'geo_models/gun/polaris_eclipse_geo.json','optic.json':'geo_models/attachment/horizon24_eclipse_geo.json','body.png':'textures/gun/uv/polaris.png','optic.png':'textures/attachment/uv/horizon24.png'}
  for dst,n in paths.items():
   raw=z.read('assets/kordon_precision/'+n);(inp/dst).write_bytes(raw);log[n]=hashlib.sha256(raw).hexdigest()
  p=z.read('assets/kordon_precision/animations/polaris.animation.json');an=json.loads(p)['animations'];(inp/'display-pose.json').write_text(json.dumps({k:an[k] for k in ('static_idle','fire_eclipse','recover_eclipse')},ensure_ascii=False))
  log['animations/polaris.animation.json']=hashlib.sha256(p).hexdigest()
 (inp/'provenance.json').write_text(json.dumps(log,indent=2,ensure_ascii=False))
if __name__=='__main__':main()
