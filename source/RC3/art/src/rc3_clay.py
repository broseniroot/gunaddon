"""Neutral clay silhouette of the shipped RC3. Keeps alpha-cut openings, never copies reference pixels."""
from build import *
from PIL import Image
p=np.asarray(Image.open(PACK/'textures/gun/uv/polaris.png').convert('RGBA'));arr=np.empty_like(p);arr[:,:,:3]=[143,146,149];arr[:,:,3]=p[:,:,3]
fs=compose(getg('needle',False,False),Image.fromarray(arr),'needle');v=render(fs,(1,.055,-.08),(1254,385),.94,ss=2,shadow=True)
simple_plate(v,PRE/'A-01-047-grey-actual.png','047   /   A · SILHOUETTE     |     ORTHOGRAPHIC CLAY')
