from art import *
import sys
H=lambda b:hashlib.sha256(b).hexdigest()
meta7=packdata()[1];old7=packdata()[0];d,b,a=textures()
atlas_set=meta7['art6_entries']|{k:H(v) for k,v in old7.items()}
wt(W/'graphics.zip',d); g=(W/'graphics.zip').read_bytes()
meta={'art7_entries':atlas_set,'patch_sha256':H(g)}
# Keep prior installer logic isolated; replace the base, update its allowlist and rollback destination.
installer=(A7/'src/apply7.py').read_text().replace('Art7','Art8').replace('art7','art8').replace('Art6','Art7').replace('art6','art7').replace('Штиль','Меридиан')
installer=installer.replace("if len(patch)!=5 or any(not n.startswith('assets/kordon_precision/textures/attachment/uv/horizon24') or not n.endswith('.png')for n in patch):", "if set(patch)!={'assets/kordon_precision/textures/attachment/uv/horizon24'+s+'.png' for s in ('','_dark','_rust','_solar','_white')}:")
installer=installer.replace("m6=meta['art7_entries'];m7={**m6,**patch}", "m6=meta['art7_entries'];m7={**m6,**patch}")
(src/'apply8.py').write_text(installer)
note='''# Art8 / Меридиан · косметический патч для установленного Art7 («Штиль»)
Три игровых художественных текстуры: классическое перекрестие с маленькой центральной меткой. «Игла» бело-голубая; «Эхо» янтарная с двумя маленькими декоративными штрихами сбоку; «Затмение» тёмно-янтарная с тонкой окружностью. Поддержаны все пять оформлений. Никаких новых игровых механик: HUD, его активные индикаторы, камера, параметры прицеливания, звук и граница оптической области остаются штатными. Элементы рисованы в условных пикселях, не несут баллистической информации. Пять текстур, ни одного JAR.
Требуется уже установленный комплект Art7 «Штиль». Патч не является полной сборкой. Пак с иным составом, включая Art6 и вручную изменённый Art7, отклоняется без записи.
Закройте Minecraft, распакуйте этот архив. Используйте Python 3.8+; сеть и права администратора не нужны.
Linux, из каталога распаковки: sh ./INSTALL.sh --profile "$HOME/Minecraft/home/Forge 1.20.1"
Windows, из каталога распаковки: .\\INSTALL.cmd --profile "D:\\Minecraft\\Имя профиля"
Для проверки добавьте --check. Для возврата именно вашего Art7 добавьте --rollback. Бэкап: tacz/.polaris-art8/Kordon-Precision.Art7.bak. Перезапись отличающейся резервной копии запрещена. Другие архивы пака, соседние моды, привязки клавиш и настройки не изменяются.
Не устанавливался на действующий сервер. Проверки установщика выполнялись на копии реального по составу пакета; игру не запускали. Серверная политика совпадения паков не проверялась.
'''
(src/'README-RU.md').write_text(note)
sh=b'#!/bin/sh\nset -eu\ncd -- "$(dirname -- "$0")"\nexec python3 ./apply8.py "$@"\n'
cmd=b'@echo off\r\nsetlocal\r\ncd /d "%~dp0" || exit /b 1\r\nwhere py >nul 2>nul\r\nif errorlevel 1 goto fallback\r\npy -3 apply8.py %*\r\nexit /b %ERRORLEVEL%\r\n:fallback\r\npython apply8.py %*\r\nexit /b %ERRORLEVEL%\r\n'
patch={'graphics.zip':g,'manifest.json':json.dumps(meta,separators=(',',':')).encode(),'README-RU.md':note.encode(),'apply8.py':installer.encode(),'INSTALL.sh':sh,'INSTALL.cmd':cmd}
wt(R/'Kordon-Precision-Art8-Client-Patch.zip',patch)
# Standalone offline gallery: renders the actual masks from both revisions, no external resources.
bs=backgrounds(); en=lambda w:base64.b64encode(w).decode()
scenes=[[[en(encode(shot(rr[m],m,bs[j],520),'WEBP',quality=94,method=4)) for j in range(2)]for m in range(3)] for rr in (b,a)]
masks=[[en(png(q))for q in rr]for rr in (b,a)]
h=(src/'gallery.html').read_text().replace('__DATA__',json.dumps({'scenes':scenes,'masks':masks},separators=(',',':')))
(R/'Polaris-Art8-Glass.html').write_text(h)
# Source backup for exactly what ships, plus portable step to re-render using just provided SVG and art8 textures.
redraw='''"""Rebuild cosmetic 160x160 RGBA decals locally. Usage: python render_assets.py. Needs Pillow and Inkscape on PATH."""
from pathlib import Path
from PIL import Image,ImageFilter
import subprocess,tempfile
P=Path(__file__).resolve().parent
for sp in sorted((P/'masters').glob('*.svg')):
 with tempfile.TemporaryDirectory()as t:
  out=Path(t)/'big.png'
  subprocess.run(['inkscape',str(sp),'--export-filename='+str(out),'--export-width=960','--export-height=960'],check=True)
  top=Image.open(out).convert('RGBA');pad=top.getchannel('A').filter(ImageFilter.MaxFilter(9)).point(lambda p: round(p*.83))
  shade=Image.new('RGBA',top.size,(22,30,34,0));shade.putalpha(pad);shade.alpha_composite(top)
  shade.resize((160,160),Image.Resampling.LANCZOS).save(sp.with_suffix('.png'),optimize=True)
'''
wt(R/'Polaris-Art8-Design-Source.zip',{'README-RU.md':(note+'\nИсходники: masters/*.svg и *.png; render_assets.py повторяет растеризацию. В assets/ — пять поставляемых атласов. history-build/ — сборочные сценарии конкретного проекта, которым для воспроизведения всего пакета нужны предыдущие локальные редакции Art5/6/7 и материалы мастерской. Изображения исходного референса не входят в патч и архив исходников.\n').encode(),'render_assets.py':redraw.encode(),**{'masters/'+x.name:x.read_bytes()for x in S.glob('*')if x.is_file()},**d,'history-build/art.py':(src/'art.py').read_bytes(),'history-build/release.py':(src/'release.py').read_bytes(),'history-build/gallery.html':(src/'gallery.html').read_bytes(),'history-build/apply8.py':installer.encode(),'history-build/check.py':(src/'check.py').read_bytes()})
print('Prepared Art8.')
