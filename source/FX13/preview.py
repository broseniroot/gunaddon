"""Studio staging using the actual packed UV artwork. No screen overlay is installed in Minecraft."""
from art import *
from PIL import ImageFont,ImageOps
import subprocess,os
W,H=1280,720
def font(n,bold=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf',n)
def scen(snow=True):
 rr=random.Random(47+(not snow));rg=np.random.default_rng(195);Y,X=np.mgrid[:H,:W]
 light=np.exp(-((X-713)/435)**2)*(.36+.66*np.exp(-((Y-305)/280)**2))
 bg=np.zeros((H,W,3))
 for i,(l,h) in enumerate(zip((5,12,22),(60,79,98))):bg[:,:,i]=l+(h-l)*light
 bg+=rg.normal(0,1,(H,W,1));im=Image.fromarray(np.uint8(np.clip(bg,0,255))).convert('RGBA')
 def fir(d,x,y,h,c,sc):
  w=h*rr.uniform(.13,.22);d.line((x,y-h,x,y),fill=c,width=max(1,int(h*.016)))
  for j in range(8):
   f=.14+j*.103;yy=y-h+h*f;ww=w*f*rr.uniform(.86,1.09)
   xp=[(x+rr.uniform(-.025,.025)*h,yy-h*.12),(x-ww*.43,yy-h*.025),(x-ww,yy+h*.062),(x-ww*.64,yy+h*.045),(x-ww*.49,yy+h*.079),(x-ww*.12,yy+h*.045),(x+ww*.08,yy+h*.07),(x+ww*.52,yy+h*.039),(x+ww*.41,yy+h*.062),(x+ww,yy+h*.055),(x+ww*.49,yy-h*.008)]
   d.polygon(xp,fill=c)
   if h>70:
    d.line([xp[0],xp[1],(x-ww*.83,yy+h*.034)],fill=sc,width=max(1,int(h/150)))
 for i,(n,m,h,col,sc,blur) in enumerate([(130,376,125,(43,60,76,255),(48,68,83,255),4),(120,420,180,(30,45,59,255),(57,71,83,255),2),(93,480,258,(19,33,46,255),(48,62,75,255),1),(49,565,340,(12,24,35,255),(39,51,62,255),1)]):
  layer=Image.new('RGBA',im.size);d=ImageDraw.Draw(layer)
  for _ in range(n):
   x=rr.uniform(-60,W+60);yy=m+41*np.sin(x*.007+i*1.9)+rr.uniform(-22,22)
   # Open a central view of the slope and forest mist.
   ht=h*(.52+rr.random()*.64)*(.68+.36*min(1,abs(x-690)/410));fir(d,x,yy,ht,col,sc)
  im.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))
 # Uneven ground. The white or slate face at right is the event surface, not a drawn hit marker.
 def gy(x):return int(570-185*(x/W)**2+18*math.sin(x*.0048+1)+6*math.sin(.018*x))
 ys=np.array([gy(x) for x in range(W)]);ground=Y>=ys[None,:];vv=np.clip((Y-ys)/210,0,1)
 tones=([108,130,146],[47,63,79]) if snow else ([65,73,82],[33,43,52])
 arr=np.asarray(im.convert('RGB')).copy().astype(float)
 noise=rg.normal(0,1.8,(H,W))+.5*np.sin(X*.11+Y*.09)+1.5*np.sin(X*.023+Y*.15)
 for c in range(3):
  vals=tones[0][c]*(1-vv)+tones[1][c]*vv+noise
  arr[:,:,c]=np.where(ground,vals,arr[:,:,c])
 im=Image.fromarray(arr.clip(0,255).astype('uint8')).convert('RGBA');d=ImageDraw.Draw(im)
 # Thin organic snow highlights on slope; muted so the graphic remains the brightest element.
 for _ in range(11500):
  x=rr.randrange(W); y=rr.randrange(gy(x)+1,H); val=im.getpixel((x,y));q=rr.uniform(-10,9)
  d.line((x,y,x+rr.uniform(.3,7),y+rr.uniform(-.5,.45)),fill=tuple(max(0,min(255,int(v+q))) for v in val[:3]))
 for _ in range(490):
  x=rr.randrange(W);y=rr.randrange(0,H-35);a=rr.uniform(0.04,.17);c=im.getpixel((x,y)); d.point((x,y),fill=tuple(int(v*(1-a)+178*a) for v in c[:3]))
 return im,(int(W*.84),gy(int(W*.84))+2)
def plaque(im,title):
 d=ImageDraw.Draw(im,'RGBA');d.rounded_rectangle((28,25,330,72),radius=5,fill=(3,11,19,164));d.text((42,36),'ПОЛЯРИС  /  047     '+title,font=font(17,True),fill=(225,236,242,255))
 d.text((36,H-44),'СТУДИЙНЫЙ ПРЕДПРОСМОТР  ·  НЕ ЗАПИСЬ ИЗ MINECRAFT',font=font(14),fill=(221,230,236,255),stroke_width=1,stroke_fill=(22,28,34,255))
def smear(c,im,tail,head,opacity=1):
 sx,sy=tail;ex,ey=head;dx=ex-sx;dy=ey-sy;L=math.hypot(dx,dy)
 if L<3:return
 ht=L*.102;box=(int(np.floor(min(sx,ex)-ht)),int(np.floor(min(sy,ey)-ht)),int(np.ceil(max(sx,ex)+ht)),int(np.ceil(max(sy,ey)+ht)))
 ww,hh=box[2]-box[0],box[3]-box[1];t=im.width/(L*L);q=im.height/(L*ht)
 fx=box[0]-sx;fy=box[1]-sy;coeff=(dx*t,dy*t,(fx*dx+fy*dy)*t,-dy*q,dx*q,im.height/2+(-fx*dy+fy*dx)*q)
 tile=im.transform((ww,hh),Image.Transform.AFFINE,coeff,Image.Resampling.BICUBIC)
 if opacity<1:tile.putalpha(tile.getchannel('A').point(lambda v:v*opacity))
 c.alpha_composite(tile,(box[0],box[1]))
def puff(im,t,pos,snow):
 if not 0<=t<.44:return
 rr=random.Random(4713);z=np.clip(t/.44,0,1);d=Image.new('RGBA',im.size);g=ImageDraw.Draw(d)
 for j in range(6):
  p=(j+.5)/6+rr.uniform(-.035,.035);theta=math.radians(26+128*p)
  vx=(math.cos(theta)*rr.uniform(55,105)-10);vy=-math.sin(theta)*rr.uniform(33,72)
  xx=pos[0]+vx*(z-z*z*.39);yy=pos[1]+vy*(z-z*z*.25)+13*z*z
  # Four textured fragments, two smaller cold glints; parallel to companion's two groups.
  if j not in (1,4):
   sz=(2.1+rr.random()*3)*(1+z*.85);rgb=(192,208,218) if snow else (128,133,141)
   g.ellipse((xx-sz*2,yy-sz,xx+sz*2,yy+sz),fill=(*rgb,int(113*(1-z)**1.45)))
   g.line((xx-sz,yy,xx+sz*.4,yy-1),fill=(*rgb,int(156*(1-z)**1.3)),width=2)
  else:
   g.line((xx-1,yy+1,xx+.5,yy-1),fill=(198,224,243,int(205*(1-z)**2)),width=2)
 im.alpha_composite(d.filter(ImageFilter.GaussianBlur(.62)))
def frame(base,pos,tex,t,snow,tag):
 im=base.copy()
 if -.26<t<0:
  q=(t+.26)/.26;E=np.array(pos,dtype=float);O=E+np.array([-1050,-185.])
  head=O+(E-O)*q
  span=.68*(.30+.70*st(0,.8,q));tail=O+(E-O)*max(0,q-span)
  smear(im,tex,tail,head)
 if 0<=t<.13:
  E=np.array(pos);a=1-t/.13;tail=E-np.array([.68*1050,.68*185]);smear(im,tex,tail,E,a*a*.75)
 puff(im,t,pos,snow);plaque(im,tag);return im.convert('RGB')
def main():
 out=P.parent/'out';out.mkdir(exist_ok=True)
 tex=Image.open(P/'art/eclipse_frost_thread.png').convert('RGBA')
 bg1,pt1=scen(True);bg2,pt2=scen(False)
 hero=frame(bg1,pt1,tex,-.010,True,'ЗАТМЕНИЕ');hero.save(out/'Polaris-Eclipse-FX13.jpg',quality=94)
 a=frame(bg1,pt1,tex,.105,True,'СНЕГ');b=frame(bg2,pt2,tex,.105,False,'КАМЕНЬ')
 proof=Image.new('RGB',(1024,370),(8,16,23));d=ImageDraw.Draw(proof)
 for j,(v,p,s) in enumerate([(a,pt1,'СНЕГ'),(b,pt2,'КАМЕНЬ')]):
  x,y=p;c=v.crop((x-95,y-85,x+95,y+32)).resize((500,308),Image.Resampling.LANCZOS)
  proof.paste(c,(8+j*509,44));d.text((15+j*509,12),s+'   /   МАТЕРИАЛ',font=font(16),fill=(216,231,241))
 proof.save(out/'Polaris-Eclipse-FX13-Impact.jpg',quality=94)
 fps=30;cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',str(W)+'x'+str(H),'-framerate',str(fps),'-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-preset','veryfast','-crf','17','-movflags','+faststart',str(out/'Polaris-Eclipse-FX13.mp4')]
 proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for i in range(174):
  t=i/fps
  if t<2.15: v=frame(bg1,pt1,tex,t-.83,True,'СНЕГ  1×')
  else: v=frame(bg2,pt2,tex,(t-3.48)*.30,False,'КАМЕНЬ  0,3×')
  proc.stdin.write(v.tobytes())
 proc.stdin.close();assert proc.wait()==0
if __name__=='__main__':main()
