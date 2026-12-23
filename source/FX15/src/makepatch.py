from pathlib import Path
import hashlib,io,json,subprocess,zipfile,sys,tempfile,shutil,os
p=Path(__file__).resolve().parent;o=p.parent/'out';w=p.parent/'work';h=lambda d:hashlib.sha256(d).hexdigest();parse=lambda s:json.dumps(s,indent=2,sort_keys=True).encode()
base=Path(sys.argv[1]);core=Path(sys.argv[2]);data=(p/'Kordon-Eclipse-Ribbon-14.jar').read_bytes();old=base.read_bytes();m={'old':h(old),'pre':'279c90b778e889a9c497961516519da2832565d9b1a5dbf4ea0db618230b5f8a','new':h(data),'core':h(core.read_bytes())}
ru='Обновление только для клиента с установленным FX14. Закрой Minecraft; распакуй ZIP. Fedora: sh ./INSTALL.sh --profile "$HOME/Minecraft/home/Forge 1.20.1". До установки: добавь --check, для отката --rollback. Windows: INSTALL.cmd --profile "Путь к профилю" (нужен Python 3). Сначала откати FX15, если хочешь затем откатить FX14.\nВнутри изменяются только четыре художественные текстуры и отрисовка их фаз. Сторонние моды, профиль, мир, остальные режимы и игровой код стрельбы не изменяются. Штатная пыль поверхности от FX14 сохраняется. Испытан изолированный цикл через INSTALL.sh, а не запущенное окно игры.\n'
files={'payload.jar':data,'manifest.json':parse(m),'INSTALL.sh':b'#!/bin/sh\nset -eu\nexec python3 "$(dirname "$0")/install.py" "$@"\n','INSTALL.cmd':b'@echo off\r\npy -3 "%~dp0install.py" %*\r\n','install.py':(p/'install.py').read_bytes(),'README-RU.txt':ru.encode()}
files['SHA256SUMS.txt']=''.join(h(v)+'  '+k+'\n' for k,v in sorted(files.items())).encode()
out=o/'Kordon-Precision-FX15-Client-Patch.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for k,v in files.items():z.writestr(k,v)
# Exercise exact public launcher and payload, including resource-preservation invariants and unknown-file refusal.
with tempfile.TemporaryDirectory() as td:
 t=Path(td);kit=t/'Kit';prof=t/'Тестовый профиль с пробелами';mods=prof/'mods';mods.mkdir(parents=True)
 with zipfile.ZipFile(out) as z:z.extractall(kit)
 def run(*args,code=0):
  r=subprocess.run(['sh',str(kit/'INSTALL.sh'),'--profile',str(prof),*args],capture_output=True,text=True);assert r.returncode==code,(r.returncode,r.stdout,r.stderr);return r.stdout
 (mods/'Kordon-Systems.jar').write_bytes(core.read_bytes());dest=mods/base.name;dest.write_bytes(old)
 (prof/'options.txt').write_bytes(b'unchanged');(mods/'other.jar').write_bytes(b'no touch')
 assert 'FX14' in run('--check');run();assert dest.read_bytes()==data and 'FX15' in run('--check') and 'уже' in run()
 run('--rollback');assert dest.read_bytes()==old and 'не нужен' in run('--rollback')
 dest.write_bytes(b'different');run(code=1);assert dest.read_bytes()==b'different';assert (prof/'options.txt').read_bytes()==b'unchanged' and (mods/'other.jar').read_bytes()==b'no touch' and (mods/'Kordon-Systems.jar').read_bytes()==core.read_bytes()
 if (w/'previous-revision.jar').is_file():
  dest.write_bytes(old);run();dest.write_bytes((w/'previous-revision.jar').read_bytes());assert 'предыдущая' in run('--check');run();assert dest.read_bytes()==data;run('--rollback');assert dest.read_bytes()==old
  print('PASS: previous FX15 client safely upgraded, original FX14 restored.')
 print('PASS: FX14 detection, genuine FX15 install, status, idempotence, byte-identical rollback, unknown file refused; neighboring file and settings preserved.')
print(out.name,h(out.read_bytes()))
