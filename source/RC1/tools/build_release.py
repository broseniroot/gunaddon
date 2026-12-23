#!/usr/bin/env python3
"""Assemble only original Polaris 047 artifacts, exact manifest, deterministic ZIPs."""
import argparse, hashlib, json, zipfile, pathlib, re
P=pathlib.Path; R=P(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--jar',required=True,type=P);p.add_argument('--engine-pack',type=P,default=R/'engine/pack');p.add_argument('--art-pack',type=P,default=R/'art/pack');p.add_argument('--label',default='candidate');a=p.parse_args()
out=R/'releases'/a.label;out.mkdir(parents=True,exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def filemap(src,allow=None,prefix=''):
 fs={}
 if not src.is_dir(): return fs
 for f in sorted(src.rglob('*')):
  if f.is_symlink():raise ValueError(f'link not allowed: {f.name}')
  if not f.is_file():continue
  rel=f.relative_to(src)
  if any(x.startswith('.') or x=='__pycache__' for x in rel.parts):continue
  if allow is None or f.suffix.lower() in allow:fs[prefix+rel.as_posix()]=f.read_bytes()
 return fs
def merge(base,other,override=False):
 for k,v in other.items():
  if k in base and base[k]!=v and not override:raise ValueError('conflicting resource '+k)
  base[k]=v
def zipbytes(name,files):
 path=out/name
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for k,b in sorted(files.items()):
   rel=pathlib.PurePosixPath(k)
   if rel.is_absolute() or '..' in rel.parts or '\\' in k:raise ValueError(k)
   info=zipfile.ZipInfo(k,(2026,12,22,0,0,0));info.external_attr=(0o100755 if rel.name.endswith('.sh') or rel.name=='gradlew' else 0o100644)<<16
   z.writestr(info,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
 with zipfile.ZipFile(path) as z:assert z.testzip() is None
 print(name,len(files),path.stat().st_size,sha(path.read_bytes()))
 return path.read_bytes()
pack={}
for source in (a.engine_pack,a.art_pack,R/'audio/pack'):
 merge(pack,filemap(source,{'.json','.lua','.png','.ogg','.toml','.mcmeta'}))
merge(pack,filemap(R/'datapack/gun-recipes',{'.json'}),True)
assert any('/geo_models/' in k for k in pack)
assert any('/index/guns/' in k for k in pack)
assert all('DistantHorizons' not in k for k in pack)
for k,v in pack.items():
 if k.endswith(('.json','.mcmeta')):json.loads(v)
gun=zipbytes('Kordon-Precision.zip',pack)
exp=(R/'datapack/Kordon-Expedition.zip').read_bytes()
jar=a.jar.read_bytes()
with zipfile.ZipFile(a.jar) as z:assert z.testzip() is None and 'META-INF/mods.toml' in z.namelist()
payload={'tacz/Kordon-Precision.zip':gun,'config/paxi/datapacks/Kordon-Expedition.zip':exp,'mods/Kordon-Systems.jar':jar}
manifest=(json.dumps({k:sha(v) for k,v in payload.items()},sort_keys=True,indent=2)+'\n').encode()
installer=filemap(R/'tools/installer',{'.py','.sh','.cmd'})
docs=filemap(R/'documentation',{'.md','.txt','.html','.toml','.json'})
if not docs: raise ValueError('documentation required')
base={**installer,**docs,'manifest.json':manifest,**{'payload/'+k:v for k,v in payload.items()}}
zipbytes('Kordon-Precision-Client.zip',{**base,'CLIENT.txt':'Kordon Precision 047. Проверяй статус кандидата и отчёт.\n'.encode()})
zipbytes('Kordon-Precision-Server.zip',{**base,'SERVER.txt':'Kordon Precision 047. Не ставить на рабочий сервер без разрешения и резервной копии.\n'.encode()})
source={**docs}
for d,allow in [('engine/src',{'.java','.json','.toml','.mcmeta','.cfg'}),('engine/tools',{'.py','.sh','.md'}),('engine/tests',{'.java','.py','.lua','.md','.json','.toml','.sh','.txt','.mcmeta'}),('engine/pack',{'.json','.lua','.png','.mcmeta'}),('engine/config',{'.toml','.json'}),('engine/documentation',{'.md','.txt'}),('engine/libs',{'.md','.txt'}),('art/src',{'.py','.json','.sh','.md','.html'}),('art/sources',{'.bbmodel','.blend','.ora','.png','.json','.svg','.glb','.gltf','.md'}),('art/pack',{'.json','.lua','.png','.mcmeta'}),('art/tests',{'.json','.py','.md','.txt'}),('audio/masters',{'.wav'}),('audio/pack',{'.ogg'}),('datapack/pack',{'.json','.mcfunction','.mcmeta'}),('datapack/gun-recipes',{'.json'}),('tools/installer',{'.py','.sh','.cmd'})]:
 merge(source,filemap(R/d,allow,d+'/'))
for d in ('art/ART-HANDOFF.md','art/ART-ABI.json','audio/synth.py','audio/audio_manifest.json','datapack/build.py','tools/build_release.py','tools/probe.py','tests/test_installer.py','tests/case_matrix.py','tests/world_integrity.py','tests/matrix.json','tests/update_matrix.py','tests/native-rig/NativeRigProbe.java','tests/native-rig/native_probe.py','tools/check_resources.py','engine/build.gradle','engine/settings.gradle','engine/gradle.properties','engine/gradlew','engine/gradlew.bat','engine/gradle/wrapper/gradle-wrapper.properties','engine/gradle/wrapper/gradle-wrapper.jar','engine/LICENSE-Apache-2.0.txt','engine/THIRD-PARTY-NOTICES.txt'):
 x=R/d
 if x.is_file():source[d]=x.read_bytes()
zipbytes('Kordon-Precision-Source.zip',source)
preview={}
for d in ('art/previews','previews'):
 for k,v in filemap(R/d,{'.png','.jpg','.webp','.mp4','.gif','.html','.md'},d+'/').items():
  # Only actual-model outputs. Internal comparison includes external reference and isn't needed publicly.
  if 'reference-comparison' not in k and 'internal-' not in k and '/checkpoint/' not in k and '-WIP' not in k: preview[k]=v
for f in (R/'audio/Polaris-047-Audio-Preview.ogg',):
 if f.is_file():preview[f.name]=f.read_bytes()
zipbytes('Kordon-Precision-Preview.zip',preview)
zipbytes('Kordon-Precision-Documentation.zip',docs)
archives=sorted(out.glob('Kordon-Precision-*.zip'))
(out/'SHA256SUMS.txt').write_text(''.join(f'{sha(f.read_bytes())}  {f.name}\n' for f in archives))
