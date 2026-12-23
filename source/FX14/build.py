"""Build own client jar against a caller-supplied production-compatible classpath. Nothing downloaded, nothing deployed."""
from pathlib import Path
import subprocess,io,zipfile,tempfile,sys,argparse,json,hashlib
P=Path(__file__).resolve().parent
def zbytes(files):
 b=io.BytesIO()
 with zipfile.ZipFile(b,'w') as z:
  for name,data in sorted(files.items()):
   ent=zipfile.ZipInfo(name,(2026,1,1,0,0,0));ent.compress_type=zipfile.ZIP_DEFLATED;z.writestr(ent,data)
 return b.getvalue()
def main():
 a=argparse.ArgumentParser();a.add_argument('--classpath',required=True);args=a.parse_args()
 with tempfile.TemporaryDirectory() as td:
  out=Path(td)
  subprocess.run(['java','-m','jdk.compiler/com.sun.tools.javac.Main','-proc:none','-source','17','-target','17','-Xlint:-options','-g:none','-cp',args.classpath,'-d',td,*map(str,(P/'java').rglob('*.java'))],check=True)
  entries={f.relative_to(P/'meta').as_posix():f.read_bytes() for f in (P/'meta').rglob('*') if f.is_file()}
  entries.update({f.relative_to(out).as_posix():f.read_bytes() for f in out.rglob('*.class')})
  for layer in ('mist','veil','edge','dust'):entries['assets/kordon_ribbon14/textures/fx/'+layer+'.png']=(P/'art'/(layer+'.png')).read_bytes()
  assert all(int.from_bytes(v[6:8],'big')==61 for n,v in entries.items() if n.endswith('.class'))
  assert len([n for n in entries if n.endswith('.class')])==5
  (P/'Kordon-Eclipse-Ribbon-14.jar').write_bytes(zbytes(entries))
if __name__=='__main__':main()
