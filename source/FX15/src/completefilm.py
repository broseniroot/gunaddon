"""Lossless join of the verified first-person render and an independently rendered full-geometry Cycles hero shot."""
from film import *
def main():
 import time
 src=O/'Polaris-Eclipse-FX15-FPV.mp4';img=W/'hero.png'
 for i in range(360):
  if img.exists() and src.exists():
   try:
    hero=grade_plate(Image.open(img));q=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',str(src)],capture_output=True,text=True)
    if q.returncode==0 and q.stdout.strip()=='166':break
   except OSError:pass
  time.sleep(3)
 else:raise SystemExit('The requested plates have not completed.')
 first=W/'join-first.mp4';last=W/'join-hero.mp4';op=O/'Polaris-Eclipse-FX15-Film.mp4'
 subprocess.run(['ffmpeg','-y','-v','error','-i',str(src),'-map','0:v:0','-an','-c:v','copy',str(first)],check=True)
 e=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pixel_format','rgb24','-s','1920x1080','-framerate','24','-i','-','-an','-c:v','libx264','-crf','16','-preset','veryfast','-threads','4','-pix_fmt','yuv420p',str(last)],stdin=subprocess.PIPE)
 for i in range(52):
  k=i/51;fac=1+.037*smooth(0,1,k);bx=(1-1/fac)*width*.48;by=(1-1/fac)*height*.53
  im=hero.transform((width,height),Image.Transform.AFFINE,(1/fac,0,bx,0,1/fac,by),resample=Image.Resampling.BICUBIC)
  im=title(im,smooth(0,10,i),True)
  if i==18:im.convert('RGB').save(W/'final-hero.jpg',quality=95)
  e.stdin.write(im.convert('RGB').tobytes())
 e.stdin.close();assert e.wait()==0
 listing=W/'join.txt';listing.write_text("file 'join-first.mp4'\nfile 'join-hero.mp4'\n")
 subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(listing),'-i',str(P/'original/shoot_eclipse.ogg'),'-map','0:v:0','-filter_complex','[1:a]adelay=875|875,volume=0.68,apad=pad_dur=10[a]','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-t','9.083333','-movflags','+faststart',str(op)],check=True)
 print('Studio film',op.name)
if __name__=='__main__':main()
