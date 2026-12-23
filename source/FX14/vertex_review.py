"""CPU projection of vertex batches captured from production Java (not a game screenshot).
Uses the vanilla entity_no_outline fragment alpha blend (without a 0.1 cutoff). Depth and actual GPU are not simulated."""
import csv, numpy as np
from collections import defaultdict
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from preview import room,font
P=Path(__file__).resolve().parent;out=P.parent/'out'
def main():
 capture=defaultdict(list)
 with open(out/'render-vertices.csv') as f:
  for tick,key,*vals in csv.reader(f):capture[int(tick),key].append(tuple(map(float,vals)))
 layers=['mist','veil','edge','dust'];textures={key:Image.open(P/'art'/(key+'.png')).convert('RGBA') for key in layers}
 bg=room();panel=Image.new('RGB',(894,485),(9,19,27));pd=ImageDraw.Draw(panel);pd.text((17,8),'FX14  /  ГЕОМЕТРИЯ ИЗ РЕНДЕРА 1.20.1',font=font(17),fill='white')
 samples=(1,6,15,55)
 for ix,t in enumerate(samples):
  base=bg.copy();xo,yo=470,233;focal=450
  for key in layers:
   verts=capture[t,key];im=textures[key]
   for j in range(0,len(verts),4):
    vs=np.array(verts[j:j+4]);z=vs[:,2];dst=np.stack((xo-focal*vs[:,0]/z,yo-focal*vs[:,1]/z),axis=1);uvs=vs[:,3:5]*np.array(im.size)
    x0,y0=np.floor(dst.min(axis=0)).astype(int)-1;x1,y1=np.ceil(dst.max(axis=0)).astype(int)+1;w,h=x1-x0,y1-y0
    if w<2 or h<2:continue
    dst=dst-[x0,y0]
    A=[];B=[]
    for (x,y),(u,v) in zip(dst,uvs):
     A.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]);B.extend([u,v])
    mat=np.linalg.solve(A,B);tile=im.transform((w,h),Image.Transform.PERSPECTIVE,mat,Image.Resampling.BICUBIC);a=np.array(tile.getchannel('A'),dtype=float)*vs[0,5]
    # Unity mask per quad; split sprite must not draw either neighbouring half twice.
    Y,X=np.mgrid[:h,:w];X=X+.5;Y=Y+.5;den=mat[6]*X+mat[7]*Y+1;U=(mat[0]*X+mat[1]*Y+mat[2])/den;V=(mat[3]*X+mat[4]*Y+mat[5])/den; lo=uvs.min(axis=0);hi=uvs.max(axis=0);a*=(U>=lo[0])&(U<hi[0])&(V>=lo[1])&(V<hi[1])
    tile.putalpha(Image.fromarray(a.clip(0,255).astype('uint8')));base.alpha_composite(tile,(x0,y0))
  crop=base.crop((422,221,668,337)).resize((432,204),Image.Resampling.LANCZOS)
  col,row=ix%2,ix//2;panel.paste(crop,(9+col*442,36+row*207));pd.text((20+col*442,42+row*207),f'{t/20:.2f} с',font=font(14),fill=(207,227,240))
 pd.text((18,457),'ЧИСЛЕННАЯ ПРОЕКЦИЯ ВЕРШИН JAVA    /    НЕ СКРИНШОТ MINECRAFT',font=font(13),fill=(176,200,217))
 panel.save(out/'Polaris-Eclipse-FX14-Renderer.jpg',quality=94)
if __name__=='__main__':main()
