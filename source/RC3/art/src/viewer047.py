"""Portable self-contained WebGL preview generated from the same three native meshes/atlases loaded in TaCZ."""
from build import *
import base64,io
def b64(b):return base64.b64encode(b).decode()
def main():
 payload=[];tn=[]
 for mode in ('needle','echo','eclipse'):
  t=Image.open(PACK/'textures/gun/uv/polaris.png');fs=compose(getg(mode),t,mode);stream=[]
  for w,n,uv,tx,k in fs:
   X,Y=uv['uv'];U,V=uv['uv_size'];co=np.array([(X,Y),(X+U,Y),(X+U,Y+V),(X,Y+V)]);ix=[0,1,2,0,2,3]
   for j in ix:stream.append([*(w[j]*480),*(n*30000),*(co[j]*48)])
  vals=np.asarray(stream,float);assert abs(vals).max()<32768
  payload.append(b64(np.rint(vals).astype('<i2').tobytes()));tn.append(len(stream)//3)
 tex=[b64((PACK/('textures/gun/uv/polaris'+sf+'.png')).read_bytes())for sf,*_ in SKINS.values()]
 im=Image.open(PRE/'04-three-quarter.jpg');im.thumbnail((1000,540));b=io.BytesIO();im.save(b,'JPEG',quality=85)
 out=Path(__file__).with_name('viewer047.template.html').read_text().replace('@@DATA@@',json.dumps(payload)).replace('@@TEX@@',json.dumps(tex)).replace('@@FALL@@',b64(b.getvalue())).replace('@@TRIS@@',str(tn[0]))
 target=PRE/'Polaris-047-3D.html';target.write_text(out);print('viewer',target.stat().st_size,tn)
if __name__=='__main__':main()
