"""Verify the extracted public installer end to end on a disposable profile. Requires a real Art12 gunpack and RC3 systems JAR."""
from pathlib import Path
import json,sys,os,io,zipfile,hashlib,argparse,shutil,tempfile,subprocess
def H(b):return hashlib.sha256(b).hexdigest()
def zi(path):
 with zipfile.ZipFile(path) as z:return {k:H(z.read(k)) for k in z.namelist()}
def main():
 a=argparse.ArgumentParser();a.add_argument('kit',type=Path);a.add_argument('art12gunpack',type=Path);a.add_argument('core',type=Path);v=a.parse_args()
 with tempfile.TemporaryDirectory() as t:
  d=Path(t);k=d/'FX13 extracted';k.mkdir()
  with zipfile.ZipFile(v.kit) as z:z.extractall(k)
  m=json.loads((k/'manifest.json').read_text())
  for line in (k/'SHA256SUMS.txt').read_text().splitlines():
   h,n=line.split('  ',1);assert H((k/n).read_bytes())==h
  raw=v.art12gunpack.read_bytes();assert zi(io.BytesIO(raw))==m['Art12']
  for isserver in (False,True):
   profile=d/('Test server' if isserver else 'Test client')
   (profile/'mods').mkdir(parents=True);(profile/'tacz').mkdir();shutil.copy(v.core,profile/'mods/Kordon-Systems.jar');mod=profile/'mods/Kordon-Eclipse-Surface-13.jar';tp=profile/'tacz/Kordon-Precision.zip'
   if not isserver:tp.write_bytes(raw)
   (profile/'options.txt').write_bytes(b'unchanged');(profile/'tacz/foreign.zip').write_bytes(b'untouched')
   def call(*args,code=0):
    proc=subprocess.run(['sh',str(k/'INSTALL.sh'),'--profile',str(profile),*(['--server'] if isserver else []),*args],capture_output=True,text=True);assert proc.returncode==code,(proc.returncode,proc.stdout,proc.stderr); print(proc.stdout.strip()or proc.stderr.strip())
   call('--check');call()
   if not isserver:
    assert zi(tp)==m['FX13'];v13=tp.read_bytes()
    old=zi(io.BytesIO(raw));new=zi(tp);assert sum(new.get(n)!=h for n,h in old.items())==1 and len(set(new)-set(old))==2
   assert H(mod.read_bytes())==m['companion'];call();call('--check')
   if not isserver: assert tp.read_bytes()==v13
   call('--rollback');assert not mod.exists()
   if not isserver:assert tp.read_bytes()==raw
   call('--rollback');assert (profile/'options.txt').read_bytes()==b'unchanged' and (profile/'tacz/foreign.zip').read_bytes()==b'untouched';assert H((profile/'mods/Kordon-Systems.jar').read_bytes())==m['system']
   mod.write_bytes(b'other');call(code=1);assert mod.read_bytes()==b'other';mod.unlink()
   if not isserver:
    with zipfile.ZipFile(tp,'a') as z:z.writestr('unknown','keep')
    b=tp.read_bytes();call(code=1);assert tp.read_bytes()==b and not mod.exists()
   else:assert not tp.exists()
  print('PASS: both entry points, checksums, repeat, rollback, modified-content refusal, untouched unrelated files.')
if __name__=='__main__':main()
