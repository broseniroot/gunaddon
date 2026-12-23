"""Run public shell launchers against exact isolated game profiles. Never touches a configured player profile."""
import argparse,hashlib,json,zipfile,tempfile,subprocess,shutil,io,sys
from pathlib import Path
H=lambda x:hashlib.sha256(x).hexdigest()
def run(argv,code=0):
 q=subprocess.run(['sh',str(argv[0]),*map(str,argv[1:])],capture_output=True,text=True);assert q.returncode==code,(q.returncode,q.stdout,q.stderr);return(q.stdout+q.stderr).strip()
def content(b):
 with zipfile.ZipFile(io.BytesIO(b)) as z:return {n:H(z.read(n)) for n in z.namelist()}
def main():
 a=argparse.ArgumentParser();a.add_argument('fx14',type=Path);a.add_argument('fx13',type=Path);a.add_argument('art12',type=Path);a.add_argument('system',type=Path);s=a.parse_args()
 with tempfile.TemporaryDirectory() as t:
  d=Path(t)
  for arc,target in [(s.fx14,d/'14'),(s.fx13,d/'13')]:
   with zipfile.ZipFile(arc) as z:z.extractall(target)
  m=json.loads((d/'14/manifest.json').read_text());std=s.art12.read_bytes();core=s.system.read_bytes()
  for mode in ('client12','client13','server','server13'):
   base=d/('Profile '+mode);mods=base/'mods';mods.mkdir(parents=True);pack=base/'tacz/Kordon-Precision.zip';pack.parent.mkdir();system=mods/'Kordon-Systems.jar';system.write_bytes(core)
   extra=base/'options.txt';extra.write_bytes(b'preserve me');foreign=pack.parent/'unrelated.zip';foreign.write_bytes(b'foreign')
   isServer=mode.startswith('server');is13=mode.endswith('13');surf=mods/'Kordon-Eclipse-Surface-13.jar';jar=mods/'Kordon-Eclipse-Ribbon-14.jar'
   suffix=['--profile',base]+(['--server'] if isServer else [])
   def act(*args,code=0):return run([d/'14/INSTALL.sh',*suffix,*args],code)
   if not isServer:pack.write_bytes(std)
   if is13:run([d/'13/INSTALL.sh',*suffix])
   initial=None if isServer else pack.read_bytes();s13=surf.read_bytes() if surf.exists() else None
   assert not jar.exists();print(mode,act('--check'));print(mode,act())
   if not isServer:
    assert jar.read_bytes()==(d/'14'/jar.name).read_bytes();new=pack.read_bytes()
    if is13:
     before,after=content(initial),content(new);assert set(before)==set(after);assert [x for x in after if before[x]!=after[x]]==[m['display']]
    else:assert pack.read_bytes()==std
   else:assert not pack.exists() and not jar.exists()
   assert surf.read_bytes()==(d/'14'/surf.name).read_bytes()
   assert 'уже' in act();print(mode,act('--check'));assert isServer or new==pack.read_bytes()
   print(mode,act('--rollback'));assert not jar.exists();assert isServer or pack.read_bytes()==initial
   assert (s13 is not None)==surf.exists();assert s13 is None or surf.read_bytes()==s13
   assert 'не нужен' in act('--rollback');assert extra.read_bytes()==b'preserve me' and foreign.read_bytes()==b'foreign' and system.read_bytes()==core
   if not isServer:
    if not is13:
     with zipfile.ZipFile(pack,'a') as z:z.writestr('another_mod','should survive')
     stray=pack.read_bytes();act(code=1);assert pack.read_bytes()==stray and not jar.exists()
    else:jar.write_bytes(b'foreign.jar');act(code=1);assert jar.read_bytes()==b'foreign.jar'
  print('PASS: 4 public-entry profiles; idempotence; byte-identical rollback incl. FX13; unknown pack/JAR refusal; no game settings changed.')
if __name__=='__main__':main()
