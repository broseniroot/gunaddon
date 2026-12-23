"""Decode delivered MP4; compare sampled independent post-encode frames and mix with their original masters."""
import json,subprocess
from pathlib import Path
import wave
import numpy as np
from PIL import Image
from scipy.signal import correlate
r=Path(__file__).resolve().parents[1];p=r/'previews/Polaris-047-Transformations.mp4';out=json.loads(subprocess.check_output(['ffprobe','-v','quiet','-show_format','-show_streams','-of','json',p]))
vid,aud=out['streams'];assert vid['codec_name']=='h264' and vid['r_frame_rate']=='20/1' and int(vid['nb_frames'])==196 and aud['codec_name']=='aac' and abs(float(aud['duration'])-9.8)<.02 and aud['channels']==1
sheet=Image.open(r/'work/motion-contact.jpg').convert('RGB');cr=[]
for j,ix in enumerate(range(5,196,25)):
 t=ix/20;s=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-threads','1','-i',str(p),'-vf',f"select=eq(n\\,{ix})",'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-threads','1','pipe:1']);im=Image.frombytes('RGB',(960,480),s).resize((320,160),Image.Resampling.LANCZOS);ref=sheet.crop((j%3*320,j//3*160,j%3*320+320,j//3*160+160));x=np.asarray(im,float)-np.asarray(ref,float);pix=float(abs(x).mean());assert pix<6,(j,pix);cr.append({'time':t,'mean_abs_rgb_error':round(pix,3)})
pcm=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(p),'-map','0:a','-f','f32le','-ac','1','-ar','44100','pipe:1']),'<f4')
with wave.open(str(r/'work/motion-audio.wav'))as w:orig=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768.
N=min(len(orig),len(pcm));corr=float(np.corrcoef(orig[:N],pcm[:N])[0,1]);mx=float(np.max(abs(pcm)));rms=float(np.mean(pcm[:N]**2)**.5)
assert corr>.88 and .02<mx<.99 and rms>.001,(corr,mx,rms)
e={'frames':196,'duration':9.8,'video':'H.264 960x480 20 fps','audio':'AAC 44.1 kHz mono','decoded_frame_samples_against_source':cr,'decoded_audio_source_correlation':round(corr,5),'audio_peak_dbfs':round(20*np.log10(mx),2),'audio_rms_dbfs':round(20*np.log10(rms),2),'in_game_recording':False}
(r/'tests/mp4-verified.json').write_text(json.dumps(e,indent=2)+'\n');print(json.dumps(e))
