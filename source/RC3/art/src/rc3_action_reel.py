"""Studio first-person reel: actual TaCZ rigid geometry and exported native Minecraft skin vertices.
No live client/screenshots or emulation of bullet behavior. The only audio inputs are RC3 Foley recordings.
"""
from stage047 import *
from rc2_plates import skins
from rc3_fast import arrays, frame
from PIL import Image,ImageDraw,ImageOps
import subprocess,wave,hashlib,collections,multiprocessing as mp
from pathlib import Path
import os,sys
W,H=1000,480;FPS=24;N=338
SEGS=[(0,21,'needle','draw','ДОСТАВАНИЕ'),(21,24,'needle','static_idle','ВЕС И ПЕРЕХВАТ'),(24,168,'needle','inspect_standard','ОСМОТР МАРКИРОВОК'),(168,236,'needle','reload_tactical','СМЕНА МАГАЗИНА'),(236,252,'needle','mode_needle_to_echo','ВЫХОД ДАТЧИКА'),(252,267,'echo','static_idle','ЭХО · ВЕРХНИЙ МОДУЛЬ'),(267,299,'echo','mode_echo_to_eclipse','УКЛАДКА ДАТЧИКА'),(299,312,'eclipse','bipod_deploy','РАСКРЫТИЕ ОПОРЫ'),(312,338,'eclipse','static_idle','ЗАТМЕНИЕ · ПОЛНАЯ ПОЗА')]
DATA={}
def load_data(path):
 DATA.clear()
 for r in json.loads(Path(path).read_text())['samples']:
  if 'native_skins' in r:DATA.setdefault(r['clip'],[]).append(r)
def rr(clip,tm):return min(DATA.get(clip,DATA['static_idle']),key=lambda x:abs(x['time']-tm))
@lru_cache
def backgrounds():
 a=bg((625,351));b=Image.new('RGB',(347,351),(190,197,193));return a,b
def picture(i):
 st,en,mode,cl,title=next(x for x in SEGS if x[0]<=i<x[1]);tm=min(AN[cl]['animation_length'],(i-st)/FPS);supp=(i>=312)
 mesh=rig(mode,'object',cl,tm,arms=False,supported=supp);skin=skins(rr(cl,tm),False);fs=mesh+skin;eye,look=first('native')
 ar=arrays(fs);geom=frame(ar,(625,351),look-eye,eye,351/(2*np.tan(np.deg2rad(76)*.5)),True);large=backgrounds()[0].copy();large.paste(geom,mask=geom)
 # Secondary camera shows the actual outer movement and contact that the FP rig may hide.
 if cl.startswith('mode_') or mode=='echo':center=p3(596,135,-8);span=31;view=(-.73,.45,-.47)
 elif cl=='bipod_deploy' or mode=='eclipse':center=p3(812,319,0);span=26;view=(.43,-.09,.88)
 elif cl.startswith('reload'):center=p3(530,330,0);span=57;view=(-.9,.19,.32)
 else:center=p3(494,265,0);span=68;view=(.82,.20,-.42)
 root=sample(cl,tm).get('root',{});rot=rotation(root.get('rotation',[0,0,0]));pivot=p3(410,275,0);center=pivot+root.get('position',np.zeros(3))+rot@(center-pivot);view=rot@view
 r=frame(ar,(347,351),view,center,347/span,False);small=backgrounds()[1].copy();small.paste(r,mask=r)
 out=Image.new('RGB',(W,H),(225,225,213));dr=ImageDraw.Draw(out);dr.text((12,9),'НИИ МЕРИДИАН  /  ПОЛЯРИС 047',font=ff(17,True),fill=(46,54,53));dr.text((W-206,12),'РЕВИЗИЯ  03     /     24 FPS',font=ff(12,True),fill=(69,81,77))
 out.paste(large,(11,54));out.paste(small,(643,54));dr.text((14,36),'ПЕРВОЕ ЛИЦО  /  КАМЕРА ИЗ ИГРОВОЙ МОДЕЛИ',font=ff(10,True),fill=(68,81,78));dr.text((648,36),'ВНЕШНИЙ РАКУРС  /  ТА ЖЕ ПОЗА',font=ff(10,True),fill=(68,81,78))
 dr.text((15,415),title,font=ff(20,True),fill=(45,58,55));dr.text((862,419),f'{i/FPS:05.2f}  /  14.08',font=ff(13,True),fill=(65,77,75));dr.rectangle((15,450,984,453),fill=(194,199,191));dr.rectangle((15,450,15+int(969*i/(N-1)),453),fill=(145,105,52));dr.text((15,460),'Студийная запись геометрии и штатных рук Minecraft. Не захват игрового клиента. Только записанный шумовой материал, без голоса.',font=ff(11),fill=(64,74,70))
 return np.asarray(out).tobytes()
def components():
 src=Path(os.environ.get('KORDON_RECORDED_OGG',ROOT.parent.parent/'rc3-audio/pack/assets/kordon_precision/tacz_sounds/polaris'));assert src.is_dir();R=44100;mix=np.zeros(round(N/FPS*R));ev=[];files={}
 for st,en,mode,cl,title in SEGS:
  for tt,eff in AN[cl].get('sound_effects',{}).items():
   t=st/FPS+float(tt);n=eff['effect'].split('/')[-1];assert n not in ('archive','archive_signal');fp=src/(n+'.ogg');files[n]=hashlib.sha256(fp.read_bytes()).hexdigest();raw=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-i',str(fp),'-f','f32le','-ar',str(R),'-ac','1','-']);d=np.frombuffer(raw,'<f4');i=round(R*t);L=min(len(d),len(mix)-i)
   if L>0:mix[i:i+L]+=.71*d[:L];ev.append([round(t,4),n])
 peak=max(.60,float(abs(mix).max()));mix=(np.clip(.76/peak*mix,-.999,.999)*32767).astype('<i2')
 with wave.open(str(ROOT/'work/rc3-foley.wav'),'wb')as f:f.setparams((1,2,R,len(mix),'NONE','not compressed'));f.writeframes(mix.tobytes())
 (ROOT/'tests/RC3-video-events.json').write_text(json.dumps({'frames':N,'fps':FPS,'scope':'studio native game meshes, not in-game footage','segments':SEGS,'audio_events':ev,'source_sha256':files,'voice':False},ensure_ascii=False,indent=2))
def main():
 load_data(ROOT/'work/native-poses-rc3.json')
 if '--sample' in sys.argv:
  frames=(13,68,114,188,246,287);sheet=Image.new('RGB',(1000,3*240),(220,223,215))
  for j,i in enumerate(frames):im=Image.frombytes('RGB',(W,H),picture(i));im=im.resize((500,240),Image.Resampling.LANCZOS);sheet.paste(im,(j%2*500,j//2*240))
  sheet.save(PRE/'J-02-first-person-native-poses.jpg',quality=94);return
 components();cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i',str(ROOT/'work/rc3-foley.wav'),'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','18','-threads','2','-pix_fmt','yuv420p','-c:a','aac','-b:a','112k','-movflags','+faststart','-shortest',str(ROOT/'work/rc3-confirmed-final-action.mp4')]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE);outdir=ROOT/'work/rc3-confirmed-final-frames';outdir.mkdir(exist_ok=True)
 with mp.get_context('fork').Pool(2)as pool:
  for i,pixels in enumerate(pool.imap(picture,range(N),chunksize=2)):
   proc.stdin.write(pixels)
   if i in (12,39,73,116,161,184,218,246,284,303,327):Image.frombytes('RGB',(W,H),pixels).save(outdir/(str(i)+'.png'))
 proc.stdin.close();assert proc.wait()==0;os.replace(ROOT/'work/rc3-confirmed-final-action.mp4',PRE/'Polaris-047-RC3-Action.mp4')
if __name__=='__main__':main()
