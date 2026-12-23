"""Build Art13 kit from user-owned Art12 delta, RC3 client system, and the editable FX13 art. No dependencies downloaded."""
from pathlib import Path
import zipfile,hashlib,json,io,sys,os,shutil,argparse,subprocess
P=Path(__file__).resolve().parent;OUT=P.parent/'out';OUT.mkdir(exist_ok=True)
H=lambda b:hashlib.sha256(b).hexdigest()
def zb(files):
 b=io.BytesIO()
 with zipfile.ZipFile(b,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for k,v in sorted(files.items()):
   inf=zipfile.ZipInfo(k,(2026,1,1,0,0,0));inf.compress_type=zipfile.ZIP_DEFLATED;z.writestr(inf,v)
 return b.getvalue()
def rz(b):
 if isinstance(b,bytes):b=io.BytesIO(b)
 with zipfile.ZipFile(b) as z:return {k:z.read(k) for k in z.namelist()}
def main():
 a=argparse.ArgumentParser();a.add_argument('--art12',required=True,type=Path);a.add_argument('--stockpack',required=True,type=Path);a.add_argument('--system',required=True,type=Path);args=a.parse_args()
 r12=json.loads(rz(args.art12)['manifest.json']);v12={**r12['common'],**r12['entries']['Art12']}
 origin=rz(args.stockpack);pre='assets/kordon_precision/';key=pre+'display/ammo/k12_eclipse_display.json';assert H(origin[key])==v12[key]
 orig=json.loads(origin[key]);orig['entity']={'model':'kordon_precision:fx/eclipse_frost_thread','texture':'kordon_precision:fx/eclipse_frost_thread'}
 delta={key:(json.dumps(orig,indent=2)+'\n').encode(),pre+'geo_models/fx/eclipse_frost_thread.json':(P/'art/eclipse_frost_thread.json').read_bytes(),pre+'textures/fx/eclipse_frost_thread.png':(P/'art/eclipse_frost_thread.png').read_bytes()}
 v13={**v12,**{k:H(v) for k,v in delta.items()}};assert len(v12)==211 and len(v13)==213
 patch=zb(delta);jar=(P/'Kordon-Eclipse-Surface-13.jar').read_bytes();ident=H(args.system.read_bytes())
 assert ident=='5d65c8d407fc7bafd8788b9ad5b2d2d2af1fcc371d76e978824b6cacf6353526'
 man={'Art12':v12,'FX13':v13,'delta':H(patch),'companion':H(jar),'system':ident}
 kit={'manifest.json':json.dumps(man,separators=(',',':'),sort_keys=True).encode(),'display-delta.zip':patch,'Kordon-Eclipse-Surface-13.jar':jar,
  'INSTALL.sh':b'#!/bin/sh\nset -eu\nexec python3 "$(dirname "$0")/install.py" "$@"\n',
  'INSTALL.cmd':b'@echo off\r\nwhere py >nul 2>nul\r\nif not errorlevel 1 (py -3 "%~dp0install.py" %*) else (python "%~dp0install.py" %*)\r\nexit /b %errorlevel%\r\n'}
 for n in ('README-RU.md','install.py','LICENSES.md','TEST-REPORT.md'):kit[n]=(P/n).read_bytes()
 kit['SHA256SUMS.txt']=''.join(H(v)+'  '+k+'\n' for k,v in sorted(kit.items())).encode()
 (OUT/'Kordon-Precision-FX13-Patch.zip').write_bytes(zb(kit))
 files={k:(P/k).read_bytes() for k in ('art.py','preview.py','plate.py','build_java.py','package.py','verify.py','install.py','README-RU.md','TEST-REPORT.md','LICENSES.md','BUILD-RU.md','CheckSurface.java')}
 for q in ('art','java','res'):
  for f in (P/q).rglob('*'):
   if f.is_file():files[f.relative_to(P).as_posix()]=f.read_bytes()
 files['SHA256SUMS.txt']=''.join(H(v)+'  '+k+'\n' for k,v in sorted(files.items())).encode()
 (OUT/'Polaris-Eclipse-FX13-Source.zip').write_bytes(zb(files))
if __name__=='__main__':main()
