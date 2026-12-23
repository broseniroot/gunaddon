"""Build the three new vector originals and compile just their three screen-print tiles in five existing Minecraft texture atlases."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math,io,json,sys,zipfile,hashlib,subprocess,shutil,tempfile
import numpy as np
P=Path(__file__).resolve().parent
ART10=P.parent/'polaris-art10';ART11=P.parent/'polaris-art11';O=P/'out';S=P/'src'
H=lambda b:hashlib.sha256(b).hexdigest()
def read(f):
 with zipfile.ZipFile(f) as z:return {n:z.read(n) for n in z.namelist()}
def pack(d):
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w') as z:
  for n,b in sorted(d.items()):
   info=zipfile.ZipInfo(n,(2026,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,b)
 return buf.getvalue()
def png(im):
 b=io.BytesIO();im.save(b,'PNG',optimize=True);return b.getvalue()
modes=('needle','echo','eclipse'); tiles=[(10,136),(346,136),(682,136)]
def svg(mode):
 ink=('#f1f3ed','#ede9df','#ebe5da')[mode];p=[]
 def path(d,w=.74,op=1):
  p.append(f'<path d="{d}" fill="none" stroke="{ink}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" opacity="{op}"/>')
 def text(x,y,t,s=4.8):
  p.append(f'<text x="{x}" y="{y}" style="font: {s}px DejaVu Sans" fill="{ink}" opacity=".91" text-anchor="middle">{t}</text>')
 def drop(x,y,s):
  path(f'M {x} {y-s} q {s*.43} {s*.64} {s} {s} q {-s*.65} {s*.43} {-s} {s} q {-s*.43} {-s*.65} {-s} {-s} q {s*.65} {-s*.43} {s} {-s} Z',.37,.86)
 # Continuous, single-weight, flat ink in centre. No highlight, point, vignette or ornament there.
 path('M 30.25,160 H 289.75 M 160,45.25 V 278.4',.57)
 # Optical print: upper margins in the language of fine letterpress. The symbols are fictional maker's marks, not values.
 for x,mark,delta in [(41,'M',0),(72.7,'I',.18),(102.6,'R',-.1),(128.9,'N',.07),(189.3,'N',0),(216.1,'R',-.08),(247.5,'I',.18),(279.8,'M',.02)]:
  text(x+delta,154.5,mark,4.45)
  # Each tiny ligature has a calligraphic swash, not a measurement notch.
  path(f'M{x-.78:.2f},157.7 q.72,1.02 .78,2.3 q.06,1.23 .64,2.15',.65)
 for x,k in [(49.6,1),(59.3,0),(83.1,2),(95.4,1),(117.2,0),(137.8,2),(180.4,0),(197,2),(209.5,1),(230,2),(238.2,0),(263.4,1),(273,0)]:
  if k==0:drop(x,160,.76)
  elif k==1:path(f'M{x-1.45},160 q .65,-1.1 1.45,-1.08 q .71,0 1.3,1.08',.51,.96)
  else:path(f'M{x-2.1},160 q .78,.7 1.43,.5 t 1.72,-.64',.57,.9)
 for j,(y,mark) in enumerate([(53,'M'),(75.4,'I'),(100,'R'),(124.7,'N'),(140.3,'')]):
  side=(-1 if j%2==0 else 1)
  if mark:text(160+6.8*side,y+1.1,mark,4.4)
  path(f'M157.5,{y+.32} Q159,{y} 160,{y} t2.25,-.15',.58)
  if j%2==0:drop(160,y+6.6,.83)
 # Lower editorial ornament, a single asymmetrical broken spine: no horizontal rungs, numbers or distance graduations.
 for j,(x,y,s) in enumerate([(155.1,181.8,1),(164.8,200.4,-1),(153.3,219.7,1),(166.1,239.9,-1),(151.5,262.8,1)]):
  path(f'M{x+3.2*s} {y-3.1} Q{x+2*s} {y-1.6} {x+1*s} {y-.7} T{x-1.2*s} {y+1.7}',.64,.98)
  drop(x-2.6*s,y+2.6,.64)
  if j in (1,3):text(x+6.9,y+3.35,('R' if j==1 else 'M'),3.85)
  elif j==4:text(x-5.5,y+2.8,'I',3.85)
 # Tiny mode-specific maker's mark, well off centre, intentionally low key.
 if mode==0:path('M166.6 276.5 h4.8',.67,.88)
 if mode==1:path('M166.8 275.2 h1.4 v1.4 h-1.4 z M170.3 275.2 h1.4 v1.4 h-1.4 z',.53,.91)
 if mode==2:p.append(f'<circle cx="169.45" cy="276.1" r="1.35" fill="none" stroke="{ink}" stroke-width=".65"/>')
 return '<svg xmlns="http://www.w3.org/2000/svg" width="320" height="320" viewBox="0 0 320 320">'+''.join(p)+'</svg>'
def generate():
 S.mkdir(exist_ok=True);O.mkdir(exist_ok=True);masks=[]
 for i,n in enumerate(modes):
  sp=S/(n+'.svg')
  if not sp.exists():sp.write_text(svg(i))
  # Native coverage is baked from 16x vector rendering. Never quantize or nearest-neighbour enlarge the 160px Art11 image.
  with tempfile.TemporaryDirectory() as t:
   fp=Path(t)/'large.png'
   subprocess.run(['inkscape',str(sp),'--export-width=5120','--export-height=5120','--export-filename='+str(fp)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True)
   im=Image.open(fp).convert('RGBA').resize((640,640),Image.Resampling.LANCZOS);masks.append(im)
   (S/(n+'.png')).write_bytes(png(im))
 base=read(P/'base-cosmetics.zip');new={}
 for name,data in base.items():
  im=Image.open(io.BytesIO(data)).convert('RGBA').resize((2048,2048),Image.Resampling.NEAREST)
  for xy,mask in zip(tiles,masks): im.paste(mask,(xy[0]*2,xy[1]*2))
  new[name]=png(im)
 (O/'graphics.zip').write_bytes(pack(new))
 # Proof cut from actual exported atlas, with smooth interpolation explicitly used for this presentation.
 tex=Image.open(io.BytesIO(next(d for k,d in new.items() if k.endswith('/horizon24.png')))).convert('RGBA')
 compiled=[tex.crop((x*2,y*2,x*2+640,y*2+640)) for x,y in tiles]
 from scenery import plate
 bg=plate(True).resize((950,950),Image.Resampling.LANCZOS).convert('RGB')
 yy,xx=np.indices((950,950));r=np.hypot(xx-474.5,yy-474.5)/466;lum=np.clip(1-.15*r**3-.52*r**11,0,1);arr=np.asarray(bg)*lum[:,:,None];arr[r>1]=[7,10,12];scene=Image.fromarray(arr.astype('uint8')).convert('RGBA')
 d=ImageDraw.Draw(scene)
 for rad,col in [(467,'#1e252b'),(469,'#171c21'),(472,'#101518')]:d.ellipse((475-rad,475-rad,475+rad,475+rad),outline=col,width=2)
 overlay=compiled[0].resize((940,940),Image.Resampling.BICUBIC)
 scene.alpha_composite(overlay,(5,5))
 proof=Image.new('RGB',(1240,968),(7,10,12));proof.paste(scene,(145,9))
 proof.save(O/'Polaris-Art12-Preview.jpg',quality=97,subsampling=0,optimize=True)
 # Unscaled proof at the exact atlas pixel resolution: honest alternative to the enlarged atmospheric mock-up.
 native=Image.new('RGB',(1920,640),'#28323c')
 for j,tile in enumerate(compiled):native.paste(tile,(640*j,0),tile)
 native.save(O/'Polaris-Art12-Native.png',optimize=True)
 print('Preview+textures ready',flush=True)
if __name__=='__main__':generate()
