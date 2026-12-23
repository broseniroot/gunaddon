"""Studio art reel of actual model surfaces, six native transform tracks and original supplied audio.
Does not show or simulate gameplay, ballistics, FPS or live environment."""
from stage047 import *
import subprocess,os,wave
from PIL import ImageEnhance
from scipy.signal import resample_poly
from math import gcd
ROOT_VIDEO=ROOT/'work';fps=20;W,H=960,480;N=164
sections=[(0,1.45,'needle','idle','01 / ИГЛА'),(1.45,2.10,'needle','mode_needle_to_echo','01 → 02 / ТРАНСФОРМАЦИЯ'),(2.10,3.65,'echo','idle','02 / ЭХО'),(3.65,4.95,'echo','mode_echo_to_eclipse','02 → 03 / ТРАНСФОРМАЦИЯ'),(4.95,6.75,'eclipse','idle','03 / ЗАТМЕНИЕ'),(6.75,8.20,'eclipse','mode_eclipse_to_needle','03 → 01 / ЗАВЕРШЕНИЕ ЦИКЛА')]
def reel():
 pipe=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(fps),'-i','pipe:0','-an','-vcodec','libx264','-preset','veryfast','-crf','19','-threads','2','-pix_fmt','yuv420p',str(ROOT_VIDEO/'motion-silent.mp4')],stdin=subprocess.PIPE)
 sheet=[];xx,yy=np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H));rgb=np.clip((1-.32*(xx**2+yy**2))[:,:,None]*np.array([57,66,70])[None,None,:]+np.array([126,130,123])[None,None,:],0,255).astype('uint8');back=Image.fromarray(rgb)
 for ix in range(N):
  t=ix/fps;pos=next(p for p in sections if p[0]<=t<p[1]);st,en,mode,clip,title=pos
  # No false shot/sync events; this is a paced demonstration of the exterior panels and shaders-free livery.
  fs=rig(mode,'object',clip,min(AN[clip]['animation_length'],t-st),False);dangle=.22+.34*(.5+.5*np.sin(t*.62));v=(1,.14+.10*np.sin(t*.41),-dangle);span=69-.78*np.sin(t*.62)
  model=render(fs,v,(W,370),center=p3(624,221,0),span=span,shadow=False);bgc=back.copy();bgc.paste(model,(0,62),model);d=ImageDraw.Draw(bgc)
  d.text((30,18),'НИИ  М Е Р И Д И А Н    /    ПОЛЯРИС',font=ff(18,True),fill=(40,47,48));d.text((W-178,23),'ОПЫТНАЯ СЕРИЯ 047',font=ff(11,True),fill=(62,68,66))
  d.line((30,46,W-30,46),fill=(128,134,129),width=1)
  d.text((30,411),title,font=ff(19,True),fill=(42,48,47));d.text((30,444),'АВТОРСКИЙ 3D-РИГ И ОРИГИНАЛЬНЫЙ ЗВУК • СТУДИЙНЫЙ ПРОСМОТР, НЕ ИГРОВАЯ ЗАПИСЬ',font=ff(10,True),fill=(63,68,66));d.text((W-104,441),f'{t:05.2f} / 08.20',font=ff(10),fill=(60,65,64));pipe.stdin.write(np.asarray(bgc).tobytes())
  if ix%25==5:sheet.append(bgc.resize((320,160),Image.Resampling.LANCZOS))
 pipe.stdin.close();rc=pipe.wait();assert rc==0
 canvas=Image.new('RGB',(960,160*3),(180,184,181));[canvas.paste(im,(i%3*320,i//3*160)) for i,im in enumerate(sheet)];canvas.save(ROOT_VIDEO/'motion-contact.jpg',quality=88)
 # Read only original game-event masters owned by the audio lead. Decouple gallery mix from game loudness.
 R=44100;mix=np.zeros(round((N/fps)*R),float);src=ROOT.parent/'audio/masters';ev=[]
 for st,en,mode,clip,title in sections:
  if clip=='idle':continue
  for tm,eff in AN[clip].get('sound_effects',{}).items():ev.append((st+float(tm),eff['effect'].split('/')[-1]))
 for t,name in ev:
  with wave.open(str(src/(name+'.wav')),'rb') as h:
   sr=h.getframerate();a=np.frombuffer(h.readframes(h.getnframes()),dtype='<i2').astype(float)/32768;ch=h.getnchannels()
   if ch>1:a=a.reshape(-1,ch).mean(1)
   if sr!=R:g=gcd(sr,R);a=resample_poly(a,R//g,sr//g)
   st=round(t*R);L=min(len(mix)-st,len(a))
   if L>0:mix[st:st+L]+=.68*a[:L]
 peak=max(.70,max(abs(mix)));mix=np.int16(np.round(np.clip(mix*.79/peak,-1,1)*32767))
 with wave.open(str(ROOT_VIDEO/'motion-audio.wav'),'wb') as h:h.setparams((1,2,R,len(mix),'NONE','not compressed'));h.writeframes(mix.tobytes())
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i',str(ROOT_VIDEO/'motion-silent.mp4'),'-i',str(ROOT_VIDEO/'motion-audio.wav'),'-c:v','copy','-c:a','aac','-b:a','112k','-movflags','+faststart','-shortest',str(ROOT_VIDEO/'motion-export.mp4')],check=True)
 os.replace(ROOT_VIDEO/'motion-export.mp4',PRE/'Polaris-047-Transformations.mp4')
 (ROOT/'tests/video-events.json').write_text(json.dumps({'rendered_frames':N,'fps':fps,'seconds':N/fps,'source':'Bedrock assets + native keyframes','sounds':ev},indent=2));print('video',N,N/fps,len(ev))
if __name__=='__main__':reel()
