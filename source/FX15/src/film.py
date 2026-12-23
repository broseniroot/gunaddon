"""FX15 studio camera: genuine exported Blender vertices and their native UVs. No original video pixels in the film."""
from pathlib import Path
import numpy as np,ctypes,math,json,sys,subprocess,shutil,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy.ndimage import gaussian_filter,uniform_filter
P=Path(__file__).resolve().parent;W=P.parent/'work';O=P.parent/'out';A=P/'art';width,height=1920,1080
poses=json.loads((W/'frames.json').read_text());poly=json.loads((W/'poly.json').read_text())
pos=np.asarray([q[1] for q in poly],np.float32);uv=np.ascontiguousarray([q[2] for q in poly],np.float32);ids=np.ascontiguousarray([int(q[0]=='optic') for q in poly],np.int32)
textures=np.ascontiguousarray([np.array(Image.open(P/'original'/(s+'.png')).convert('RGBA').resize((2048,2048),Image.Resampling.NEAREST)) for s in ('body','optic')],np.uint8)
lib=ctypes.CDLL(str(W/'raster.so'));ptr=lambda a:ctypes.c_void_p(a.ctypes.data)
def unit(v):return v/np.maximum(1e-10,np.linalg.norm(v,axis=-1,keepdims=True))
def mesh(fr):
 data=poses[min(fr,167)];m=np.array(data['pose'],np.float32);v=pos@m[:3,:3].T+m[:3,3];z=v[:,:,1];iz=np.where(z>.046,1/np.maximum(.046,z),0);f=1920*29/36
 proj=np.ascontiguousarray(np.dstack((960+f*v[:,:,0]*iz,540-f*(v[:,:,2]-1.68)*iz,iz)),np.float32)
 cen=v.mean(axis=1);n=unit(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]));eye=unit(np.array([0,0,1.68])-cen);n*=np.where((n*eye).sum(axis=1)<0,-1,1)[:,None]
 key=unit(np.array([-.65,-.53,.86]));rim=unit(np.array([.62,.8,.55]));warm=unit(np.array([.2,-1,.28]));nd=lambda v:np.maximum(0,n@v)
 # Filmic ambient fill; directional specular grazes the original block facets; no painted-in UI.
 l=.55+.22*np.maximum(0,n[:,2])+.25*nd(key)+.22*nd(rim)+.11*nd(warm)
 spec=8*nd(key)**9+14*np.maximum(0,(n*unit(eye+key)).sum(1))**23+12*np.maximum(0,(n*unit(eye+rim)).sum(1))**27
 light=np.ascontiguousarray(np.stack((l*.98,l,l*1.04,spec),1),np.float32)
 out=np.zeros((height,width,4),np.uint8);depth=np.zeros((height,width),np.float32)
 lib.draw(width,height,len(poly),ptr(proj),ptr(uv),ptr(light),ptr(ids),ptr(textures),2048,2048,ptr(out),ptr(depth));return Image.fromarray(out)
def smooth(a,b,x):t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def clip(x):return max(0,min(255,round(x)))
def opacity(t,layer):
 k=[(0,.028,.10,.69),(0,.03,.77,3.25),(0,.026,1.39,3.4),(.027,.30,1.32,2.55)][layer]
 return smooth(k[0],k[1],t)*(1-smooth(k[2],k[3],t))
def cells(n):
 big=Image.open(A/(n+'.png')).convert('RGBA')
 return [big.crop((i%4*324+2,i//4*132+2,i%4*324+322,i//4*132+130)) for i in range(12)]
imgs=[cells('mist'),Image.open(A/'veil.png').convert('RGBA'),Image.open(A/'edge.png').convert('RGBA'),cells('dust')]
def cell(layer,t):
 tile=imgs[layer]
 if not isinstance(tile,list):return tile
 last=.67 if layer==0 else 2.47;idx=max(0,min(11,t/last*11));n=int(idx);return Image.blend(tile[n],tile[min(11,n+1)],idx-n)
# Rotated screen-aligned quad sampled from same sheets as client; both anchors are native Blender projected coordinates.
near=np.array(poses[21]['near'][:2]);far22=np.array(poses[21]['far'][:2]);z0=poses[21]['near'][2];z22=poses[21]['far'][2];t4=4.05/22.;far=near+(far22-near)*(t4*z22/(z0+(z22-z0)*t4));vec=far-near;L=np.linalg.norm(vec);along=vec/L;side=np.array([-along[1],along[0]])
def fx(im,t):
 if t<=0 or t>3.45:return im
 dst=im.copy()
 for i in range(4):
  a=opacity(t,i)
  if a<.005:continue
  tex=cell(i,t);tw,th=tex.size;lo=near-vec*.125/.85
  if i==0:lo=lo+np.array([-9.,-18.-min(t,.7)*15])
  if i==3:lo=lo+np.array([0.,min(t,2.)*4.5])
  span=L/.85;hi=86 if i!=0 else 92+10*t;origin=lo-side*hi
  xs=np.array([origin,origin+along*span,origin+side*hi*2,origin+along*span+side*hi*2]);mn=np.floor(xs.min(0)-2).astype(int);mx=np.ceil(xs.max(0)+2).astype(int)
  mn=np.maximum(0,mn);mx=np.minimum([width,height],mx);sx,sy=along*tw/span;vx,vy=side*th/(hi*2);delta=mn-origin
  tr=(sx,sy,sx*delta[0]+sy*delta[1],vx,vy,vx*delta[0]+vy*delta[1])
  samp=tex.transform(tuple(mx-mn),Image.Transform.AFFINE,tr,resample=Image.Resampling.BICUBIC)
  # White-cool particulate film; hover without a screen-wide bloom or a hit marker.
  gains=[1.0,.97,.74,.56]
  samp.putalpha(samp.getchannel('A').point(lambda x:clip(x*a*gains[i])));dst.alpha_composite(samp,tuple(mn))
 return dst
def grade_plate(im):
 # Spatial denoising on rendered stage only. Never applied to the original textures or grains.
 rgb=np.asarray(im.convert('RGB').filter(ImageFilter.MedianFilter(3)),dtype=np.float32)
 lum=rgb@np.array([.21,.72,.07],np.float32);avg=uniform_filter(lum,11);var=np.maximum(0,uniform_filter(lum*lum,11)-avg*avg);a=var/(var+105);coeff=uniform_filter(a,9);fine=(lum-avg)*coeff;rgb=np.stack([uniform_filter(rgb[:,:,k],9)+fine for k in range(3)],axis=-1)
 return Image.fromarray(np.uint8(np.clip(rgb,0,255))).resize((width,height),Image.Resampling.LANCZOS).convert('RGBA')
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';fp='/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
def title(im,alpha,hero=False):
 if alpha<=0:return im
 lyr=Image.new('RGBA',im.size);d=ImageDraw.Draw(lyr)
 C=(208,220,226,clip(alpha*209));S=(154,171,182,clip(alpha*185));G=(199,146,83,clip(alpha*216))
 if not hero:
  d.line((66,70,99,70),fill=G,width=2);d.text((111,56),'ОБЪЕКТ 047',font=ImageFont.truetype(fp,19),fill=C)
  d.text((67,84),'ЗАТМЕНИЕ  /  СТУДИЙНЫЙ РЕНДЕР',font=ImageFont.truetype(fp,12),fill=S)
 else:
  d.line((85,850,131,850),fill=G,width=3);d.text((85,865),'КСВ-12  «ПОЛЯРИС»',font=ImageFont.truetype(fontpath,44),fill=C,stroke_width=1,stroke_fill=(10,15,18,clip(alpha*80)))
  d.text((87,926),'НИИ МЕРИДИАН    /    047    /    ЗАТМЕНИЕ',font=ImageFont.truetype(fp,19),fill=S)
 return Image.alpha_composite(im,lyr)
def main():
 if 'check' in sys.argv:
  im=Image.open(W/'camera-check.png').resize((width,height)).convert('RGBA')
  out=fx(im,.24);out.thumbnail((920,520));out.convert('RGB').save(W/'fx-check.jpg');out=mesh(24);out.thumbnail((960,540));out.save(W/'mesh-check.png');return
 stage=grade_plate(Image.open(W/'hall.png'));hero=None;fg0=mesh(0)
 ffc=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r','24','-i','-','-i',str(P/'original/shoot_eclipse.ogg'),'-filter_complex','[1:a]adelay=875|875,volume=0.68,apad=pad_dur=10[a]','-map','0:v:0','-map','[a]','-shortest','-c:a','aac','-b:a','160k','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','16','-threads','4','-movflags','+faststart',str(O/('Polaris-Eclipse-FX15-FPV.mp4' if '--first-person' in sys.argv else 'Polaris-Eclipse-FX15-Film.mp4'))]
 enc=subprocess.Popen(ffc,stdin=subprocess.PIPE)
 for fr in range(166 if "--first-person" in sys.argv else 218):
  t=fr/24-.875
  if fr<166:
   plate=fx(stage,t);fg=mesh(fr) if 18<=fr<=43 else fg0;im=Image.alpha_composite(plate,fg)
   im=title(im,.72*(1-smooth(10,19,fr)) if fr<19 else .7*smooth(113,142,fr))
  else:
   # Second shot: another true Blender camera; tiny editorial push-in after a clean cut.
   if hero is None:
    import time
    for j in range(180):
     if (W/'hero.png').is_file():
      try:hero=grade_plate(Image.open(W/'hero.png'));break
      except OSError:pass
     time.sleep(4)
    if hero is None:raise RuntimeError('Hero plate was not rendered')
   k=(fr-166)/51;fac=1+.037*smooth(0,1,k);bx=(1-1/fac)*width*.48;by=(1-1/fac)*height*.53
   im=hero.transform((width,height),Image.Transform.AFFINE,(1/fac,0,bx,0,1/fac,by),resample=Image.Resampling.BICUBIC)
   im=title(im,smooth(0,10,fr-166),True)
  if fr in (5,24,29,39,56,79,104,184):im.convert('RGB').save(W/('film-%03d.jpg'%fr),quality=94)
  enc.stdin.write(im.convert('RGB').tobytes())
 enc.stdin.close();assert enc.wait()==0
if __name__=='__main__':main()
