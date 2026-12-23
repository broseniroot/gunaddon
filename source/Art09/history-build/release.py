from art import *
import sys
H=lambda b:hashlib.sha256(b).hexdigest()
meta8=packdata()[1];old8=packdata()[0];d,b,a=textures()
atlas_set=meta8['art7_entries']|{k:H(v) for k,v in old8.items()}
wt(W/'graphics.zip',d); g=(W/'graphics.zip').read_bytes()
meta={'art8_entries':atlas_set,'patch_sha256':H(g)}
# Same limited operation as previous revisions, with its own Art8 backup slot.
installer=(A8/'src/apply8.py').read_text().replace('Art8','Art9').replace('art8','art9').replace('Art7','Art8').replace('art7','art8').replace('Меридиан','Полярное стекло')
(src/'apply9.py').write_text(installer)
note='''# Art9 / Полярное стекло · косметический патч штатного Art8
Три оригинальных декоративных сетки: тонкая светлая нить с небольшим тёплым бликом в центре и штрихами, похожими на вкрапления на стекле. «Игла» холодная; «Эхо» теплее, с парной меткой; «Затмение» имеет тёмно-янтарный оттенок, прерванный узкий ободок в центре и отдельную периферийную печать. Никаких дистанционных цифр или калиброванных шкал; механика, HUD, его действующие показания и параметры камеры не менялись.
В комплект входят только пять PNG для пяти оформлений плюс локальный установщик. Плотность пяти атласов увеличена с 512² до 1024², области сетки с 160² до 320², чтобы мелкие декоративные знаки оставались различимыми. В остальных частях пиксели прежнего атласа буквально повторены 2×2. Если одновременно держать все пять атласов в виде RGBA8, добавка базовых уровней 15 МиБ, без учёта mip-уровней. Это оценка по размеру, не замер FPS/VRAM на игровом клиенте.
Закройте Minecraft; требуется чистый Art8, Python 3.8+ и локальная установка 1.20.1. Распакуйте этот ZIP целиком. Из папки распаковки:
Fedora: sh ./INSTALL.sh --profile "$HOME/Minecraft/home/Forge 1.20.1"
Windows: .\\INSTALL.cmd --profile "D:\\Minecraft\\Ваш профиль"
Для проверки: --check. Для возврата вашего Art8: --rollback. Бэкап создаётся в tacz/.polaris-art9/Kordon-Precision.Art8.bak. Прав администратора и подключения к сети не нужно. Не для произвольного Art7/Art6/изменённых сборок. Никакие другие паки, настройки Minecraft и файлы на сервере не затрагиваются.
Проверено на отдельной копии состава пака, без запуска Minecraft. Игровая отрисовка, клиентская совместимость с сервером, Windows и FPS на Vega 8 не проверялись. Пейзаж и виньетка в галерее служат художественному сравнению и не устанавливаются.
'''
(src/'README-RU.md').write_text(note)
sh=b'#!/bin/sh\nset -eu\ncd -- "$(dirname -- "$0")"\nexec python3 ./apply9.py "$@"\n'
cmd=b'@echo off\r\nsetlocal\r\ncd /d "%~dp0" || exit /b 1\r\nwhere py >nul 2>nul\r\nif errorlevel 1 goto fallback\r\npy -3 apply9.py %*\r\nexit /b %ERRORLEVEL%\r\n:fallback\r\npython apply9.py %*\r\nexit /b %ERRORLEVEL%\r\n'
patch={'graphics.zip':g,'manifest.json':json.dumps(meta,separators=(',',':')).encode(),'README-RU.md':note.encode(),'apply9.py':installer.encode(),'INSTALL.sh':sh,'INSTALL.cmd':cmd}
wt(R/'Kordon-Precision-Art9-Client-Patch.zip',patch)
# Standalone offline gallery: renders the actual masks from both revisions, no external resources.
bs=backgrounds(); en=lambda w:base64.b64encode(w).decode()
scenes=[[[en(encode(shot(rr[m],m,bs[j],520),'WEBP',quality=94,method=4)) for j in range(2)]for m in range(3)] for rr in (b,a)]
masks=[[en(png(q))for q in rr]for rr in (b,a)]
h=(src/'gallery.html').read_text().replace('__DATA__',json.dumps({'scenes':scenes,'masks':masks},separators=(',',':')))
(R/'Polaris-Art9-Glass.html').write_text(h)
# Source backup for exactly what ships, plus portable step to re-render using just provided SVG and art8 textures.
redraw='''"""Rebuild cosmetic 320x320 RGBA decals locally. Usage: python render_assets.py. Needs Pillow and Inkscape on PATH."""
from pathlib import Path
from PIL import Image,ImageFilter
import subprocess,tempfile
P=Path(__file__).resolve().parent
for sp in sorted((P/'masters').glob('*.svg')):
 with tempfile.TemporaryDirectory()as t:
  out=Path(t)/'big.png'
  subprocess.run(['inkscape',str(sp),'--export-filename='+str(out),'--export-width=1280','--export-height=1280'],check=True)
  top=Image.open(out).convert('RGBA');pad=top.getchannel('A').filter(ImageFilter.MaxFilter(3)).point(lambda p: round(p*.48))
  shade=Image.new('RGBA',top.size,(13,22,31,0));shade.putalpha(pad);shade.alpha_composite(top)
  shade.resize((320,320),Image.Resampling.LANCZOS).save(sp.with_suffix('.png'),optimize=True)
'''
wt(R/'Polaris-Art9-Design-Source.zip',{'README-RU.md':(note+'\nИсходники: masters/*.svg и *.png; render_assets.py повторяет растеризацию. В assets/ — пять поставляемых атласов. history-build/ — сборочные сценарии конкретного проекта, которым для воспроизведения всего пакета нужны предыдущие локальные редакции Art5/6/7/8 и материалы мастерской. Изображения исходного референса не входят в патч и архив исходников.\n').encode(),'render_assets.py':redraw.encode(),**{'masters/'+x.name:x.read_bytes()for x in S.glob('*')if x.is_file()},**d,'history-build/scenery.py':(src/'scenery.py').read_bytes(),'history-build/art.py':(src/'art.py').read_bytes(),'history-build/release.py':(src/'release.py').read_bytes(),'history-build/gallery.html':(src/'gallery.html').read_bytes(),'history-build/apply9.py':installer.encode(),'history-build/check.py':(src/'check.py').read_bytes()})
print('Prepared Art9.')
