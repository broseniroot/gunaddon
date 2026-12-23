"""Original translucent film artwork. Four independent straight-alpha layers, no photographic source pixels."""
from pathlib import Path
import numpy as np, json, random, math
from PIL import Image,ImageDraw,ImageFilter
ROOT=Path(__file__).resolve().parent
W,H=768,160
def ss(a,b,u):
 t=np.clip((u-a)/(b-a),0,1);return t*t*(3-2*t)
def expo(x):return np.exp(-np.minimum(110,x))
def paint():
 R=np.random.default_rng(470014);y,x=np.mgrid[:H,:W];u=x/(W-1);v=y-(H-1)/2
 # Image left = near the viewer; the narrow end pointing into the scene is on the right.
 t=np.clip((u-.12)/.86,0,1);mask=ss(.09,.136,u)*(1-ss(.981,.993,u))
 w=.27+11.7*(1-t)**1.03
 wav=(.42*np.sin(u*12.5)+.18*np.sin(27*u+1))*(1-t)
 v=v-wav
 def g(off,width):return expo(.5*((v-off)/np.maximum(width,.26))**2)
 def img(col,a,k=None,col2=None):
  col=np.array(col)[None,None,:];rgb=np.broadcast_to(col,(H,W,3)).copy() if k is None else col+(np.array(col2)-col)*np.clip(k,0,1)[...,None]
  return Image.fromarray(np.uint8(np.dstack((rgb,np.clip(a,0,1)*255)).clip(0,255)),'RGBA')
 edge=1-ss(.73,1.52,np.abs(v)/w)
 # Not a bright axial stripe. The veil is a sheet, brighter at one folded edge and translucent inside.
 cloudtex=.76+.12*np.sin(8.9*u+v*.019)+.09*np.sin(21*t-v*.052)
 veil=(edge*(.50+.21*t)*cloudtex+g(0,w*1.8)*.115)*(1-.17*t)*mask
 fold=(g(w*.37,.4+.16*w)*.12+g(-w*.48,.29+.12*w)*.10)*mask
 vimg=img([125,178,215],veil+fold,edge*.6+t*.12,[210,239,250])
 # Strong edges are separated near the source and almost coincide at the far end.
 top=g(-w,.60+.035*w)*(.59+.22*t);bot=g(w,.64+.043*w)*(.49+.24*t)
 inner=g(w*(-.17+.08*np.sin(u*10)),.38+.04*w)*.18*(1-t*.6)
 soft=(g(-w,1.6+.075*w)+g(w,1.8+.11*w))*.14
 fil=(top+bot+inner+soft)*mask
 fimg=img([142,197,229],fil,np.maximum(top,bot)*1.15+t*.12,[236,251,255])
 # Billowing source cloud; irregular mass offset from the line, never a screen overlay.
 mist=np.zeros((H,W));yy=(y-H*.48);xx=x-W*.125
 for i in range(19):
  ox=R.normal(-10,26)+i*.65;oy=R.normal(-5,17)
  sx=R.uniform(12,36);sy=R.uniform(7,18)
  e=expo(.5*((xx-ox)/sx)**2+.5*((yy-oy)/sy)**2)
  mist+=e*R.uniform(.095,.32)
 fog=(1-np.exp(-mist*1.08))*(.89+.09*np.sin(.073*xx-.092*yy)+.07*np.cos(.15*yy+.05*xx))
 fog+=expo(.5*(xx/43)**2+.5*(yy/13)**2)*.18
 fog*=ss(0,.055,u)*(1-ss(.92,1,u))*ss(0,13,y)*(1-ss(H-14,H-1,y))
 mimg=img([120,163,195],fog,np.clip(fog*.90,0,1),[219,240,251])
 # Motes fall mainly below the plane, occasionally fluttering above the pale contour.
 mot=Image.new('RGBA',(W,H));d=ImageDraw.Draw(mot);rr=random.Random(147)
 for i in range(470):
  t=rr.betavariate(1.5,3.5);u=.13+.84*t
  xx=u*(W-1); yy=(H-1)/2+rr.gauss(3*(1-t),(.8+13*(1-t)**1.23))
  if not (3<yy<H-3):continue
  strength=rr.random()**2*.83+.10
  # Tiny, discontinuous grains rather than hero glitter.
  col=(int(157+79*strength),int(194+54*strength),244,int(15+201*strength*(1-t*.52)))
  d.point((round(xx),round(yy)),fill=col)
  if strength>.74:d.point((round(xx)+1,round(yy)),fill=(*col[:3],int(col[3]*.32)))
 mot=Image.alpha_composite(mot.filter(ImageFilter.GaussianBlur(.8)),mot)
 return {'mist':mimg,'veil':vimg,'edge':fimg,'dust':mot}
def main():
 p=ROOT/'art';p.mkdir(exist_ok=True)
 for k,v in paint().items():v.save(p/(k+'.png'),optimize=True)
if __name__=='__main__':main()
