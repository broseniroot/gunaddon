"""Matching camera and instants, both versions use their own actual TaCZ/vanilla CPU capture."""
from pathlib import Path
import sys,argparse,subprocess
D=Path(__file__).resolve().parents[1];a=argparse.ArgumentParser();a.add_argument('--side');a.add_argument('--source',type=Path);k=a.parse_args();p=k.source or D;sys.path.insert(0,str(p/'src'));from rc2_plates import skins
from stage047 import *
from PIL import Image,ImageDraw
cw,ch=512,260;cases=[('needle','draw',.32,'Выход в кадр'),('needle','inspect_standard',1.90,'Осмотр · номер 047'),('needle','reload_tactical',1.50,'Смена магазина'),('echo','mode_echo_to_eclipse',.63,'Укладка оптического модуля')]
if k.side:
 idx=0 if k.side=='RC2' else 1;rows=json.loads((D/'work'/('native-poses-rc2-before.json' if not idx else 'native-poses-rc3.json')).read_text())['samples'];out=Image.new('RGB',(cw,4*ch),(223,226,214));dr=ImageDraw.Draw(out);cam,target=first('native')
 for i,(m,n,t,title) in enumerate(cases):
  r=min([q for q in rows if q['clip']==n],key=lambda q:abs(q['time']-t));f=rig(m,'object',n,t,False,supported=False)+skins(r,False);im=perspective(f,cam,target,(cw-4,ch-27),76);bk=bg(im.size);bk.paste(im,mask=im);yy=i*ch;out.paste(bk,(2,yy+23));dr.text((7,yy+4),title+f' · {t:.2f} с',font=ff(14,True),fill=(43,55,53))
 out.save(D/'work'/('J-gestures-'+k.side+'.png'));quit()
for t,q in [('RC2',D.parent.parent/'revis-rc2/art'),('RC3',D)]:subprocess.run([sys.executable,str(Path(__file__).resolve()),'--side',t,'--source',str(q)],check=True)
o=Image.new('RGB',(2*cw,4*ch+75),(227,227,215));dr=ImageDraw.Draw(o)
for i,t in enumerate(('RC2','RC3')):dr.text((i*cw+12,11),t+(' / ДО' if i==0 else ' / ПОСЛЕ'),font=ff(19,True),fill=(44,59,54));o.paste(Image.open(D/'work'/('J-gestures-'+t+'.png')),(i*cw,38))
dr.text((12,4*ch+52),'Одинаковые камеры, FOV и момент действия. Реальные меши рук Minecraft; собственный материал. Не игровой видеозахват.',font=ff(12),fill=(57,70,68));o.save(D/'previews/J-03-before-after-first-person.jpg',quality=95)
