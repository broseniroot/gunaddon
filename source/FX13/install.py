"""Локальный установщик Art13 только для опознанной Art12. Не запускать во время работы игры/сервера."""
from pathlib import Path
import os,argparse,hashlib,zipfile,io,json,tempfile
ROOT=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
def rd(path):
 with zipfile.ZipFile(path) as z:
  ns=z.namelist()
  if len(ns)!=len(set(ns)):raise ValueError('ZIP содержит дубликаты имён.')
  return {k:z.read(k) for k in ns}
def hs(data):return {k:H(v) for k,v in data.items()}
def put(f,b):
 fd,tmp=tempfile.mkstemp(prefix='.fx13-',dir=f.parent);tmp=Path(tmp)
 try:
  with os.fdopen(fd,'wb') as o:o.write(b);o.flush();os.fsync(o.fileno())
  os.replace(tmp,f)
 finally:
  if tmp.exists():tmp.unlink()
def fresh_zip(orig,delta):
 buf=io.BytesIO()
 with zipfile.ZipFile(io.BytesIO(orig)) as a,zipfile.ZipFile(buf,'w') as out:
  for entry in a.infolist():out.writestr(entry,delta.get(entry.filename,a.read(entry)))
  for k,v in delta.items():
   if k not in a.namelist():out.writestr(k,v,compress_type=zipfile.ZIP_DEFLATED)
 return buf.getvalue()
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument('--profile',type=Path,default=Path.home()/'Minecraft/home/Forge 1.20.1');p.add_argument('--server',action='store_true',help='Только визуальный эффект на игровом хосте; не изменять серверный пак.')
 g=p.add_mutually_exclusive_group();g.add_argument('--check',action='store_true');g.add_argument('--rollback',action='store_true')
 a=p.parse_args();d=a.profile.expanduser().absolute()
 if not d.is_dir() or d.is_symlink():raise ValueError('Нет папки обычного профиля.')
 core=d/'mods/Kordon-Systems.jar';mod=d/'mods/Kordon-Eclipse-Surface-13.jar';pack=d/'tacz/Kordon-Precision.zip'
 home=(d/'mods' if a.server else d/'tacz')/'.kordon-fx13';receipt=home/'install.json';bak=home/'Kordon-Precision.before-FX13.bak'
 check=[core.parent,core,mod,home,receipt,bak]+([] if a.server else [pack.parent,pack])
 if any(q.is_symlink() for q in check):raise ValueError('Обнаружена символическая ссылка; ничего не изменено.')
 M=json.loads((ROOT/'manifest.json').read_text('utf8'))
 if not core.is_file() or H(core.read_bytes())!=M['system']:raise ValueError('Требуется оригинальный Kordon-Systems.jar от RC3.')
 j=(ROOT/'Kordon-Eclipse-Surface-13.jar').read_bytes();raw=(ROOT/'display-delta.zip').read_bytes()
 if H(j)!=M['companion'] or H(raw)!=M['delta']:raise ValueError('Неверная контрольная сумма комплекта.')
 if mod.exists() and H(mod.read_bytes())!=M['companion']:raise ValueError('Существующий JAR отличается. Ничего не изменено.')
 marker=json.loads(receipt.read_text('utf8')) if receipt.is_file() else None
 if marker and (marker.get('kit')!='FX13' or marker.get('role')!=('server' if a.server else 'client')):raise ValueError('Неизвестная запись установки.')
 if mod.exists() and not marker:raise ValueError('Добавочный мод уже существует, но не принадлежит этой установке. Не перезаписан.')
 data=None;ver=None;before=None
 if not a.server:
  if not pack.is_file():raise ValueError('Не найден tacz/Kordon-Precision.zip.')
  before=pack.read_bytes();cur=hs(rd(io.BytesIO(before)))
  ver=next((n for n in ('Art12','FX13') if cur==M[n]),None)
  if not ver:raise ValueError('Пак изменён или версия неизвестна; требуется Art12.')
  if ver=='FX13' and not marker:raise ValueError('FX13 без записи установки: автоматическая замена запрещена.')
 if a.check:
  print(('Серверный профиль' if a.server else ver)+'; дополнение поверхности: '+('есть' if mod.exists() else 'нет'));return
 if a.rollback:
  if not marker:print('Откат не нужен.');return
  if not a.server:
   if not bak.is_file() or H(bak.read_bytes())!=marker.get('before') or hs(rd(bak))!=M['Art12']:raise ValueError('Не опознана исходная резервная копия.')
   if ver=='FX13':put(pack,bak.read_bytes())
  if mod.exists():mod.unlink()
  receipt.unlink();print('Откат выполнен. Исходные файлы сохранены.');return
 if not a.server and ver=='FX13' and mod.is_file():print('FX13 уже установлена.');return
 if a.server and marker and mod.is_file():print('FX13 уже установлена.');return
 if not a.server and ver=='Art12':
  data=fresh_zip(before,rd(io.BytesIO(raw)))
  if hs(rd(io.BytesIO(data)))!=M['FX13']:raise ValueError('Не совпал состав обновления.')
 home.mkdir(exist_ok=True)
 if not a.server and ver=='Art12':
  if bak.exists() and H(bak.read_bytes())!=H(before):raise ValueError('Не будет перезаписана отличающаяся резервная копия.')
  if not bak.exists():put(bak,before)
 if not marker:
  marker={'kit':'FX13','role':'server' if a.server else 'client','before':None if a.server else H(before)}
  put(receipt,json.dumps(marker).encode())
 newmod=False;changed=False
 try:
  if not mod.exists():put(mod,j);newmod=True
  if data is not None:
   if H(pack.read_bytes())!=H(before):raise ValueError('Пак изменился во время установки.')
   put(pack,data);changed=True
  if H(mod.read_bytes())!=M['companion'] or (not a.server and hs(rd(pack))!=M['FX13']):raise ValueError('Проверка после записи не прошла.')
 except BaseException:
  if changed:put(pack,before)
  if newmod and mod.exists():mod.unlink()
  raise
 print('FX13: '+('эффект поверхности установлен на игровом хосте.' if a.server else 'графика следа и модуль для одиночной игры установлены.'))
if __name__=='__main__':
 try:main()
 except (ValueError,OSError,zipfile.BadZipFile) as e:raise SystemExit(str(e))
