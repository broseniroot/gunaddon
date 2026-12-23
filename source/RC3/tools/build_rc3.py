#!/usr/bin/env python3
"""Assemble only original Polaris 047 artifacts, exact manifest, deterministic ZIPs."""
import argparse, hashlib, json, zipfile, pathlib, re
P=pathlib.Path; R=P(__file__).resolve().parents[1]
p=argparse.ArgumentParser();p.add_argument('--jar',required=True,type=P);p.add_argument('--engine-pack',type=P,default=R/'engine/pack');p.add_argument('--art-pack',type=P,default=R/'art/pack');p.add_argument('--label',default='RC3');p.add_argument('--engine-root',type=P,required=True);p.add_argument('--art-root',type=P,required=True);p.add_argument('--docs',type=P,required=True);p.add_argument('--installer',type=P,default=R/'tools/installer');a=p.parse_args()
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
for source in (a.engine_pack,a.art_pack,R/'rc3-audio/pack'):
 merge(pack,filemap(source,{'.json','.lua','.png','.ogg','.toml','.mcmeta'}))
merge(pack,filemap(R/'datapack/gun-recipes',{'.json'}),True)
assert any('/geo_models/' in k for k in pack)
assert any('/index/guns/' in k for k in pack)
assert all('DistantHorizons' not in k for k in pack)
# No old synthetic OGG may survive in any packaged logical event.
old_audio=json.loads((R/'rc3-audio/previous-ogg-sha256.json').read_text())
audio_prefix='assets/kordon_precision/tacz_sounds/polaris/'
for name,oldsha in old_audio.items():
 key=audio_prefix+name+'.ogg'
 assert key in pack and sha(pack[key])!=oldsha, 'obsolete or missing audio: '+key
assert not any('/synth.py' in k for k in pack)
with zipfile.ZipFile(R/'releases/RC2/Kordon-Precision.zip') as prev:
 changed={key for key in pack if key.startswith(audio_prefix) and key.endswith('.ogg') and sha(pack[key])!=sha(prev.read(key))}
 assert changed=={audio_prefix+'archive.ogg',audio_prefix+'archive_signal.ogg'},changed
for k,v in pack.items():
 if k.endswith(('.json','.mcmeta')):json.loads(v)
gun=zipbytes('Kordon-Precision.zip',pack)
exp=(R/'datapack/Kordon-Expedition.zip').read_bytes()
jar=a.jar.read_bytes()
with zipfile.ZipFile(a.jar) as z:assert z.testzip() is None and 'META-INF/mods.toml' in z.namelist()
payload={'tacz/Kordon-Precision.zip':gun,'config/paxi/datapacks/Kordon-Expedition.zip':exp,'mods/Kordon-Systems.jar':jar}
manifest=(json.dumps({k:sha(v) for k,v in payload.items()},sort_keys=True,indent=2)+'\n').encode()
installer=filemap(a.installer,{'.py','.sh','.cmd'})
docs=filemap(a.docs,{'.md','.txt','.html','.toml','.json'})
if not docs: raise ValueError('documentation required')
base={**installer,**docs,'manifest.json':manifest,**{'payload/'+k:v for k,v in payload.items()}}
zipbytes('Kordon-Precision-Client.zip',{**base,'CLIENT.txt':'Kordon Precision 047 RC3. Проверяй статус кандидата и отчёт.\n'.encode()})
zipbytes('Kordon-Precision-Server.zip',{**base,'SERVER.txt':'Kordon Precision 047 RC3. Не ставить на рабочий сервер без разрешения и резервной копии.\n'.encode()})
source={**docs}
for d,allow in [('engine/src',{'.java','.json','.toml','.mcmeta','.cfg'}),('engine/tools',{'.py','.sh','.md'}),('engine/tests',{'.java','.py','.lua','.md','.json','.toml','.sh','.txt','.mcmeta'}),('engine/pack',{'.json','.lua','.png','.mcmeta'}),('engine/config',{'.toml','.json'}),('engine/documentation',{'.md','.txt'}),('engine/libs',{'.md','.txt'}),('art/src',{'.py','.json','.sh','.md','.html'}),('art/integration',{'.lua','.json','.md'}),('art/docs',{'.md','.txt'}),('art/sources',{'.bbmodel','.blend','.ora','.png','.json','.svg','.glb','.gltf','.md'}),('art/pack',{'.json','.lua','.png','.mcmeta'}),('art/tests',{'.json','.py','.md','.txt','.lua','.java'}),('rc3-audio/masters',{'.wav'}),('rc3-audio/raw',{'.mp3','.ogg','.wav'}),('rc3-audio/pack',{'.ogg'}),('rc3-audio/tests',{'.py','.json'}),('datapack/pack',{'.json','.mcfunction','.mcmeta'}),('datapack/gun-recipes',{'.json'}),('tools/installer',{'.py','.sh','.cmd'})]:
 folder=(a.engine_root/P(d).relative_to('engine')) if d.startswith('engine/') else (a.art_root/P(d).relative_to('art')) if d.startswith('art/') else (R/d);merge(source,filemap(folder,allow,d+'/'))
for d in ('art/ART-HANDOFF.md','art/ART-ABI.json','rc3-audio/fetch_sources.py','rc3-audio/assemble_recordings.py','rc3-audio/audio_manifest.json','rc3-audio/sources.json','rc3-audio/event-abi.json','rc3-audio/previous-ogg-sha256.json','rc3-audio/AUDIO-CREDITS.md','datapack/build.py','tools/build_rc3.py','tools/probe.py','tests/test_installer.py','tests/case_matrix.py','tests/world_integrity.py','tests/matrix.json','tests/update_matrix.py','revis-rc3/tests/native-rig/NativeRigProbe.java','revis-rc3/tests/native-rig/native_probe.py','tools/rc3_probe.py','revis-rc3/tests/entity-preservation.py','tools/check_resources.py','engine/build.gradle','engine/settings.gradle','engine/gradle.properties','engine/gradlew','engine/gradlew.bat','engine/gradle/wrapper/gradle-wrapper.properties','engine/gradle/wrapper/gradle-wrapper.jar','engine/LICENSE-Apache-2.0.txt','engine/THIRD-PARTY-NOTICES.txt'):
 x=(a.engine_root/P(d).relative_to('engine')) if d.startswith('engine/') else (a.art_root/P(d).relative_to('art')) if d.startswith('art/') else R/d
 if x.is_file():source[d.removeprefix('revis-rc3/')]=x.read_bytes()
# Retain only audio source media actually used. Do not redistribute audition-only files.
used_keys={x['source'] for row in json.loads((R/'rc3-audio/audio_manifest.json').read_text()) for x in row['source'] if 'source' in x}
used_files={x['file'] for x in json.loads((R/'rc3-audio/sources.json').read_text()) if x['key'] in used_keys}
for k in list(source):
 if k.startswith('rc3-audio/raw/') and P(k).name not in used_files:del source[k]
zipbytes('Kordon-Precision-Source.zip',source)
preview={}
for d in ('art/previews',):
 for k,v in filemap(a.art_root/'previews',{'.png','.jpg','.webp','.mp4','.gif','.html','.md'},d+'/').items():
  # Only actual-model outputs. Internal comparison includes external reference and isn't needed publicly.
  if 'reference-comparison' not in k and 'internal-' not in k and '/checkpoint/' not in k and '-WIP' not in k: preview[k]=v
for f in (R/'rc3-audio/Polaris-047-Recorded-Audio-Preview.ogg',):
 if f.is_file():preview[f.name]=f.read_bytes()
zipbytes('Kordon-Precision-Preview.zip',preview)
zipbytes('Kordon-Precision-Documentation.zip',docs)
archives=sorted(out.glob('Kordon-Precision-*.zip'))
(out/'SHA256SUMS.txt').write_text(''.join(f'{sha(f.read_bytes())}  {f.name}\n' for f in archives))
