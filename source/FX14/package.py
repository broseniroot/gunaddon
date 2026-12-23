"""Package the client addition, retaining the prior surface-only module byte for byte."""
from pathlib import Path
import argparse,sys,io,hashlib,json,zipfile
from build import zbytes,P
H=lambda b:hashlib.sha256(b).hexdigest()
def man(files):return ''.join(H(b)+'  '+n+'\n' for n,b in sorted(files.items())).encode()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--fx13',type=Path,required=True);ap.add_argument('--art12pack',type=Path,required=True);a=ap.parse_args();out=P.parent/'out';out.mkdir(exist_ok=True)
 with zipfile.ZipFile(a.fx13) as q:
  prev=json.loads(q.read('manifest.json'));surface=q.read('Kordon-Eclipse-Surface-13.jar')
 key='assets/kordon_precision/display/ammo/k12_eclipse_display.json'
 with zipfile.ZipFile(a.art12pack) as z:
  assert {n:H(z.read(n)) for n in z.namelist()}==prev['Art12'];stock=z.read(key)
 assert H(surface)==prev['companion']
 m={'Art12':prev['Art12'],'FX13':prev['FX13'],'FX14-from13':{**prev['FX13'],key:H(stock)},'display':key,'system':prev['system']}
 files={n:(P/n).read_bytes() for n in ('install.py','README-RU.md','TEST-REPORT.md','LICENSES.md','Kordon-Eclipse-Ribbon-14.jar')}
 files.update({'Kordon-Eclipse-Surface-13.jar':surface,'art12-display.json':stock,'manifest.json':json.dumps(m,separators=(',',':'),sort_keys=True).encode(),'INSTALL.sh':b'#!/bin/sh\nset -eu\nexec python3 "$(dirname "$0")/install.py" "$@"\n','INSTALL.cmd':b'@echo off\r\nwhere py >nul 2>nul\r\nif not errorlevel 1 (py -3 "%~dp0install.py" %*) else (python "%~dp0install.py" %*)\r\nexit /b %errorlevel%\r\n'})
 files['SHA256SUMS.txt']=man(files);(out/'Kordon-Precision-FX14-Patch.zip').write_bytes(zbytes(files))
 source={n:(P/n).read_bytes() for n in ('paint.py','time.json','preview.py','vertex_review.py','build.py','package.py','install.py','verify.py','CheckRender.java','README-RU.md','BUILD-RU.md','TEST-REPORT.md','LICENSES.md')}
 for part in ('java','meta','art','surface13'):
  for f in (P/part).rglob('*'):
   if f.is_file():source[f.relative_to(P).as_posix()]=f.read_bytes()
 source['SHA256SUMS.txt']=man(source);(out/'Polaris-Eclipse-FX14-Source.zip').write_bytes(zbytes(source))
if __name__=='__main__':main()
