from art import *
from zipfile import ZIP_DEFLATED
def wt(fn,di):
 with ZipFile(fn,'w',compression=ZIP_DEFLATED,compresslevel=8)as z:
  for n,v in sorted(di.items()):z.writestr(n,v)
H=lambda b:hashlib.sha256(b).hexdigest()
def main():
 data=(W/'gallery-data.json').read_text();html=(P/'src/view.template.html').read_text();(REL/'Polaris-Art6-Atlas.html').write_text(html.replace('__DATA__',data))
 overrides={f.relative_to(OUT).as_posix():f.read_bytes()for f in OUT.rglob('*')if f.is_file()};assert len(overrides)==19 and set(overrides)<set(g.namelist());ch=set(overrides)
 diff=[n for n in ch if H(overrides[n])!=H(g.read(n))];assert len(diff)==19
 wt(W/'graphics.zip',overrides);patch=(W/'graphics.zip').read_bytes();entries={n:H(overrides.get(n,g.read(n)))for n in g.namelist()}
 manifest={'from':H(pack),'patch_sha256':H(patch),'changes':sorted(ch),'art6_entries':entries}
 sh=b'#!/bin/sh\nset -eu\ncd -- "$(dirname -- "$0")"\nexec python3 ./apply.py "$@"\n';cmd='@echo off\r\ncd /d "%~dp0"\r\nwhere py >nul 2>nul\r\nif errorlevel 1 goto pythonfallback\r\npy -3 apply.py %*\r\ngoto end\r\n:pythonfallback\r\npython apply.py %*\r\n:end\r\nif errorlevel 1 pause\r\n'
 read='''# Art6 · косметический патч для клиента Art5
Сначала закройте игру. Распакуйте архив целиком. Требуется Python 3.8 или новее; права администратора не нужны. Применяется ТОЛЬКО к опубликованному клиентскому пакету Art5. Не ставьте на основной сервер.
Fedora: в каталоге распакованного архива выполните
    sh ./INSTALL.sh --profile "$HOME/Minecraft/home/Forge 1.20.1"
Windows: в PowerShell из распакованного каталога
    .\\INSTALL.cmd --profile "D:\\Minecraft\\Мой профиль"
Укажите реальный каталог профиля, где находится tacz/Kordon-Precision.zip. Для проверки добавьте --check, для отката --rollback. Игра должна быть закрыта также при откате. Скрипт проверяет исходную версию и содержимое всех записей итогового архива. Резервная копия: tacz/.polaris-art6/Kordon-Precision.Art5.bak.
Не трогает сервер, параметры прицеливания, урон, игровой интерфейс Java, остальное оружие, options.txt и другие паки. Изменение рисунка происходит на поверхности уже имеющейся модели. Без дополнительных модов и графических библиотек. При штатном сетевом правиле, требующем полного совпадения хеша пакета, сначала согласуйте косметическую версию с владельцем сервера; мультиплеер не проверен.
'''
 wt(REL/'Kordon-Precision-Art6-Client-Patch.zip',{'graphics.zip':patch,'patch.json':compact(manifest),'apply.py':(P/'src/apply.py').read_bytes(),'INSTALL.sh':sh,'INSTALL.cmd':cmd.encode(),'README-RU.md':read.encode()})
 orig={n:g.read(n) for n in g.namelist() if n in ch};sources={'README-RU.md':('Художественные исходники Art6: masters/*.svg, 4 редактируемых модели Blockbench, новые нативные ресурсы в assets/. Изменения не затрагивают код игры. В tooling/ помещены авторские скрипты как документ производственного процесса; полная база Art5, фоновая сцена и зависимости рендера не включены. Для редактирования текстур и моделей они не нужны.\n').encode()}
 sources.update(overrides);sources.update({str(f.relative_to(SRC)):f.read_bytes()for f in SRC.rglob('*')if f.is_file()});sources.update({'tooling/'+f.name:f.read_bytes()for f in [P/'src/art.py',P/'src/gallery.py',P/'src/view.template.html',P/'src/package.py']})
 wt(REL/'Polaris-Art6-Art-Source.zip',sources)
 print(len(entries),'entries, unmodified',len(entries)-19, 'client patch', (REL/'Kordon-Precision-Art6-Client-Patch.zip').stat().st_size)
if __name__=='__main__':main()
