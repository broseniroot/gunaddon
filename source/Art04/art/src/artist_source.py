"""OpenRaster edit sources constructed WITHOUT changing in-game bytes; exact flattened equality is enforced."""
from build import *
from xml.etree import ElementTree as Q
import io,zipfile
from mark047 import LABELS
def bytes_png(im):
 f=io.BytesIO();im.save(f,'PNG',optimize=True);return f.getvalue()
def main():
 out=ROOT/'sources/editable-textures';out.mkdir(exist_ok=True);stacks=[]
 for name,(suff,*_)in SKINS.items():
  original=Image.open(PACK/('textures/gun/uv/polaris'+suff+'.png')).convert('RGBA');v=np.asarray(original);yy,xx=np.mgrid[0:512,0:512]
  M=np.zeros((512,512),np.uint8);M[(yy>=165)&(yy<330)]=1;M[(yy>=332)&(yy<472)]=2;M[(yy>=477)]=3;M[((yy>=416)&(yy<=472)&(xx<227))|((yy>=411)&(yy<476)&(xx>=397)&(xx<=464))]=4
  for *_,(x,y,w,h) in LABELS:M[y-1:y+h+1,x-1:x+w+1]=5
  M[167:226,419:511]=6
  stacknames=['Керамические панели, заводские маски и износ','Графит, рукоятка, резиновые поверхности','Материалы и технические образцы','Октагональные вставки и декоративные навершия','Янтарное стекло, три пиктограммы и сетка','Отдельная печать, маркировки, серийный номер','Экран: пустое стекло для трёх нативных строк']
  layers=[]
  for i,lab in enumerate(stacknames):
   arr=np.zeros(v.shape,np.uint8);keep=M==i;arr[keep]=v[keep];layers.append(Image.fromarray(arr))
  comp=Image.new('RGBA',original.size)
  for l in layers:comp.alpha_composite(l)
  assert np.array_equal(np.asarray(comp)[...,3],v[...,3]) and np.array_equal(np.asarray(comp)[v[...,3]>0],v[v[...,3]>0])
  r=Q.Element('image',{'w':'512','h':'512','name':'Polaris 047 / '+name,'version':'0.0.3','color-mode':'RGBA'});s=Q.SubElement(r,'stack')
  for i in reversed(range(len(layers))):Q.SubElement(s,'layer',{ 'name':stacknames[i],'src':f'data/{i}.png','x':'0','y':'0','opacity':'1.0','composite-op':'svg:src-over','visibility':'visible'})
  f=out/('Polaris047'+suff+'.ora')
  with zipfile.ZipFile(f,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
   z.writestr('mimetype','image/openraster',compress_type=zipfile.ZIP_STORED);z.writestr('stack.xml',Q.tostring(r,encoding='utf-8',xml_declaration=True));z.writestr('mergedimage.png',bytes_png(original))
   for i,l in enumerate(layers):z.writestr(f'data/{i}.png',bytes_png(l))
   z.writestr('Thumbnails/thumbnail.png',bytes_png(original.resize((128,128),Image.Resampling.LANCZOS)))
  stacks.append({'skin':name,'layers':len(layers),'merged_visible_rgba_exact':True,'file':f.name})
 dump(ROOT/'tests/openraster.json',stacks)
if __name__=='__main__':main()
