"""Archive the editable studio and own graphical resources. No external video, game binary, or absolute runtime paths."""
import hashlib,json,sys,zipfile
from pathlib import Path
p=Path(__file__).resolve().parent;root=p.parent;o=root/'out';w=root/'work';H=lambda v:hashlib.sha256(v).hexdigest()
def source():
 files={f.relative_to(root).as_posix():f.read_bytes() for f in p.rglob('*') if f.is_file() and not any(x in f.parts for x in ['__pycache__']) and f.suffix.lower() not in ['.class','.so','.pyc','.jar']}
 files['out/Polaris-Eclipse-FX15-Studio.blend']=(o/'Polaris-Eclipse-FX15-Studio.blend').read_bytes()
 files['README-RU.md']=(p/'README-RU.md').read_bytes()
 files['QA/geometry.json']=(w/'geometry-proof.json').read_bytes()
 files['QA/checks.txt']=('\n'.join(l for l in (w/'qa.txt').read_text().splitlines() if l.startswith('PASS:'))+'\nLive Minecraft, Windows, Vega 8 and in-game GPU rendering: NOT TESTED.\n').encode()
 files['SHA256SUMS.txt']=''.join(H(v)+'  '+k+'\n' for k,v in sorted(files.items())).encode()
 out=o/'Polaris-Eclipse-FX15-Source.zip'
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
  for k,v in sorted(files.items()):z.writestr(k,v)
 with zipfile.ZipFile(out) as z:assert z.testzip() is None and len(z.namelist())==len(set(z.namelist())) and all(H(z.read(k))==H(v) for k,v in files.items())
 print('PASS: source integrity,',len(files),'files;',H(out.read_bytes()))
if __name__=='__main__':source()
