"""Read encoded pictures to check independent motion in the locked stage shot, not game behavior."""
from pathlib import Path
import subprocess,numpy as np,json,hashlib
from scipy.ndimage import median_filter
R=Path(__file__).resolve().parents[1];NEW=R/'out/Polaris-Eclipse-Room-Trail.mp4';OLD=R.parent/'fx18-studio19/out/Polaris-FX18-Corrected-Studio.mp4'
def frame_stack(path,box,end=25):
 x,y,w,h=box;raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(path),'-vf',f'crop={w}:{h}:{x}:{y}','-frames:v',str(end),'-f','rawvideo','-pix_fmt','rgb24','-threads','1','-']);return np.frombuffer(raw,np.uint8).reshape(-1,h,w,3).astype('float32')
def track(path):
 # Same narrow distant piece of wall in both renders, away from the moving subject and surface specks.
 x,y,w,h=938,304,6,264;p=frame_stack(path,(x,y,w,h))/255.;pre=p[13];rows=[]
 for i in range(16,22):
  rgb=np.maximum(0,p[i]-pre).mean(1);light=median_filter(rgb@np.array([.15,.35,.5]),3);z=np.maximum(0,light-.07);assert z.sum()>.12,(i,z.max())
  # Retain brightest local part of the graphic, not the whole column or soft smoke.
  peak=int(light.argmax());sl=slice(max(0,peak-7),min(len(z),peak+8));z=z[sl];yy=np.arange(h)[sl];rows.append(round(y+float((z*yy).sum()/z.sum()),3))
 return rows
def digest_audio(p):
 return subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(p),'-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','-'],text=True).strip()
a,b=track(OLD),track(NEW);assert np.ptp(b)<5 and np.ptp(a)>45,(a,b)
assert digest_audio(OLD)==digest_audio(NEW)
pack=R.parent/'fx18/out/Kordon-Precision-FX18-Client-Patch.zip';native=hashlib.sha256(pack.read_bytes()).hexdigest();assert native=='5dd4d306eeea665838974d1c8bd22a607a3a7fc7befe5f7da3f6bcd26b4a8234'
q={'encoded_frame_indices':list(range(16,22)),'old_wall_line_y_px':a,'new_wall_line_y_px':b,'old_span':float(np.ptp(a)),'new_span':float(np.ptp(b)),'sound':digest_audio(NEW),'existing_client_zip_sha256':native}
(R/'work/Decoded-motion.json').write_text(json.dumps(q,indent=2));print(q)
