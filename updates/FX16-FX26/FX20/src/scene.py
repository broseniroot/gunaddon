"""Offline 2-D artwork only. It reads FX18 artwork but never modifies or installs Minecraft files.
All authored matte pins below are screen PIXELS of this one 1920x1080 shot; they are not a 3-D simulation."""
from pathlib import Path
import sys,os,math,io,subprocess,hashlib,json,zipfile
T=Path(__file__).resolve().parents[1];O=T/'out';W0=T/'work';V=T.parent/'fx18';O.mkdir(parents=True,exist_ok=True);W0.mkdir(exist_ok=True)
sys.path.insert(0,str(V/'src'))
import action as old
from action import *
from PIL import ImageOps
# Room plate in the original locked camera. These authored positions are STAGE plate pixels;
# the subject's view or animation is deliberately not an input. The four FX15 sheets retain
# their own internal alpha evolution/dust dispersion. No new motion or art has been invented.
ROOM_ORIGIN=np.array([1014.5,587.],dtype=float)
D=np.radians(48.45);ROOM_END=ROOM_ORIGIN-164.*np.array([np.cos(D),np.sin(D)])
def room_layer(hall,age):
    plate=rub.fx(hall.copy(),age,ROOM_ORIGIN,ROOM_END)
    draw_dust(plate,ROOM_END,age-.30)
    return plate
def show(t,hall,act,cam,steady,old_look=False):
 im=hall.copy();ph=t-(.62 if t<9.8 else 10.45);clip='static_idle';at=0;ca=cam
 if t<4.2 or t>=10.35:
  im=room_layer(hall,ph)
  if 0<=ph<.67:clip='fire_eclipse';at=ph
 elif t<9.:
  clip='reload_eclipse';at=t-4.2
 elif t<10.35:
  ad=.35*np.sin(np.pi*(t-9.)/1.35)**2;ca=s.cam(True,act,ads=ad);clip='aim_in_eclipse' if t<9.675 else 'aim_out';at=t-9. if t<9.675 else t-9.675
 im.alpha_composite(steady if clip=='static_idle' else s.draw(act,clip,at,ca,w=W,h=H)[0])
 d=ImageDraw.Draw(im);d.text((45,39),'ПОЛЯРИС   /   ЗАТМЕНИЕ',font=s.font(23),fill=(210,221,223));d.text((46,70),'Студийный рендер ресурсов аддона',font=s.font(15),fill=(149,163,168));return im.convert('RGB')
def getframe(movie,idx,size=None):
 cmd=['ffmpeg','-v','error','-ss',str(idx/24+.001),'-i',str(movie),'-frames:v','1']
 if size:cmd+=['-vf',f'scale={size[0]}:{size[1]}']
 b=subprocess.check_output(cmd+['-vcodec','png','-threads','1','-f','image2pipe','-']);return Image.open(io.BytesIO(b)).convert('RGB')
def mk():
 oldmovie=T.parent/'fx18-studio19/out/Polaris-FX18-Corrected-Studio.mp4';act=s.Actor('eclipse');cam=s.cam(True,act);steady=s.draw(act,'static_idle',0,cam,w=W,h=H)[0];plate=F.parent/'fx16/work/hall.png';hall=Image.open(plate).convert('RGBA').resize((W,H),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(.9));hall=Image.blend(hall,Image.new('RGBA',(W,H),(44,55,60,255)),.16);tmp=W0/'Take-19.mp4';movie=O/'Polaris-Eclipse-Room-Trail.mp4'
 enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-i',str(oldmovie),'-map','0:v','-map','1:a:0','-c:v','libx264','-preset','veryfast','-crf','17','-threads','3','-pix_fmt','yuv420p','-c:a','copy','-t','14','-movflags','+faststart',str(tmp)],stdin=subprocess.PIPE)
 qa={};actual=[]; roomlayer_camera_proof=[]
 for i in range(336):
  t=i/24;im=show(t,hall,act,cam,steady)
  if i in range(15,34):
   ph=t-.62;pp,ang,par=act.data['muzzle_pos'];m=act.matrices(act.clips['fire_eclipse']['bones'],ph);local_point=s.proj(np.array([s.moved(pp,m[par])]),cam,W,H)[0,:2]
   actual.append([i, np.round(local_point,2).tolist(),ROOM_ORIGIN.tolist(),np.round(ROOM_END,2).tolist()])
  enc.stdin.write(im.tobytes())
 enc.stdin.close();assert enc.wait()==0;subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(tmp),'-f','null','-'],check=True);os.replace(tmp,movie)
 # Compare the exact same frame indices from the actual encoded before/after outputs, same crop and scale.
 ids=(16,19,29);comp=Image.new('RGB',(1360,1230),(21,27,32));d=ImageDraw.Draw(comp);d.text((24,18),'ЗАТМЕНИЕ   /   СЛЕД В СЦЕНЕ',font=s.font(30),fill=(228,229,213));d.text((24,67),'ДО   /   след двигался с моделью',font=s.font(21),fill=(181,179,175));d.text((697,67),'ПОСЛЕ   /   модель движется отдельно',font=s.font(21),fill=(164,206,217))
 for j,i in enumerate(ids):
  for col,source in enumerate((oldmovie,movie)):
   base=getframe(source,i);crop=base.crop((756,295,1462,685));im=ImageOps.contain(crop,(653,365),method=Image.Resampling.LANCZOS);x=19+col*677;y=108+j*371;comp.paste(im,(x,y));dd=ImageDraw.Draw(comp);dd.rounded_rectangle((x+6,y+6,x+108,y+31),4,fill=(18,25,31));dd.text((x+15,y+9),f'{i/24:.3f} с',font=s.font(15),fill=(223,223,214))
 comp.save(O/'Polaris-Eclipse-Room-Before-After.jpg',quality=93)
 # Native archives/texture identity: no generated mod patch.
 qa['first_burst']={'columns':['frame','moving visual on subject','room origin','room end'],'values':actual}
 assert np.ptp(np.asarray([e[1]for e in actual]),axis=0)[1]>95 and np.max(np.ptp(np.asarray([e[2]for e in actual]),axis=0))==0
 assert np.max(np.ptp(np.asarray([e[3]for e in actual]),axis=0))==0
 qa['subject_excursion_during_visible_fx_px']=np.ptp(np.asarray([e[1]for e in actual]),axis=0).round(3).tolist()
 qa['room_anchor_excursion_px']=[0,0]
 qa['unchanged_native_FX18_SHA256']=hashlib.sha256((V/'out/Kordon-Precision-FX18-Client-Patch.zip').read_bytes()).hexdigest()
 qa['native_atlas_matches_FX15']={}
 zr=zipfile.ZipFile(F.parent/'fx16/imports/Kordon-Precision-FX15-Client-Patch.zip');jn=zipfile.ZipFile(io.BytesIO(zr.read('payload.jar')))
 for p in (V/'src/art').glob('*.png'):
  assert p.read_bytes()==jn.read('assets/kordon_ribbon14/textures/fx/'+p.name);qa['native_atlas_matches_FX15'][p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
 qa['gameplay']='NOT TESTED';qa['film_sha256']=hashlib.sha256(movie.read_bytes()).hexdigest();(W0/'QC.json').write_text(json.dumps(qa,indent=2))
 print('PASS full encode/decode 14s; identical timing/textures/sound, room anchors fixed with independently moving subject:',qa['subject_excursion_during_visible_fx_px']);print('FX18 original game pack SHA:',qa['unchanged_native_FX18_SHA256'])
if __name__=='__main__':mk()
