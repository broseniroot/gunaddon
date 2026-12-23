"""Offline artistic turntable. Uses the two poses from the verified TaCZ meshes, not a third-party viewer."""
from meridian_gallery import *
import base64,json,io
def b64(buf):return base64.b64encode(buf).decode()
def main():
 f0=face_list('graphite');f1=face_list('graphite',pose=at(build()['animations']['bipod_deploy'],.58));stream=[]
 for (a,n,uv,tex,k),(b,m,uv2,tx2,k2) in zip(f0,f1,strict=True):
    assert k==k2 and uv==uv2;X,Y=uv['uv'];U,V=uv['uv_size'];ww,hh=tex.shape[1],tex.shape[0];coords=((X,Y),(X+U,Y),(X+U,Y+V),(X,Y+V))
    for i in (0,1,2,0,2,3):stream.extend([*a[i],*b[i],*n,*m,coords[i][0]/ww,coords[i][1]/hh,1. if k.startswith('scope/')else 0.])
 data=b64(np.asarray(stream,dtype='<f4').tobytes());textures=[[b64((PN/'textures'/kind/'uv'/(name+s+'.png')).read_bytes())for kind,name in [('gun','polaris'),('attachment','sever24')]]for s in ('','_taiga','_night')]
 thumb=Image.open(OUT/'00-Meridian-verification.jpg').convert('RGB');thumb.thumbnail((990,620),Image.Resampling.LANCZOS);q=io.BytesIO();thumb.save(q,'JPEG',quality=82)
 base=(Path(__file__).with_name('viewer-template.txt')).read_text().replace('@@DATA@@',data).replace('@@PNG@@',json.dumps(textures,separators=(',',':'))).replace('@@BASELINE@@',b64(q.getvalue()))
 path=OUT/'Meridian-3D.html';path.write_text(base);print(len(data),len(stream)//15,'vertices',path.stat().st_size)
if __name__=='__main__':main()
