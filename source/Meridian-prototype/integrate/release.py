#!/usr/bin/env python3
from pathlib import Path,PurePosixPath
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
import argparse,hashlib,json,re,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'releases'
ap=argparse.ArgumentParser()
ap.add_argument('--ballistics',type=Path)
ap.add_argument('--docs',required=True,type=Path)
ap.add_argument('--art-dir',choices=('art','art-v2'),default='art')
a=ap.parse_args()
assert a.docs.is_dir()
OUT.mkdir(exist_ok=True)
work=OUT/'staging';work.mkdir(exist_ok=True)
subprocess.run([sys.executable,str(ROOT/'integrate/build_packs.py'),str(work),'--art-dir',a.art_dir],check=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def pack(name, files):
 dst=OUT/name
 with ZipFile(dst,'w',ZIP_DEFLATED,compresslevel=9) as z:
  for k,b in sorted(files.items()):
   rel=PurePosixPath(k)
   assert not rel.is_absolute() and '..' not in rel.parts and '\\' not in k
   entry=ZipInfo(k,(2026,12,22,0,0,0))
   entry.external_attr=(0o100755 if (n:=rel.name).endswith('.sh') or n=='gradlew' else 0o100644)<<16
   z.writestr(entry,b,compress_type=ZIP_DEFLATED,compresslevel=9)
 with ZipFile(dst) as z:
  assert z.testzip() is None
 print(name,len(files),dst.stat().st_size,sha(dst.read_bytes()))
 return dst
def read_paths(sub, allowed, custom=None):
 directory=ROOT/sub;result={}
 for f in sorted(directory.rglob('*')):
  r=f.relative_to(directory)
  if f.is_symlink():raise ValueError(f'Refusing link: {sub}/{r}')
  if not f.is_file() or any(x.startswith('.') or x=='__pycache__' for x in r.parts):continue
  if f.suffix.lower() not in allowed:continue
  k=(PurePosixPath(sub)/r.as_posix()).as_posix() if custom is None else (PurePosixPath(custom)/r.as_posix()).as_posix()
  result[k]=f.read_bytes()
 return result
built=[work/'Kordon-Precision.zip',work/'Kordon-Contracts.zip']
payload={'tacz/Kordon-Precision.zip':built[0].read_bytes(),'config/paxi/datapacks/Kordon-Contracts.zip':built[1].read_bytes()}
if a.ballistics:
 assert a.ballistics.name.endswith('.jar')
 b=a.ballistics.read_bytes()
 with ZipFile(a.ballistics) as z:
  assert z.testzip() is None
  assert 'META-INF/mods.toml' in z.namelist()
  for k in z.namelist():
   assert k.startswith(('dev/kordon/precision/','META-INF/')) or k in ('pack.mcmeta','assets/kordon_precision/lang/en_us.json','assets/kordon_precision/lang/ru_ru.json'),f'Unexpected class/resource {k}'
 payload['mods/Kordon-Ballistics.jar']=b
manifest=json.dumps({k:sha(v) for k,v in payload.items()},sort_keys=True,indent=2).encode()+b'\n'
installer={p.name:p.read_bytes() for p in (ROOT/'integrate/installer').iterdir() if p.is_file() and p.name.startswith('INSTALL-POLARIS.')}
docs={p.name:p.read_bytes() for p in a.docs.iterdir() if p.is_file() and p.suffix=='.md'}
assert {'INSTALL-RU.md','Kordon-Precision-Test-Report-RU.md','LICENSE-RESOURCES.md'}<=docs.keys()
candidate={**installer,**docs,'manifest.json':manifest,**{'payload/'+k:v for k,v in payload.items()}}
packs=[
 pack('Kordon-Precision-Client.zip',{**candidate,'КЛИЕНТ.txt':'Поставь поверх клиентского профиля Северный кордон 1.3 RC2. Открой INSTALL-RU.md. Важно: для сетевой игры аддон должен быть согласованно установлен и на сервере.\n'.encode('utf-8')}),
 pack('Kordon-Precision-Server.zip',{**candidate,'СЕРВЕР.txt':'Устанавливать только в отдельный Forge 1.20.1 профиль Северный кордон 1.3 RC2. Основной сервер только после согласования и свежего резервного копирования. Открой INSTALL-RU.md.\n'.encode('utf-8')})
]
# Explicit allowlist: no references, private audit data, RC2 binaries/world saves or third-party caches.
source={**docs}
parts=[
 ('game/pack',{'.json','.lua','.png','.ogg','.lang'}),
 ('game/contracts',{'.json','.mcmeta','.mcfunction'}),
 ('game/config',{'.json'}),
 ('game/tools',{'.py'}),
 ('game/tests',{'.java','.py','.lua','.md'}),
 ('game/art-regression',{'.py','.md','.java'}),
 ('game/originals',{'.json','.png'}),
 ('game/docs',{'.md','.txt'}),
 ('game/sidecar/src',{'.java','.toml','.mcmeta','.properties','.json'}),
 ('game/sidecar/libs',{'.md','.txt'}),
 ('art/src',{'.py','.json','.txt','.md','.sh'}),
 ('art/sources',{'.bbmodel','.blend','.ora','.wav','.ogg','.png','.json','.md','.txt','.svg','.glb','.gltf'}),
 ('art/pack',{'.json','.png','.ogg','.lua'}),
 ('art/tests',{'.py','.java','.md','.txt'}),
 ('integrate/installer',{'.py','.cmd','.sh'}),
]
for d,k in parts:
 n=a.art_dir+d[3:] if d.startswith('art/') else d
 if (ROOT/n).is_dir():source.update(read_paths(n,k,d))
for fn in ('integrate/build_packs.py','integrate/release.py','integrate/test_installer.py','game/sidecar/build_local.py','game/sidecar/srg-1.20.1.json','game/sidecar/build.gradle','game/sidecar/settings.gradle','game/sidecar/gradle.properties','game/sidecar/gradlew','game/sidecar/gradlew.bat','game/sidecar/LICENSE-Apache-2.0.txt','game/sidecar/THIRD-PARTY-NOTICES.txt','game/sidecar/gradle/wrapper/gradle-wrapper.properties','game/sidecar/gradle/wrapper/gradle-wrapper.jar'):
 p=ROOT/fn
 if p.is_file():source[fn]=p.read_bytes()
for part in ('CLIENT','SERVER'):
 result_dir='game/art-regression/results/'+part
 if (ROOT/result_dir).is_dir():source.update(read_paths(result_dir,{'.json','.txt','.png'}))
f=ROOT/'game/art-regression/results/mutation-controls.json'
if f.is_file():source['game/art-regression/results/mutation-controls.json']=f.read_bytes()
source['qa/PolarisQA.java']=(ROOT/'qa-tools/src/kordonqa/PolarisQA.java').read_bytes()
packs.append(pack('Kordon-Precision-Source.zip',source))
preview=read_paths(a.art_dir+'/preview',{'.png','.jpg','.webp','.gif','.mp4','.md','.html'},'renders')
assert sum(k.endswith(('.png','.jpg','.webp')) for k in preview)>=8
packs.append(pack('Kordon-Precision-Preview.zip',preview))
for n,b in docs.items(): (OUT/n).write_bytes(b)
(OUT/'SHA256SUMS.txt').write_text(''.join(sha(p.read_bytes())+'  '+p.name+'\n' for p in packs))
