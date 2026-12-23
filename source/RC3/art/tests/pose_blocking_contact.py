from pathlib import Path
import sys,numpy as np
D=Path(__file__).resolve().parents[1];sys.path.insert(0,str(D/'src'));from rc3_action_reel import *
load_data(D/'work/native-poses-rc3.json');eye,look=first('native');rows=[]
def shift(fs,oldrot,oldpos,rr,tt):
 p=p3(410,275,0);Q=rotation(rr)@rotation(oldrot).T
 return [((w-p-oldpos)@Q.T+p+tt,Q@n,uv,tex,k)for w,n,uv,tex,k in fs]
for clip,t,poses in [('inspect_standard',1.7,[([-5,-55,6],[-10.5,1.0,-5]),([6,-69,8],[-14,0,-9]),([3,-58,14],[-10.8,.85,-5.2]),([9,62,-17],[7.5,4,-9])]),('reload_tactical',1.45,[([4,-36,-6],[-5.5,1.4,-3]),([3,-49,-1],[-7.5,1.8,-5.1]),([0,42,-10],[5,4.0,-6.5]),([4,62,-17],[9,4,-9])])]:
 f=rig('needle','object',clip,t,False,supported=False)+skins(rr(clip,t),False);q=sample(clip,t).get('root',{});p=q.get('position',np.zeros(3));r=q.get('rotation',[0,0,0])
 row=Image.new('RGB',(400*4,250),(224,225,216));d=ImageDraw.Draw(row)
 for j,(R,T)in enumerate(poses):
  fs=shift(f,r,p,R,T);im=ImageOps.mirror(perspective(fs,eye,look,(398,220),76));v=bg(im.size);v.paste(im,mask=im);row.paste(v,(j*400,23));d.text((j*400+5,5),clip+str(R),font=ff(12,True),fill=(43,55,49))
 rows.append(row)
out=Image.new('RGB',(1600,500));[out.paste(im,(0,250*i))for i,im in enumerate(rows)];out.save(D/'work'/'blocking-options.jpg',quality=91)
