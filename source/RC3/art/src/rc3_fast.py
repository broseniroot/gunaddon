"""Runtime compiler uses only our own preview-only C source; nothing native is needed by Minecraft."""
import numpy as np,ctypes as C,subprocess
from pathlib import Path
from PIL import Image
from raster import basis
D=Path(__file__).resolve().parents[1];SO=D/'work/rc3-raster.so';SRC=Path(__file__).with_name('rc3_raster.c')
if not SO.exists() or SO.stat().st_mtime<SRC.stat().st_mtime:subprocess.run(['cc','-O3','-fPIC','-shared',str(SRC),'-lm','-o',str(SO)],check=True)
lib=C.CDLL(str(SO));fn=lib.quads;I,P=C.c_int,C.c_void_p;fn.argtypes=[I,I,I,I,P,P,P,P,P,P,I,I,P,I,I,P];fn.restype=None
def arrays(fs):
 t0=fs[0][3];t1=next((f[3]for f in fs if f[3] is not t0),t0);return [np.ascontiguousarray([f[0]for f in fs],float),np.ascontiguousarray([f[1]for f in fs],float),np.ascontiguousarray([f[2]['uv']+f[2]['uv_size']for f in fs],float),np.ascontiguousarray([0 if f[3] is t0 else 1 for f in fs],np.uint8),np.ascontiguousarray(t0),np.ascontiguousarray(t1)]
def frame(ar,S,v,origin,scale,persp):
 if persp:
  fw=np.asarray(v,float);fw/=np.linalg.norm(fw);rt=np.cross(fw,[0.,1.,0.]);rt/=np.linalg.norm(rt);up=np.cross(rt,fw)
 else:rt,up,fw=basis(v)
 cm=np.ascontiguousarray(np.r_[rt,up,fw,origin,scale],dtype=float);w,h=S;A=np.zeros((h,w,4),np.uint8);a,b,c,d,t,x=ar;pointer=lambda o:o.ctypes.data
 fn(len(a),w,h,int(persp),pointer(cm),pointer(a),pointer(b),pointer(c),pointer(d),pointer(t),t.shape[1],t.shape[0],pointer(x),x.shape[1],x.shape[0],pointer(A));return Image.fromarray(A)
