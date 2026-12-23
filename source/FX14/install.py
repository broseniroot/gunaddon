"""Локальный, обратимый установщик художественных эффектов Polaris FX14."""
from pathlib import Path
import argparse, zipfile, hashlib, os, tempfile, json, io
HERE=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def change(path,raw):
 fd,n=tempfile.mkstemp(prefix='.kordon14-',dir=path.parent)
 try:
  with os.fdopen(fd,'wb') as f: f.write(raw);f.flush();os.fsync(f.fileno())
  os.replace(n,path)
 finally:
  if os.path.exists(n):os.unlink(n)
def readzip(raw):
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assertlen=len(z.namelist())
  if assertlen!=len(set(z.namelist())):raise ValueError('Повторяющиеся пути ZIP.')
  return {k:H(z.read(k)) for k in z.namelist()}
def swap(raw,key,val):
 b=io.BytesIO()
 with zipfile.ZipFile(io.BytesIO(raw)) as a,zipfile.ZipFile(b,'w') as z:
  for n in a.infolist():z.writestr(n,val if n.filename==key else a.read(n))
 return b.getvalue()
def require(ok,msg):
 if not ok:raise ValueError(msg)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--profile',type=Path,default=Path.home()/'Minecraft/home/Forge 1.20.1');p.add_argument('--server',action='store_true');g=p.add_mutually_exclusive_group();g.add_argument('--check',action='store_true');g.add_argument('--rollback',action='store_true');a=p.parse_args()
 root=a.profile.expanduser().absolute();mods=root/'mods';tacz=root/'tacz';core=mods/'Kordon-Systems.jar';surface=mods/'Kordon-Eclipse-Surface-13.jar';ribbon=mods/'Kordon-Eclipse-Ribbon-14.jar';pack=tacz/'Kordon-Precision.zip'
 role='server' if a.server else 'client';home=(mods if a.server else tacz)/('.kordon-fx14-'+role);receipt=home/'install.json';backup=home/'Kordon-Precision.before-fx14.bak'
 paths=[root,mods,core,surface,home,receipt,backup]+([] if a.server else [tacz,ribbon,pack])
 require(not any(q.is_symlink() for q in paths),'Символические ссылки не поддерживаются.');m=json.loads((HERE/'manifest.json').read_text('utf8'))
 require(root.is_dir() and core.is_file() and H(core.read_bytes())==m['system'],'Требуется профиль с неизменённым Kordon-Systems.jar от RC3.')
 for h,n in [line.split('  ',1) for line in (HERE/'SHA256SUMS.txt').read_text().splitlines() if line]:require(H((HERE/n).read_bytes())==h,'Не совпала контрольная сумма комплекта: '+n)
 files={surface:(HERE/surface.name).read_bytes()}
 if not a.server:files[ribbon]=(HERE/ribbon.name).read_bytes()
 for q,v in files.items():require(not q.exists() or(q.is_file() and H(q.read_bytes())==H(v)),'Неизвестный установленный JAR: '+q.name+'; ничего не изменено.')
 state=json.loads(receipt.read_text('utf8')) if receipt.is_file() else None
 if state:require(state.get('kit')=='FX14' and state.get('role')==role,'Неизвестная запись установки; ничего не изменено.')
 if not a.server and ribbon.exists() and not state:raise ValueError('Есть неучтённый клиентский JAR FX14; ничего не изменено.')
 base='server';raw=None
 if not a.server:
  require(pack.is_file(),'Не найден оружейный пак');raw=pack.read_bytes();cur=readzip(raw);base=next((n for n in ['Art12','FX13','FX14-from13'] if m[n]==cur),None)
  require(base is not None,'Пак отличается от Art12/FX13. Ничего не изменено.')
  require(base!='FX14-from13' or state is not None,'Неучтённый изменённый пак.')
 if state:require(base in (state['previous'],'FX14-from13') and (base!='FX14-from13' or state['previous']=='FX13'),'Пак изменился после установки.')
 if a.check:
  print(role,base,'; FX14:',('есть' if not a.server and ribbon.exists() else '—'),'; частицы поверхности:',('есть' if surface.exists() else 'нет'));return
 if a.rollback:
  if not state:print('Откат не нужен.');return
  if not a.server and state['previous']=='FX13':
   require(backup.is_file(),'Нет резервной копии FX13.');old=backup.read_bytes()
   require(H(old)==state['raw'] and readzip(old)==m['FX13'],'Повреждена резервная копия FX13.')
   if base=='FX14-from13':change(pack,old)
  for q in files:
   if q.exists() and q.name in state['created']:q.unlink()
  receipt.unlink();print('Откат выполнен.');return
 if state and all(q.is_file() for q in files) and (a.server or base!='FX13'):
  print('FX14 уже установлена.');return
 new=None
 if base=='FX13':
  oldval=(HERE/'art12-display.json').read_bytes()
  new=swap(raw,m['display'],oldval);require(readzip(new)==m['FX14-from13'],'Неверная замена косметического описания.')
 home.mkdir(exist_ok=True)
 if new is not None:
  if backup.exists():require(H(backup.read_bytes())==H(raw),'Найдена другая резервная копия; не перезаписана.')
  else:change(backup,raw)
 had_state=state is not None
 if not state:
  state={'kit':'FX14','role':role,'previous':base,'raw':None if raw is None else H(raw),'created':[q.name for q in files if not q.exists()]};change(receipt,json.dumps(state,sort_keys=True).encode())
 added=[];swapped=False
 try:
  if new is not None:require(pack.read_bytes()==raw,'Пак изменился во время установки.');change(pack,new);swapped=True
  for q,v in files.items():
   if not q.exists():change(q,v);added.append(q)
   require(H(q.read_bytes())==H(v),'Не прошла проверка записи '+q.name)
  if not a.server:require(readzip(pack.read_bytes())==m['FX14-from13' if state['previous']=='FX13' else 'Art12'],'Не прошла проверка пака.')
 except BaseException:
  for q in added:q.unlink(missing_ok=True)
  if swapped:change(pack,raw)
  if not had_state:receipt.unlink(missing_ok=True)
  raise
 print('Установлено: '+('только материал поверхности.' if a.server else 'лента FX14 и материал поверхности.'))
if __name__=='__main__':
 try:main()
 except (ValueError,KeyError,OSError,zipfile.BadZipFile) as e:raise SystemExit(str(e))
