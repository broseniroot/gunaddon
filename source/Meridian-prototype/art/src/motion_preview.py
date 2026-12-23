"""Generate a compact genuine animation reel from as-shipped bones/keyframes and synthesized OGG sounds."""
from meridian_gallery import *
from scipy.io import wavfile
import tempfile,subprocess
from copy import deepcopy
clips=build()['animations']; seg=[(.30,'idle','Готовность'),(.56,'shoot','Импульс'),(1.15,'bolt','Затвор'),(3.0,'reload_tactical','Смена магазина'),(.58,'bipod_deploy','Разложить сошки'),(.72,'bipod_deployed','Опора'),(.58,'bipod_fold','Сложить сошки'),(.48,'idle','Готовность')]
def audio(path):
 sr=44100;total=sum(x[0] for x in seg);out=np.zeros(math.ceil((total+.1)*sr));time=0.
 for dur,name,_ in seg:
    sfx=dict(clips[name].get('sound_effects',{}));
    if name=='shoot':sfx['0.0']={'effect':'kordon_precision:polaris/shoot'}
    for k,e in sfx.items():
        sound=e['effect'].split(':',1)[1];proc=subprocess.run(['ffmpeg','-loglevel','error','-i',str(PN/'tacz_sounds'/(sound+'.ogg')),'-f','f32le','-ac','1','-ar',str(sr),'pipe:1'],check=True,stdout=subprocess.PIPE);v=np.frombuffer(proc.stdout,dtype='<f4');start=round((time+float(k))*sr);nn=min(len(v),len(out)-start);out[start:start+nn]+=v[:nn]*.82
    time+=dur
 wavfile.write(path,sr,(np.clip(out,-.95,.95)*32767).astype(np.int16))
def main():
 w,h=748,398;fps=16;dt=sum(s[0]for s in seg);f0=font('-Bold',16);f1=font('',13);sa=ART/'work/reel-mix.wav';audio(sa); frames=math.floor(dt*fps)
 vid=ART/'work/reel-silent.mp4';ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','pipe:0','-an','-vcodec','libx264','-threads','2','-crf','21','-pix_fmt','yuv420p',str(vid)],stdin=subprocess.PIPE)
 base=Image.new('RGB',(w,h)); yy,xx=np.mgrid[:h,:w];g=np.exp(-(((xx-w*.53)/(w*.60))**2+((yy-h*.49)/(h*.7))**2)); base=Image.fromarray((np.array([211,207,197])+g[:,:,None]*np.array([26,28,29])).astype('uint8')); offsets=np.cumsum([0]+[s[0]for s in seg])
 for i in range(frames):
    t=i/fps;ix=min(len(seg)-1,max(0,np.searchsorted(offsets,t,side='right')-1));local=t-offsets[ix];dur,name,label=seg[ix];p=at(clips[name],local);f=face_list('graphite',pose=p);q=render(f,(-.97,.24,-.26),(w,h),.93,[0,3.65,-6.40],69,ss=1,shadow=False)
    im=base.copy();im.paste(q,(0,0),q);dr=ImageDraw.Draw(im);dr.text((22,19),'KORDON PRECISION   /   МЕРИДИАН',font=f0,fill='#27312c');dr.text((w-22,22),'ТАЙМЛАЙН МОДЕЛИ',anchor='rt',font=f1,fill='#53625c');dr.text((22,h-48),label,font=f0,fill='#8b5942');dr.text((w-22,h-44),'Рендер ассетов  ·  не игровая запись',font=f1,anchor='rt',fill='#5e6962');dr.line((22,h-17,w-22,h-17),fill='#c1bbac',width=2);dr.line((22,h-17,22+(w-44)*t/dt,h-17),fill='#a76d49',width=2)
    ff.stdin.write(im.tobytes())
 ff.stdin.close()
 if ff.wait():raise RuntimeError('encode failed')
 dest=OUT/'11-motion-and-sound.mp4';subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(vid),'-i',str(sa),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','120k','-shortest','-movflags','+faststart',str(dest)],check=True)
 print(frames,'source frames',dest.name,dest.stat().st_size)
if __name__=='__main__':main()
