from pathlib import Path
import importlib.util,zipfile, shutil,hashlib,json,tempfile,os,subprocess,sys
root=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('install_pol',root/'integrate/installer/INSTALL-POLARIS.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
src=Path(sys.argv[1]) if len(sys.argv)>1 else root/'audit/early-patched'
with tempfile.TemporaryDirectory(dir=root/'qa',prefix='installer-space ') as td:
 t=Path(td);profile=t/'game profile';profile.mkdir()
 package=t/'package with space';package.mkdir()
 if src.is_file():
  with zipfile.ZipFile(src) as arch:
   for name in arch.namelist():
    rel=Path(name);assert not rel.is_absolute() and '..' not in rel.parts
    p=package/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(arch.read(name))
 else:
  for n in ('INSTALL-POLARIS.sh','INSTALL-POLARIS.py','INSTALL-POLARIS.cmd'):shutil.copyfile(root/'integrate/installer'/n,package/n)
 for k in m.PINNED:
  dst=profile/k;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(root/'qa/rc2-client'/k,dst)
 (profile/'options.txt').write_bytes(b'custom-key:keep\n')
 (profile/'saves').mkdir();(profile/'saves'/'test.dat').write_bytes(b'preserve')
 if src.is_file():
  h=json.loads((package/'manifest.json').read_text())
  assert all(m.digest(package/'payload'/k)==v for k,v in h.items())
 else:
  h={}
  for k in m.FILES[:2]:
   f=package/'payload'/k;f.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src/Path(k).name,f);h[k]=m.digest(f)
  (package/'manifest.json').write_text(json.dumps(h))
 def go(*args,want=0):
  r=subprocess.run(['sh',str(package/'INSTALL-POLARIS.sh'),'--profile',str(profile),*args],cwd=t,capture_output=True,text=True)
  assert r.returncode==want,(args,r.returncode,r.stdout,r.stderr)
  return r.stdout
 go();assert not (profile/'.kordon-precision').exists()
 go('--apply');assert all(m.digest(profile/k)==v for k,v in h.items())
 assert 'не нужно' in go('--apply')
 go('--rollback');assert not any((profile/k).exists() for k in h)
 go('--apply')
 # Verify that a partial write with old state recovers before the next operation.
 state=profile/'.kordon-precision';prev=dict(h)
 backup=state/'journal-backup';shutil.rmtree(backup);backup.mkdir()
 for k in h:
  f=backup/k;f.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(profile/k,f)
 next_h=dict(h);k=m.FILES[0];new_bytes=(profile/k).read_bytes()+b'next'
 next_h[k]=hashlib.sha256(new_bytes).hexdigest()
 (state/'transaction.json').write_text(json.dumps({'before':h,'after':next_h}))
 (profile/k).write_bytes(new_bytes)
 assert 'восстановлена' in go('--apply')
 assert all(m.digest(profile/k)==v for k,v in h.items())
 # Preserve user-edited addon and reject unsupported baseline.
 (profile/k).write_bytes(b'user content')
 go('--apply',want=1);assert (profile/k).read_bytes()==b'user content'
 shutil.copyfile(package/'payload'/k,profile/k)
 target=profile/m.RC2;old=target.read_bytes();target.write_bytes(b'mismatch')
 go('--apply',want=1);target.write_bytes(old)
 assert (profile/'options.txt').read_bytes()==b'custom-key:keep\n'
 assert (profile/'saves'/'test.dat').read_bytes()==b'preserve'
print('PASS: actual RC2 hashes; sh from other cwd and paths with spaces; no-op; apply; reapply; rollback; replay interruption; protect unknown files; wrong RC2 refusal; settings and saves invariant.')
