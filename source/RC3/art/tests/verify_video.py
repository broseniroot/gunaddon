"""Decode final RC3 H.264 and compare actual native-sleeve studio frames and recorded mix; no in-game assertion."""
from pathlib import Path
import json,subprocess,hashlib,wave
import numpy as np
from PIL import Image
d=Path(__file__).resolve().parents[1];v=d/'previews/Polaris-047-RC3-Action.mp4';pr=json.loads(subprocess.check_output(['ffprobe','-v','quiet','-of','json','-show_streams',str(v)]));video,audio=pr['streams'];assert video['codec_name']=='h264' and video['r_frame_rate']=='24/1' and int(video['nb_frames'])==338 and audio['codec_name']=='aac' and audio['channels']==1 and abs(float(audio['duration'])-338/24)<.05
files=sorted((d/'work/rc3-confirmed-final-frames').glob('*.png'),key=lambda p:int(p.stem));fr=[int(f.stem)for f in files];assert len(fr)==11
sx,sy=int(video['width']),int(video['height']);expr='+'.join('eq(n\\,'+str(i)+')'for i in fr);data=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',str(v),'-vf','select='+expr,'-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-threads','1','pipe:1']);A=np.frombuffer(data,np.uint8).reshape(len(fr),sy,sx,3);checks=[round(float(abs(x.astype(float)-np.asarray(Image.open(f),float)).mean()),5)for f,x in zip(files,A)];assert max(checks)<5
with wave.open(str(d/'work/rc3-foley.wav')) as w:raw=np.frombuffer(w.readframes(w.getnframes()),'<i2').astype(float)/32768
pcm=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',str(v),'-map','0:a','-f','f32le','-ac','1','-ar','44100','pipe:1']),'<f4');n=min(len(raw),len(pcm));r=float(np.corrcoef(raw[:n],pcm[:n])[0,1]);assert r>.90 and np.max(abs(pcm))<.999 and np.std(pcm)>.001
e=json.loads((d/'tests/RC3-video-events.json').read_text());assert e['voice'] is False and len(e['source_sha256'])>5 and all('archive' not in k for k in e['source_sha256'])
res={'frames':338,'fps':24,'seconds':338/24,'image_wh':[sx,sy],'actual_decoded_frames_tested':fr,'mean_rgb_errors':checks,'decoded_mix_sample_correlation':round(r,6),'decoded_peak_dbfs':round(float(20*np.log10(np.max(abs(pcm)))),3),'events':len(e['audio_events']),'distinct_recorded_sources':len(e['source_sha256']),'audio':'recorded Foley (CC0), no voice and no synthesis','live_game_capture':False,'sha256':hashlib.sha256(v.read_bytes()).hexdigest()}
(d/'tests/mp4-verified.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res))
