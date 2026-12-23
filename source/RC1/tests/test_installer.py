#!/usr/bin/env python3
"""Exercise exact executable updater on copies of real baseline + old addon receipts."""
import pathlib,sys,tempfile,subprocess,hashlib,json,shutil,os,zipfile
P=pathlib.Path
R=P(__file__).resolve().parents[1];B=P(os.environ.get('KORDON_QA_BASELINE','./WORKSPACE/kordon-precision/qa/rc2-server'))
A=P(os.environ.get('KORDON_QA_PREVIOUS_CLIENT','./WORKSPACE/kordon-precision/releases/Kordon-Precision-Client.zip'))
TACZ='mods/tacz-forge-1.20.1-1.2.0-hotfix2.jar';GECKO='mods/geckolib-forge-1.20.1-4.8.4.jar';RC2='config/paxi/datapacks/kordon13.zip'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def extract(z,d):
 with zipfile.ZipFile(z) as f:f.extractall(d)
def call(src,profile,*args,ok=True):
 result=subprocess.run(['sh',str(src/'INSTALL-POLARIS.sh'),'--profile',str(profile),*args],capture_output=True,text=True)
 assert (result.returncode==0)==ok,(args,result.stdout,result.stderr)
 return result.stdout
def prepare(profile):
 for k in (TACZ,GECKO,RC2):
  p=profile/k;p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(B/k,p)
 (profile/'options.txt').write_text('user:settings:preserve\n')
 (profile/'servers.dat').write_bytes(b'server list fixture\x00')
 (profile/'saves').mkdir();(profile/'saves/keep').write_bytes(b'world fixture\x00')
def unchanged(profile):
 assert (profile/'options.txt').read_text()=='user:settings:preserve\n'
 assert (profile/'servers.dat').read_bytes()==b'server list fixture\x00'
 assert (profile/'saves/keep').read_bytes()==b'world fixture\x00'
def verify(src,profile):
 data=json.loads((src/'manifest.json').read_text())
 assert all(sha(profile/k)==h for k,h in data.items())
 return data
with tempfile.TemporaryDirectory(prefix='installer047-',dir=R/'tests') as tmp:
 root=P(tmp);profile=root/'Minecraft home/Forge 1.20.1';profile.mkdir(parents=True); prepare(profile)
 src=root/'package';src.mkdir()
 if len(sys.argv)>1:
  extract(P(sys.argv[1]),src)
 else:
  # Clearly a test fixture, not releasable or actual runtime.
  for f in (R/'tools/installer').glob('INSTALL-POLARIS.*'):
   if f.is_file():shutil.copy(f,src)
  data={}
  for k in ('tacz/Kordon-Precision.zip','config/paxi/datapacks/Kordon-Expedition.zip','mods/Kordon-Systems.jar'):
   p=src/'payload'/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(('installer fixture '+k).encode());data[k]=sha(p)
  (src/'manifest.json').write_text(json.dumps(data))
 call(src,profile);assert not (profile/'.kordon-precision').exists()
 call(src,profile,'--apply');new=verify(src,profile);unchanged(profile)
 call(src,profile,'--apply');verify(src,profile);unchanged(profile)
 call(src,profile,'--rollback')
 assert all(not (profile/k).exists() for k in new);unchanged(profile)
 # Actual prior release migration and byte-perfect rollback.
 old=root/'old';old.mkdir();extract(A,old)
 call(old,profile,'--apply');before=verify(old,profile)
 call(src,profile,'--apply');verify(src,profile)
 assert all(not (profile/k).exists() for k in set(before)-set(new));unchanged(profile)
 call(src,profile,'--rollback');verify(old,profile)
 assert all(not (profile/k).exists() for k in set(new)-set(before));unchanged(profile)
 # Simulated broken package hash: old installed state remains.
 target=src/'payload'/next(iter(new));saved=target.read_bytes();target.write_bytes(b'bad')
 call(src,profile,'--apply',ok=False);verify(old,profile);target.write_bytes(saved)
 # A user-edited old component aborts rather than overwrite/delete.
 k=next(iter(before));original=(profile/k).read_bytes();(profile/k).write_bytes(b'user local modification')
 call(src,profile,'--apply',ok=False);assert (profile/k).read_bytes()==b'user local modification'
 (profile/k).write_bytes(original)
 # Interrupted transaction fixture: journal committed, one file copied, old state still recorded.
 state=profile/'.kordon-precision';journal=state/'transaction.json';jb=state/'journal-backup'
 if jb.exists():shutil.rmtree(jb)
 for k,h in before.items():
  dest=jb/k;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(profile/k,dest)
 journal.write_text(json.dumps({'before':before,'after':new}))
 key='tacz/Kordon-Precision.zip';shutil.copyfile(src/'payload'/key,profile/key)
 call(src,profile,'--apply');verify(src,profile);unchanged(profile);assert not journal.exists()
 # Successful idempotent restart after recovery.
 call(src,profile,'--apply');verify(src,profile);unchanged(profile)
 print('PASS: verify-only, apply, reapply, rollback, upgrade actual prior package, hash mismatch, collision, interrupted journal recovery; settings and saves unchanged. '+('EXACT CANDIDATE' if len(sys.argv)>1 else 'FIXTURE only'))
