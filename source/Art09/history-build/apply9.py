"""Только графические атласы. Сеть, системные настройки и сам Minecraft не используются."""
import argparse,os,tempfile,json,hashlib,zipfile,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent
h=lambda b:hashlib.sha256(b).hexdigest()
def members(z):
 with zipfile.ZipFile(z)as f:
  if len(f.namelist())!=len(set(f.namelist())):raise ValueError('Повтор имени в ZIP.')
  return {i.filename:h(f.read(i))for i in f.infolist()}
def copyatom(src,dest):
 fd,n=tempfile.mkstemp(dir=dest.parent,prefix='.art9-copy-');os.close(fd);t=Path(n)
 try:
  with t.open('wb')as a,src.open('rb')as b:shutil.copyfileobj(b,a);a.flush();os.fsync(a.fileno())
  os.replace(t,dest)
 finally:t.unlink(missing_ok=True)
def run():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--profile',type=Path,default=Path.home()/'Minecraft/home/Forge 1.20.1');gr=p.add_mutually_exclusive_group();gr.add_argument('--check',action='store_true');gr.add_argument('--rollback',action='store_true');a=p.parse_args()
 root=a.profile.expanduser().resolve();f=root/'tacz/Kordon-Precision.zip';bk=f.parent/'.polaris-art9'/'Kordon-Precision.Art8.bak'
 if not f.is_file() or any(x.is_symlink()for x in (f.parent,f,bk.parent,bk)):raise ValueError('Не найден обычный установленный пак Art8. Проверьте --profile.')
 meta=json.loads((ROOT/'manifest.json').read_text('utf8'));raw=ROOT/'graphics.zip'
 if h(raw.read_bytes())!=meta['patch_sha256']:raise ValueError('Не совпала SHA-256 патча.')
 patch=members(raw);m6=meta['art8_entries'];m7={**m6,**patch}
 if set(patch)!={'assets/kordon_precision/textures/attachment/uv/horizon24'+s+'.png' for s in ('','_dark','_rust','_solar','_white')}:raise ValueError('Недопустимый состав графического патча.')
 st=members(f)
 if st not in (m6,m7):raise ValueError('Эта версия отличается от Art8/Art9: ничего не записано.')
 if a.check:print('Проверено:', 'Art9 · Полярное стекло' if st==m7 else 'Art8 · готов к обновлению');return
 if a.rollback:
  if st==m6:print('Уже Art8.');return
  if not bk.is_file() or members(bk)!=m6:raise ValueError('Нет достоверной резервной копии Art8.')
  copyatom(bk,f);print('Art8 восстановлен из резервной копии.');return
 if st==m7:print('Уже Art9 · Полярное стекло.');return
 original=h(f.read_bytes());bk.parent.mkdir(exist_ok=True)
 if bk.exists() and h(bk.read_bytes())!=original:raise ValueError('Резервная копия отличается; перезапись запрещена.')
 if not bk.exists():copyatom(f,bk)
 if h(bk.read_bytes())!=original:raise ValueError('Не совпала резервная копия.')
 fd,n=tempfile.mkstemp(dir=f.parent,prefix='.art9-');os.close(fd);t=Path(n)
 try:
  with zipfile.ZipFile(f)as z,zipfile.ZipFile(raw)as d,zipfile.ZipFile(t,'w')as dst:
   for i in z.infolist():dst.writestr(i,d.read(i.filename) if i.filename in patch else z.read(i))
  if members(t)!=m7 or h(f.read_bytes())!=original:raise ValueError('При проверке временной копии обнаружено изменение.')
  os.replace(t,f);print('Установлен Art9 · Полярное стекло. Изменены только пять текстур.')
 finally:t.unlink(missing_ok=True)
if __name__=='__main__':
 try:run()
 except (OSError,ValueError,zipfile.BadZipFile)as e:raise SystemExit(str(e))
