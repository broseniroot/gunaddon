"""Polaris / Eclipse VFX — original straight-alpha art, seeded and editable; no input photos are redistributed."""
import numpy as np, random, math, io, json, zipfile, hashlib
from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path
P=Path(__file__).resolve().parent
PX=(1024,104)
def st(a,b,x):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def ribbon():
 W,H=PX;y,x=np.mgrid[:H,:W].astype('f');u=x/(W-1);v=y-H/2
 # Transparent, tapering scratched tail. Head is long and fine, not a glowing pellet.
 rng=np.random.default_rng(81047)
 broad=np.interp(np.arange(W),np.arange(0,W+100,48),rng.uniform(.35,1, len(np.arange(0,W+100,48))))[None,:]
 medium=np.interp(np.arange(W),np.arange(0,W+100,11),rng.uniform(.2,1,len(np.arange(0,W+100,11))))[None,:]
 fogwidth=1+15*(1-u)**1.5;density=st(0,.30,u)*(1-.32*u)*st(1.,.975,u)
 head=1+0.31*np.sin(u*np.pi)
 center=1.22/(1+np.exp(4*(u-.985)))*head
 g=lambda offset,w: np.exp(-.5*((v-offset)/np.maximum(.18,w))**2)
 core=g(0,center)*(.06+.90*st(.21,.85,u))*(st(1,.994,u))
 halo=g(0,3.6+2.7*(1-u))*(.15+.25*u)*st(0,.36,u)*st(1,.974,u)
 fog=g(-.70*np.sin(u*19)-.6,fogwidth)*(.08+.13*broad)*density
 threads=np.zeros_like(x)
 for j in range(14):
  o=rng.normal()*3+np.sin(u*(j+4)*2+rng.random()*8)*(1-u)*rng.uniform(.1,5)
  threads+=g(o,.4+rng.random()*.55)*(.02+.07*rng.random())*density*(.3+medium*.7)
 a=1-(1-np.clip(core,0,.98))*(1-halo)*(1-fog)*(1-np.clip(threads,0,.3))
 a*=st(0,.12,u)
 rgb=np.zeros((H,W,3));lum=np.clip(core*1.1+halo*.55,0,1)
 cold=np.array([124,171,205]);hot=np.array([242,251,255])
 rgb[:]=cold+(hot-cold)*lum[...,None]
 im=Image.fromarray(np.uint8(np.dstack((rgb,a*255)).clip(0,255)),'RGBA')
 motes=Image.new('RGBA',(W,H));d=ImageDraw.Draw(motes);rr=random.Random(47)
 for _ in range(730):
  f=rr.betavariate(2.5,5.7);cx=int(f*W);cy=int(H/2+rr.gauss(0,2.4+(1-f)*14))
  if cy<2 or cy>H-3:continue
  power=rr.random()**2;alpha=int((22+151*power)*min(1,f*8));size=1 if power<.83 else 2
  d.line((cx,cy,cx+size,cy),fill=(int(178+62*power),int(209+39*power),252,alpha),width=1)
 im=Image.alpha_composite(im,motes);im=Image.alpha_composite(motes.filter(ImageFilter.GaussianBlur(1.2)),im)
 return im
def model():
 # Locked face parity: rendered +z points aft; east maps u=0 to the tail, u=W to the head. West reversed.
 w,h=PX;right={'uv':[0,0],'uv_size':[w,h]};left={'uv':[w,0],'uv_size':[-w,h]}
 cubes=[]
 for rot in (0,60,120):
  # A broad but transparent canvas; only the narrow central filament is opaque.
  q={'origin':[-.006,-6,0],'size':[.012,12,118],'uv':{'east':left,'west':right}}
  if rot:q.update({'pivot':[0,0,0],'rotation':[0,0,rot]})
  cubes.append(q)
 return {'format_version':'1.12.0','minecraft:geometry':[{'description':{'identifier':'geometry.kordon_precision.eclipse_frost_thread','texture_width':w,'texture_height':h,'visible_bounds_width':16,'visible_bounds_height':2,'visible_bounds_offset':[0,0,0]},'bones':[{'name':'root','pivot':[0,0,0],'cubes':cubes}]}]}
def png(im):
 f=io.BytesIO();im.save(f,format='PNG',optimize=True);return f.getvalue()
def main():
 out=P/'art';out.mkdir(exist_ok=True);(out/'eclipse_frost_thread.png').write_bytes(png(ribbon()));(out/'eclipse_frost_thread.json').write_text(json.dumps(model(),separators=(',',':')))
if __name__=='__main__':main()
