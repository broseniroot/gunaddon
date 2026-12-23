#!/usr/bin/env python3
"""Isolated Kordon Precision installer. Python 3.9+. Avoids options and world."""
import argparse, hashlib, json, os, pathlib, re, shutil, sys
P=pathlib.Path
HOME=P.home()
HERE=P(__file__).resolve().parent
FILES=('tacz/Kordon-Precision.zip','config/paxi/datapacks/Kordon-Expedition.zip','mods/Kordon-Systems.jar','config/paxi/datapacks/Kordon-Contracts.zip','mods/Kordon-Ballistics.jar')
NEW_FILES=FILES[:3]
TACZ='mods/tacz-forge-1.20.1-1.2.0-hotfix2.jar'
GECKO='mods/geckolib-forge-1.20.1-4.8.4.jar'
RC2='config/paxi/datapacks/kordon13.zip'
PINNED={
TACZ:'02c527ba47e90c455f2c6b49407b59bf9235c41d23797de427975695a198e47a',
GECKO:'4518779a31b6c2abb92c98b5ad17ef3d60177df68626bfc86c44de2764913c2b',
RC2:'bfeb4e1557f39f49cb5e86c3abc3edd68545c9606c9c7cccd97ca87d7fc038d1'
}
def digest(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
def status(p):
    if p.is_symlink(): raise ValueError(f'Неожиданная символьная ссылка: {p.name}')
    if p.exists() and not p.is_file(): raise ValueError(f'Ожидался файл: {p.name}')
    return digest(p) if p.is_file() else None
def write_atomic(dst,src=None,body=None):
    tmp=dst.with_name(f'.{dst.name}.polaris.part')
    if tmp.is_symlink():raise ValueError(f'Временный файл является ссылкой: {tmp.name}')
    try:
        with open(tmp,'wb') as f:
            if src is not None:
                with open(src,'rb') as r:shutil.copyfileobj(r,f)
            else:f.write(json.dumps(body,ensure_ascii=False,sort_keys=True).encode('utf-8')+b'\n')
            f.flush();os.fsync(f.fileno())
        os.replace(tmp,dst)
    finally: tmp.unlink(missing_ok=True)
def owned(root,key):
    p=root
    for part in key.split('/'):
        p=p/part
        if p.is_symlink():raise ValueError(f'Отказ: путь содержит ссылку: {key}')
    if not p.resolve().is_relative_to(root):raise ValueError(f'Отказ: путь вне профиля: {key}')
    return p
def manifest(x,partial=False):
    if not isinstance(x,dict) or any(k not in FILES or not isinstance(v,str) or not re.fullmatch('[0-9a-f]{64}',v) for k,v in x.items()):raise ValueError('Некорректный манифест')
    if not partial and set(x)!=set(NEW_FILES):raise ValueError('Манифест 047 должен содержать ровно три новых компонента')
    return x
def get_json(p,default=None):
    if status(p) is None:return default
    return json.loads(p.read_text(encoding='utf-8'))
def choose(explicit):
    if explicit: return P(explicit).expanduser().resolve(strict=True)
    bases=[HOME/'Minecraft', HOME/'.minecraft']
    if os.getenv('APPDATA'):bases.insert(0,P(os.environ['APPDATA'])/'.minecraft')
    choices=[]
    for b in bases:
        for p in (b/'home'/'Forge 1.20.1',b):
            if (p/TACZ).is_file() and (p/RC2).is_file() and p.resolve() not in choices:choices.append(p.resolve())
    if len(choices)==1:return choices[0]
    raise ValueError('Не найден единственный профиль 1.3 RC2. Укажи --profile "путь".')
def publish_rollback(dir,prev):
    backup=owned(dir,'journal-backup');last=owned(dir,'last-backup')
    hist=owned(dir,'last.json');tmp=owned(dir,'pending-backup')
    for k,h in prev.items():
        if status(owned(backup,k))!=h:raise ValueError('Резервная копия неполная: '+k)
    if tmp.exists():shutil.rmtree(tmp)
    shutil.copytree(backup,tmp)
    if last.exists():shutil.rmtree(last)
    os.replace(tmp,last)
    write_atomic(hist,body=prev)
def recover(root,dir,statefile,journal):
    j=get_json(journal)
    if j is None:return False
    prev=manifest(j['before'],True); after=manifest(j['after'],True)
    # If all file changes and the committed state survived, only cleanup is needed.
    actual={p:status(owned(root,p)) for p in set(prev)|set(after)}
    current=get_json(statefile,{})
    if current==after and all(actual[p]==after.get(p) for p in actual):
        publish_rollback(dir,prev);journal.unlink();return True
    if any(v not in (prev.get(p),after.get(p)) for p,v in actual.items()):raise ValueError('Восстановление остановлено: найден файл, изменённый после установки.')
    backup=owned(dir,'journal-backup')
    for k,h in prev.items():
        if status(owned(backup,k))!=h:raise ValueError('Резервная копия неполная: '+k)
    for k in sorted(actual):
        target=owned(root,k)
        if k in prev:
            target.parent.mkdir(parents=True,exist_ok=True);write_atomic(target,src=owned(backup,k))
        elif k in after:target.unlink(missing_ok=True)
    write_atomic(statefile,body=prev)
    journal.unlink()
    return True
def transact(root,dir,statefile,journal,prev,after,provider):
    for k in sorted(set(prev)|set(after)):
        if status(owned(root,k))!=prev.get(k):
            raise ValueError('Не трогаю изменённый или не принадлежащий аддону файл: '+k)
    backup=owned(dir,'journal-backup')
    if backup.exists():shutil.rmtree(backup)
    backup.mkdir()
    for k in prev:
        d=owned(backup,k);d.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(owned(root,k),d)
    write_atomic(journal,body={'before':prev,'after':after})
    try:
        for k in sorted(set(prev)|set(after)):
            p=owned(root,k)
            if k in after:
                source=owned(provider,k)
                if status(source)!=after[k]:raise ValueError('SHA-256 не совпал: '+k)
                p.parent.mkdir(parents=True,exist_ok=True);write_atomic(p,src=source)
            else:p.unlink(missing_ok=True)
        write_atomic(statefile,body=after)
        publish_rollback(dir,prev)
        journal.unlink()
    except BaseException:
        recover(root,dir,statefile,journal)
        raise
def main():
    p=argparse.ArgumentParser(description='Установка только Kordon Precision; игру/сервер предварительно остановить.')
    p.add_argument('--profile')
    g=p.add_mutually_exclusive_group()
    g.add_argument('--apply',action='store_true');g.add_argument('--rollback',action='store_true')
    a=p.parse_args()
    root=choose(a.profile)
    for key,h in PINNED.items():
        if status(owned(root,key))!=h:raise ValueError(f'Нужен проверенный Северный кордон 1.3 RC2: не совпал {P(key).name}')
    saves=owned(root,'.kordon-precision')
    state=owned(saves,'installed.json')
    journal=owned(saves,'transaction.json')
    prev=manifest(get_json(state,{}),True)
    needed=manifest(get_json(HERE/'manifest.json')) if not a.rollback else {}
    if not a.apply and not a.rollback:
        for k,h in needed.items():
            if status(owned(HERE/'payload',k))!=h:raise ValueError('SHA-256 пакета не совпадает: '+k)
            if status(owned(root,k)) not in (None,prev.get(k)):raise ValueError('Файл уже существует и не принадлежит установщику: '+k)
        if journal.exists():print('Есть прерванная установка. --apply автоматически восстановит её.')
        print(f'Проверен профиль: {root}. Записей: {len(needed)}. Файлы не изменены.')
        return
    saves.mkdir(exist_ok=True)
    lock=owned(saves,'operation.lock')
    # Kernel lock is released even after a crash; a lock file name is not ownership.
    with open(lock,'a+b') as f:
        if f.tell()==0:f.write(b'.');f.flush()
        f.seek(0)
        if os.name=='nt':
            import msvcrt;msvcrt.locking(f.fileno(),msvcrt.LK_NBLCK,1)
        else:
            import fcntl;fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
        if recover(root,saves,state,journal):print('Прерванная операция проверена/восстановлена.')
        prev=manifest(get_json(state,{}),True)
        provider=(HERE/'payload').resolve()
        if a.rollback:
            prevcopy=get_json(owned(saves,'last.json'))
            if prevcopy is None:raise ValueError('Нет предыдущего состояния для отката.')
            needed=manifest(prevcopy,True);provider=owned(saves,'last-backup')
        for k,h in needed.items():
            if status(owned(provider,k))!=h:raise ValueError('SHA-256 источника не совпадает: '+k)
        if prev==needed and all(status(owned(root,k))==h for k,h in prev.items()):
            print('Ничего менять не нужно. SHA-256 совпадают.');return
        transact(root,saves,state,journal,prev,needed,provider)
        print('Откат выполнен.' if a.rollback else 'Kordon Precision 047 установлен. Настройки и миры не изменены.')
if __name__=='__main__':
    try:main()
    except (OSError,ValueError,KeyError,TypeError) as e:print('Ошибка:',e,file=sys.stderr);sys.exit(1)
