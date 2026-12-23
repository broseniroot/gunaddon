"""Studio art reel of actual model surfaces, six native transform tracks and original supplied audio.
Does not show or simulate gameplay, ballistics, FPS or live environment."""
from stage047 import *
import subprocess,os,wave
from PIL import ImageEnhance
from scipy.signal import resample_poly
from math import gcd
ROOT_VIDEO=ROOT/'work';fps=20;W,H=960,480;N=196
sections=[(0,1.45,'needle','idle','01 / ИГЛА'),(1.45,2.10,'needle','mode_needle_to_echo','01 → 02 / ТРАНСФОРМАЦИЯ'),(2.10,3.65,'echo','idle','02 / ЭХО'),(3.65,4.95,'echo','mode_echo_to_eclipse','02 → 03 / ТРАНСФОРМАЦИЯ'),(4.95,5.46,'eclipse','bipod_deploy','03 / ОПОРА'),(5.46,7.08,'eclipse','idle','03 / ЗАТМЕНИЕ'),(7.08,7.55,'eclipse','bipod_retract','03 / СНЯТИЕ С ОПОРЫ'),(7.55,8.85,'eclipse','mode_eclipse_to_needle','03 → 01 / ЗАВЕРШЕНИЕ ЦИКЛА'),(8.85,9.80,'needle','idle','01 / ИГЛА')]
def reel():
 pipe=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','pipe:0','-an','-vcodec','libx264','-preset','veryfast','-crf','19','-threads','2','-pix_fmt','yuv420p',str(ROOT_VIDEO/'motion-silent.mp4')],stdin=subprocess.PIPE)
 sheet=[];xx,yy=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H));rgb=np.clip((1-.32*(xx**2+yy**2))[:,:,None]*np.array([57,66,70])[None,None,:]+np.array([126,130,123])[None,None,:],0,255).astype('uint8');back=Image.fromarray(rgb)
 for ix in range(N):
  t=ix/fps;pos=next(p for p in sections if p[0]<=t<p[1]);st,en,mode,clip,title=pos
  # No false shot/sync events; this is a paced demonstration of the exterior panels and shaders-free livery.
  fs=rig(mode,'object',clip,min(AN[clip]['animation_length'],t-st),False,supported=(5.46<=t<7.08));dangle=.22+.34*(.5+.5*np.sin(t*.62));v=(1,.14+.10*np.sin(t*.41),-dangle);span=69-.78*np.sin(t*.62)
  model=render(fs,v,(W,370),center=p3(624,221,0),span=span,shadow=False);bgc=back.copy();bgc.paste(model,(0,62),model);d=ImageDraw.Draw(bgc)
  d.text((30,18),'НИИ  М Е Р И Д И А Н    /    ПОЛЯРИС',font=ff(18,True),fill=(40,47,48));d.text((W-178,23),'ОПЫТНАЯ СЕРИЯ 047',font=ff(11,True),fill=(62,68,66))
  d.line((30,46,W-30,46),fill=(128,134,129),width=1)
  d.text((30,411),title,font=ff(19,True),fill=(42,48,47));d.text((30,444),'АВТОРСКИЙ 3D-РИГ И ЗАПИСАННОЕ ФОЛИ • СТУДИЙНЫЙ ПРОСМОТР, НЕ ИГРОВАЯ ЗАПИСЬ',font=ff(10,True),fill=(63,68,66));d.text((W-104,441),f'{t:05.2f} / 09.80',font=ff(10),fill=(60,65,64));pipe.stdin.write(np.asarray(bgc).tobytes())
  if ix%25==5:sheet.append(bgc.resize((320,160),Image.Resampling.LANCZOS))
 pipe.stdin.close();rc=pipe.wait();assert rc==0
 canvas=Image.new('RGB',(960,160*3),(180,184,181));[canvas.paste(im,(i%3*320,i//3*160)) for i,im in enumerate(sheet)];canvas.save(ROOT_VIDEO/'motion-contact.jpg',quality=88)
 # Read only original game-event masters owned by the audio lead. Decouple gallery mix from game loudness.
 R=44100;mix=np.zeros(round((N/fps)*R),float);src=Path(os.environ.get('KORDON_RECORDED_OGG',ROOT.parent.parent/'rc2-audio/pack/assets/kordon_precision/tacz_sounds/polaris'));ev=[];used={}
 for st,en,mode,clip,title in sections:
  if clip=='idle':continue
  for tm,eff in AN[clip].get('sound_effects',{}).items():ev.append((st+float(tm),eff['effect'].split('/')[-1]))
 for t,name in ev:
  import hashlib
  fn=src/(name+'.ogg')
  if not fn.is_file():raise RuntimeError('Required recorded RC2 OGG not supplied: '+str(fn))
  used[name]=hashlib.sha256(fn.read_bytes()).hexdigest()
  raw=subprocess.check_output(['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-i',str(fn),'-f','f32le','-ar',str(R),'-ac','1','-'])
  a=np.frombuffer(raw,dtype='<f4')
  st=round(t*R);L=min(len(mix)-st,len(a))
  if L>0:mix[st:st+L]+=.68*a[:L]
 (ROOT/'tests/video-recorded-inputs.json').write_text(json.dumps(used,indent=2))
 peak=max(.70,max(abs(mix)));mix=np.int16(np.round(np.clip(mix*.79/peak,-1,1)*32767))
 with wave.open(str(ROOT_VIDEO/'motion-audio.wav'),'wb') as h:h.setparams((1,2,R,len(mix),'NONE','not compressed'));h.writeframes(mix.tobytes())
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(ROOT_VIDEO/'motion-silent.mp4'),'-i',str(ROOT_VIDEO/'motion-audio.wav'),'-c:v','copy','-c:a','aac','-b:a','112k','-movflags','+faststart','-shortest',str(ROOT_VIDEO/'motion-export.mp4')],check=True)
 os.replace(ROOT_VIDEO/'motion-export.mp4',PRE/'Polaris-047-Transformations.mp4')
 (ROOT/'tests/video-events.json').write_text(json.dumps({'rendered_frames':N,'fps':fps,'seconds':N/fps,'source':'Bedrock assets + native keyframes','sounds':ev},indent=2));print('video',N,N/fps,len(ev))
if __name__=='__main__':reel()
