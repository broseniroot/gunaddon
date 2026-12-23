"""Обновляет только пять графических PNG из известной версии локального пака. Сеть не используется."""
import argparse,hashlib,json,os,shutil,tempfile,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest()
def inventory(path):
 with zipfile.ZipFile(path) as z:
  ns=z.namelist()
  if len(ns)!=len(set(ns)):raise ValueError('В ZIP повторяются имена файлов.')
  return {k:H(z.read(k)) for k in ns}
def atomic_copy(a,b):
 with tempfile.NamedTemporaryFile(dir=b.parent,delete=False) as o:
  t=Path(o.name)
  try:
   with a.open('rb') as i:shutil.copyfileobj(i,o)
   o.flush();os.fsync(o.fileno())
  except BaseException:t.unlink();raise
 try:os.replace(t,b)
 finally:
  if t.exists():t.unlink()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--profile',type=Path,default=Path.home()/'Minecraft/home/Forge 1.20.1');g=p.add_mutually_exclusive_group();g.add_argument('--check',action='store_true');g.add_argument('--rollback',action='store_true');a=p.parse_args()
 f=a.profile.expanduser().resolve()/'tacz/Kordon-Precision.zip';bk=f.parent/'.polaris-art12'/'Kordon-Precision.before-Art12.bak'
 if not f.is_file() or any(k.is_symlink() for k in (f.parent,f,bk.parent,bk)):raise ValueError('Не найден обычный файл пака, либо выбран символический путь.')
 spec=json.loads((ROOT/'manifest.json').read_text('utf-8'));raw=ROOT/'graphics.zip'
 if H(raw.read_bytes())!=spec['patch_sha256']:raise ValueError('Неверная контрольная сумма графического патча.')
 pats=inventory(raw);names={'assets/kordon_precision/textures/attachment/uv/horizon24'+s+'.png' for s in ('','_dark','_rust','_solar','_white')}
 if set(pats)!=names:raise ValueError('Неверный набор файлов.')
 def version(path):
  cur=inventory(path)
  return next((key for key,x in spec['entries'].items() if cur==dict(spec['common'],**x)),None)
 ver=version(f)
 if ver is None:raise ValueError('Обнаружен неизвестный или изменённый пак. Ничего не записано.')
 if a.check:print('Установлена '+ver+'.');return
 if a.rollback:
  if ver!='Art12':print('Установлена '+ver+'; откат не нужен.');return
  back=version(bk) if bk.is_file() else None
  if back not in ('Art10','Art11'):raise ValueError('Резервная копия не найдена или не опознана.')
  atomic_copy(bk,f);print('Восстановлена '+back+'.');return
 if ver=='Art12':print('Art12 уже установлена.');return
 orig=H(f.read_bytes());bk.parent.mkdir(exist_ok=True)
 if bk.exists() and H(bk.read_bytes())!=orig:raise ValueError('Существует другая резервная копия; она не была перезаписана.')
 if not bk.exists():atomic_copy(f,bk)
 if H(bk.read_bytes())!=orig:raise ValueError('Не удалось подтвердить резервную копию.')
 fd,n=tempfile.mkstemp(dir=f.parent);os.close(fd);tmp=Path(n)
 try:
  with zipfile.ZipFile(f) as z,zipfile.ZipFile(raw) as patch,zipfile.ZipFile(tmp,'w') as out:
   for info in z.infolist():out.writestr(info,patch.read(info.filename) if info.filename in pats else z.read(info))
  if version(tmp)!='Art12' or H(f.read_bytes())!=orig:raise ValueError('Не совпали контрольные суммы при установке.')
  os.replace(tmp,f);print('Art12 установлена поверх '+ver+'.')
 finally:
  if tmp.exists():tmp.unlink()
if __name__=='__main__':
 try:main()
 except (ValueError,OSError,zipfile.BadZipFile) as e:raise SystemExit(str(e))
