"""Like-for-like RC2/RC3 gallery of actual textured surfaces, not game screenshots."""
from pathlib import Path
import sys,subprocess,argparse,os
D=Path(__file__).resolve().parents[1];p=argparse.ArgumentParser();p.add_argument('--one',choices=['RC2','RC3']);p.add_argument('--art',type=Path,default=D);k=p.parse_args();sys.path.insert(0,str(k.art/'src'))
from stage047 import rig,p3,ff,render
from PIL import Image,ImageDraw
scenes=[('needle','mode_needle_to_echo',.26,'Выход датчика · 0,26 с',(-.7,.5,-.50),p3(598,119,-13),16.6),('echo','mode_echo_to_eclipse',.68,'Укладка датчика · 0,68 с',(-.8,.41,-.39),p3(603,122,-16),17.6),('eclipse','bipod_deploy',.24,'Раскрытие опоры · 0,24 с',(.37,.05,.93),p3(813,348,0),22.0),('eclipse','bipod_retract',.30,'Складывание опоры · 0,30 с',(-.41,-.12,-.91),p3(818,336,0),22.0)]
W,H=520,208;shade=(208,212,208)
if k.one:
 sheet=Image.new('RGB',(2*W,2*H),shade);dd=ImageDraw.Draw(sheet)
 for i,(mode,clip,t,title,view,cen,sp)in enumerate(scenes):
  mesh=rig(mode,'object',clip,t,False,supported=False);im=render(mesh,view,(W-8,H-26),center=cen,span=sp,ss=2,shadow=False);x=i%2*W;y=i//2*H;sheet.paste(im,(x+3,y+23),im);dd.text((x+10,y+4),title,font=ff(14,True),fill=(56,67,66))
 sheet.save(D/'work'/('J-exterior-'+k.one+'.png'));quit()
for tag,q in [('RC2',D.parent.parent/'revis-rc2/art'),('RC3',D)]:subprocess.run([sys.executable,str(Path(__file__).resolve()),'--one',tag,'--art',str(q)],check=True)
o=Image.new('RGB',(2*W,4*H+125),(232,231,218));dd=ImageDraw.Draw(o)
for ix,tag in enumerate(['RC2','RC3']):
 yy=ix*(2*H+44);dd.text((19,yy+11),tag+'  /  '+('ДО — внутренняя парковка, совпадающие опоры' if ix==0 else 'ПОСЛЕ — наружная укладка, разнесённые траектории'),font=ff(18,True),fill=(44,54,55));o.paste(Image.open(D/'work'/('J-exterior-'+tag+'.png')),(0,yy+42))
dd.text((18,4*H+99),'Те же камеры, фазы и масштабы. Студийная выборка поверхности игрового меша; не скриншот Minecraft.',font=ff(13),fill=(64,76,72));o.save(D/'previews/J-01-before-after-exterior.jpg',quality=94)
