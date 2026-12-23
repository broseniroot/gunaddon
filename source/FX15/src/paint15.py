"""Independent authored sheets: film folds, asymmetric drifting condensation, disappearing grains. No reference pixels."""
import math,random
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image,ImageDraw,ImageFilter
ROOT=Path(__file__).resolve().parent;P=ROOT/'art';P.mkdir(exist_ok=True)
W,H=768,160;N=12;CW,CH=320,128
def ss(a,b,v):
 t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def gradient(col,hot,peak,a):
 c=np.array(col)[None,None,:]+(np.array(hot)-col)[None,None,:]*np.clip(peak,0,1)[...,None];return Image.fromarray(np.dstack((c,255*np.clip(a,0,1))).astype('uint8'),'RGBA')
def base():
 Y,X=np.mgrid[:H,:W];u=X/(W-1);s=np.clip((u-.125)/.86,0,1)
 # Slight asymmetric fold; straight axis, soft uneven boundaries, very clear far point.
 v=Y-(H-1)/2; wave=(1-s)**.83*(.38*np.sin(11*s+.8)+.28*np.sin(27*s+.2));v-=wave
 w=.38+11.8*(1-s)**1.02;top=-w*(1+.065*np.sin(9*s));bot=w*(.76+.085*np.sin(10*s+.4))
 mask=ss(.102,.137,u)*(1-ss(.98,.996,u));gg=lambda o,sig:np.exp(-.5*((v-o)/np.maximum(.2,sig))**2)
 face=ss(top-w*.34,top+w*.20,v)*(1-ss(bot-w*.3,bot+w*.31,v))
 # Central sheet is slightly brighter near the far tip; folds remain differently lit as they converge.
 fold=gg(top*.52+.12*w*np.sin(12*s),.35+.13*w)*(.18+.08*s)+gg(bot*.15,.4+.16*w)*.09
 soft=gg(0,2*w+.55)*(.10+.05*np.sin(5.4*s))
 veil=(face*(.38+.25*s+.12*np.cos(5*s-v*.075))+fold+soft)*mask
 edges=(gg(top,.62+.04*w)*(.64+.20*s)+gg(bot,.42+.06*w)*(.38+.27*s)+gg(top*.42,.42)*.09*(1-s))
 bloom=(gg(top,3.3+.12*w)*(.19+.14*s)+gg(bot,2.5+.10*w)*.15)
 # Small soft blend at tip; no glow-caps at the opposite near end.
 a=(edges+bloom)*mask;tip=gg(0,.88+1.2*(1-s))*ss(.65,.98,s)*.32
 return gradient([116,170,214],[196,225,249],face*.65+fold+s*.09,veil),gradient([138,186,221],[243,250,255],np.clip(edges+.18,0,1),a+tip*mask)
def fog_cells():
 rng=np.random.default_rng(15047);Y,X=np.mgrid[:CH,:CW];u=X/(CW-1);v=(Y/(CH-1)-.5)
 def noise(z):
  a=gaussian_filter(rng.normal(0,1,(160,360)),z,mode='wrap');return a/(a.std()+1e-8)
 n0,n1,n2,n3=noise(13),noise(5),noise(2),noise(9)
 def sample(n,xx,yy):return map_coordinates(n,[yy,xx],order=1,mode='wrap')
 cs=[]
 for j in range(17):
  cs.append((rng.normal(.170,.074),rng.normal(.10,.20),rng.uniform(.047,.106),rng.uniform(.095,.208),rng.uniform(.16,.48),rng.normal(.016,.018),rng.uniform(-.17,-.07)))
 for fi in range(N):
  t=fi/(N-1);x=X*1.35-14*t;y=Y*1.12+11*t;wr=sample(n3,x*.66-3*t,y*.78+5*t)
  wr2=sample(n0,x*.8+8*t,y*.8-2*t)
  density=np.zeros_like(x,dtype=float)
  for j,(cx,cy,sx,sy,am,vx,vy) in enumerate(cs):
   px=cx+vx*t + .009*np.sin(t*3+j)*t;py=cy+vy*t+.032*np.sin(3*t+.8*j)*t
   dx=(u-px+.006*wr)/((1+.71*t)*sx);dy=(v-py+.028*wr2)/((1+.48*t)*sy)
   density+=am*np.exp(-.5*(dx**2+dy**2))
  lumps=(.72+.19*sample(n0,x,y)+.095*sample(n1,x+3*wr,y+4*wr2)+.047*sample(n2,x+4*t,y+5*t)).clip(.25,1.45)
  fog=(1-np.exp(-density*.82))*lumps
  core=np.exp(-.5*(((u-.169)/(.048+.033*t))**2+((v-.015)/(.13+.08*t))**2))*(1-t)**2
  fog=fog*.93+core*.37
  mask=ss(0,.028,u)*ss(0,.067,Y/(CH-1))*(1-ss(.93,1,Y/(CH-1)))
  yield gradient([117,158,195],[228,243,254],np.clip(density*.16+core*.65,0,1),fog*mask)
def speckles():
 r=random.Random(27047);seeds=[]
 for i in range(900):
  center=r.choice([.15,.28,.37,.51,.66,.72]);s=min(.99,max(0,r.gauss(center,.081))) if r.random()<.55 else r.betavariate(1.22,2.2)
  u=.127+s*.84;v=r.gauss(.011, (.017+.050*(1-s)))*(1 if i%5 else 1.7)
  seeds.append((u,v,r.uniform(-.017,.019)*(1-s),r.gauss(.056,.06)*(1-s*.55),r.random()*.24,r.uniform(.48,1.18),r.uniform(.22,1.0),r.random()*math.tau,s))
 for fi in range(N):
  t=fi/(N-1);im=Image.new('RGBA',(CW*2,CH*2));d=ImageDraw.Draw(im)
  for u,v,dx,dy,birth,death,strength,phase,s in seeds:
   life=(t-birth)/(death-birth)
   if not 0<life<1:continue
   x=(u+dx*t+.004*math.sin(phase+2*t)*t)*CW*2;y=(.5+v+dy*t+.02*t*t+.011*math.sin(phase+4*t)*t)*CH*2
   a=int(180*strength*ss(0,.13,life)*(1-ss(.58,1,life))*(.82+.16*math.sin(phase+4*t)));rx=.40+.85*strength
   d.ellipse([x-rx,y-rx*.71,x+rx,y+rx*.71],fill=(round(152+82*strength),round(195+52*strength),247,a))
  im=im.resize((CW,CH),Image.Resampling.LANCZOS);yield Image.alpha_composite(im.filter(ImageFilter.GaussianBlur(.58)),im)
def main():
 veil,edge=base();veil.save(P/'veil.png',optimize=True);edge.save(P/'edge.png',optimize=True)
 for key,gen in [('mist',fog_cells),('dust',speckles)]:
  atlas=Image.new('RGBA',((CW+4)*4,(CH+4)*3+4))
  for i,im in enumerate(gen()):atlas.paste(im,((i%4)*(CW+4)+2,(i//4)*(CH+4)+2))
  atlas.save(P/(key+'.png'),optimize=True)
if __name__=='__main__':main()
