"""Studio review of the exported artwork, in the source-film orientation. No scene pixels borrowed."""
from paint import *
import subprocess
from PIL import ImageFont
O=ROOT.parent/'out';O.mkdir(exist_ok=True);WIDTH,HEIGHT=1024,576
T=json.loads((ROOT/'time.json').read_text())
def font(n):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
def envelope(t,keys):
 a,b,c,d=keys;return float(ss(a,b,t)*(1-ss(c,d,t)))
def room():
 Y,X=np.mgrid[:HEIGHT,:WIDTH];cx,cy=420,240
 base=np.zeros((HEIGHT,WIDTH,3));v=(Y-cy)/HEIGHT
 light=.3+.36*np.exp(-((X-cx)/335)**2-((Y-cy)/270)**2)
 for i,c in enumerate((33,48,62)):base[...,i]=5+c*light
 r=Image.fromarray(base.astype('uint8')).convert('RGBA');d=ImageDraw.Draw(r)
 # Matte architecture, not the reference footage.
 d.polygon([(0,0),(165,0),(cx-43,cy-17),(cx-43,cy+32),(0,464)],fill=(19,31,41,255))
 d.polygon([(1024,0),(850,0),(cx+96,cy-20),(cx+96,cy+35),(1024,484)],fill=(21,32,43,255))
 d.polygon([(0,464),(cx-43,cy+32),(cx+96,cy+35),(1024,484),(1024,576),(0,576)],fill=(29,44,55,255))
 g=Image.new('RGBA',r.size);b=ImageDraw.Draw(g)
 for x in (60,150,233,301):
  yy=cy+(x-cx)*.47;b.line((x,yy,x,cy+31+(cx-43-x)*.48),fill=(30,46,57),width=4)
  b.line((x,yy+2,x+34,yy+18),fill=(120,153,172),width=2)
 b.line((845,0,cx+126,cy-37),fill=(117,149,173),width=2)
 r=Image.alpha_composite(r,g.filter(ImageFilter.GaussianBlur(6)));r=Image.alpha_composite(r,g)
 r=r.filter(ImageFilter.GaussianBlur(1.2));d=ImageDraw.Draw(r)
 d.text((31,22),'ПОЛЯРИС   /   ЗАТМЕНИЕ',font=font(21),fill=(213,227,235));d.text((32,50),'FX14    ·    Студийный предпросмотр',font=font(15),fill=(136,157,171))
 d.text((31,537),'ИСХОДНЫЕ ТЕКСТУРЫ ЭФФЕКТА     /     НЕ ЗАПИСЬ ИЗ MINECRAFT',font=font(13),fill=(153,172,187))
 return r
def render(base,imgs,t):
 out=base.copy();start=np.array([811.,418.]);end=np.array([399.,218.]);aa=(end-start)/.865;orig=start-.125*aa
 dx,dy=aa;L=np.linalg.norm(aa);th=L*.44
 ox,oy=orig
 # project individual transparent plates into the same geometry as the game-native world effect
 nx,ny=-dy/L,dx/L
 # v positive is down the screen, even when orientation is up and left
 if ny<0:nx,ny=-nx,-ny
 for k in ('mist','veil','edge','dust'):
  a=envelope(t,T[k])
  if a<=0:continue
  im=imgs[k]
  drift=0 if k!='dust' else max(0,t-.1)*1.9
  shift=-min(6,t*7) if k=='mist' else drift
  scale=1+(.11*min(t,1) if k in ('mist','dust') else 0); q=H/(th*scale)
  off=oy+shift
  # Trim stage rather than transforming full frame.
  left,top=266,115;box=(680,406);fx,fy=left-ox,top-off
  coef=(dx*W/L**2,dy*W/L**2,(fx*dx+fy*dy)*W/L**2,nx*q,ny*q,H/2+(fx*nx+fy*ny)*q)
  tile=im.transform(box,Image.Transform.AFFINE,coef,Image.Resampling.BICUBIC);tile.putalpha(tile.getchannel('A').point(lambda n:n*a));out.alpha_composite(tile,(left,top))
 return out.convert('RGB')
def main():
 imgs={k:Image.open(ROOT/'art'/(k+'.png')).convert('RGBA') for k in T};bg=room();name='Polaris-Eclipse-FX14'
 render(bg,imgs,.24).save(O/(name+'.jpg'),quality=94)
 strips=Image.new('RGB',(948,4*145+43),(12,20,29));d=ImageDraw.Draw(strips);d.text((18,10),'ЗАТМЕНИЕ  /  FX14     РАСПАД ЛЕНТЫ',font=font(17),fill='white')
 for i,(t,n) in enumerate([(.11,'01  /  ИМПУЛЬС'),(.68,'02  /  ВЗВЕСЬ'),(1.82,'03  /  ПОСЛЕСВЕЧЕНИЕ'),(2.70,'04  /  ДВЕ НИТИ')]):
  c=render(bg,imgs,t).crop((360,192,872,466)).resize((265,142),Image.Resampling.LANCZOS)
  strips.paste(c,(12,i*145+40));d.text((300,70+i*145),n,font=font(20),fill=(211,230,241))
 strips.crop((0,0,630,strips.height)).save(O/(name+'-Phases.jpg'),quality=94)
 fps=24
 proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{WIDTH}x{HEIGHT}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(O/(name+'.mp4'))],stdin=subprocess.PIPE)
 for i in range(118):proc.stdin.write(render(bg,imgs,i/fps-.63).tobytes())
 proc.stdin.close();assert proc.wait()==0
if __name__=='__main__':main()
