"""FX15: reversible client-only update over the verified original FX14 ribbon jar."""
from pathlib import Path
import argparse,hashlib,json,os,tempfile
p=Path(__file__).resolve().parent
h=lambda d:hashlib.sha256(d).hexdigest()
def require(b,s):
 if not b:raise ValueError(s)
def write(q,d):
 fd,n=tempfile.mkstemp(dir=q.parent,prefix='.fx15-')
 try:
  with os.fdopen(fd,'wb') as f:f.write(d);f.flush();os.fsync(f.fileno())
  os.replace(n,q)
 finally:
  if os.path.exists(n):os.unlink(n)
def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--profile',type=Path,default=Path.home()/'Minecraft/home/Forge 1.20.1');g=a.add_mutually_exclusive_group();g.add_argument('--check',action='store_true');g.add_argument('--rollback',action='store_true');s=a.parse_args()
 root=s.profile.expanduser().absolute();mods=root/'mods';dest=mods/'Kordon-Eclipse-Ribbon-14.jar';bk=mods/'.kordon-fx15-original.jar.bak';core=mods/'Kordon-Systems.jar';m=json.loads((p/'manifest.json').read_text('utf8'))
 require(all(not x.is_symlink() for x in (root,mods,dest,bk,core)),'Символические ссылки не поддерживаются.')
 require(core.is_file() and h(core.read_bytes())==m['core'],'Нужен клиент с исходным RC3 и установленным FX14.')
 require(dest.is_file(),'Не найден установленный клиентский мод FX14.');old=dest.read_bytes();sha=h(old);new=(p/'payload.jar').read_bytes();require(h(new)==m['new'] and sha in (m['old'],m['pre'],m['new']),'Неизвестный или повреждённый JAR; ничего не изменено.')
 if bk.exists():require(bk.is_file() and h(bk.read_bytes())==m['old'],'Отказ: повреждена резервная копия.')
 require(sha==m['old'] or bk.is_file(),'Неучтённый FX15; не буду менять файл.')
 if s.check:print('FX15 установлен.' if sha==m['new'] else ('Найдена предыдущая ревизия FX15.' if sha==m['pre'] else 'Найден совместимый FX14.'));return
 if s.rollback:
  if sha==m['old']:
   if bk.exists():bk.unlink()
   print('Откат не нужен.');return
  data=bk.read_bytes();write(dest,data);require(h(dest.read_bytes())==m['old'],'Ошибка записи.');bk.unlink();print('Исходный FX14 восстановлен побайтно.');return
 if sha==m['new']:print('FX15 уже установлен.');return
 if not bk.exists():write(bk,old)
 require(h(bk.read_bytes())==m['old'] and h(dest.read_bytes())==sha,'Исходный файл изменился.')
 try:
  write(dest,new);require(h(dest.read_bytes())==m['new'],'Ошибка проверочной суммы.')
 except BaseException:
  write(dest,old);raise
 print('Готово: изменён только клиентский косметический мод следа «Затмения».')
if __name__=='__main__':
 try:main()
 except (ValueError,KeyError,OSError) as e:raise SystemExit(str(e))
