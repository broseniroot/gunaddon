"""Layered editable material atlases assembled from the actual game region ownership. No external input."""
from design import rifle,optic
from atlas import unwrap
from build_visual import ART,PN
from meshkit import *
from zipfile import ZipFile,ZIP_STORED,ZIP_DEFLATED
import xml.etree.ElementTree as ET
def category(m):
 if m in {'dialprint','ruler','stripes','crest','serial','mag_label','num','reticle','white'}:return '05  Маркировка и сетка'
 if m in {'front_glass','back_glass'}:return '04  Стекло'
 if m in {'cloth_tab','check','rubber','ribber','poly','cheek','knurl','sleeve'}:return '03  Резина, полимер, ткань'
 if m in {'brushed','steel','silver','screw','black','heel','groove','magazine'}:return '02  Металл и соединения'
 return '01  Наружное покрытие'
def rawpng(im):
 b=io.BytesIO();im.save(b,'PNG',optimize=True);return b.getvalue()
def main():
 for d,t,n in [(rifle(),'gun','polaris'),(optic(),'attachment','sever24')]:
    sz,co=unwrap(d);cats=sorted({'00  Межостровные поля'}|{category(i[7])for i in co});own=np.zeros((sz,sz),np.uint8)
    for x,y,W,H,k,lab,c,m,face in co:own[y-1:y+H+1,x-1:x+W+1]=cats.index(category(m))
    doc=ET.Element('image',{'version':'0.0.3','w':str(sz),'h':str(sz),'name':n});stack=ET.SubElement(doc,'stack');p=ART/'sources'/(n+'-materials.ora')
    with ZipFile(p,'w',compression=ZIP_DEFLATED) as zz:
       zz.writestr('mimetype',b'image/openraster',compress_type=ZIP_STORED)
       for sid,(label,suf) in enumerate([('03  Полярная ночь','_night'),('02  Тайга','_taiga'),('01  Графит','')]):
          im=Image.open(PN/'textures'/t/'uv'/(n+suf+'.png')).convert('RGBA'); pix=np.asarray(im);attrs={'name':label,'opacity':'1.0','visibility':'visible' if not suf else 'hidden','isolation':'isolate','composite-op':'svg:src-over'};grp=ET.SubElement(stack,'stack',attrs)
          comp=Image.new('RGBA',(sz,sz))
          for i in range(len(cats)-1,-1,-1):
             if not np.any(own==i):continue
             layer=np.array(pix);layer[own!=i]=0;li=Image.fromarray(layer);comp=Image.alpha_composite(comp,li);fn=f'data/{sid}-{i}.png';zz.writestr(fn,rawpng(li))
             ET.SubElement(grp,'layer',{'name':cats[i],'src':fn,'opacity':'1.0','visibility':'visible','x':'0','y':'0','composite-op':'svg:src-over'})
          # Alpha-zero pixels may carry padding RGB in the renderer but are visually equivalent.
          mask=pix[:,:,3]>0;assert np.array_equal(np.asarray(comp)[mask],pix[mask])
          if not suf:
             zz.writestr('mergedimage.png',rawpng(im));thumb=im.copy();thumb.thumbnail((256,256));zz.writestr('Thumbnails/thumbnail.png',rawpng(thumb))
       zz.writestr('stack.xml',ET.tostring(doc,encoding='utf-8',xml_declaration=True))
    print(p.name,p.stat().st_size)
def bb():
 from build_visual import save
 for d,t,n in [(rifle(),'gun','polaris'),(optic(),'attachment','sever24')]:
    g=json.loads((PN/'geo_models'/t/(n+'_geo.json')).read_text());ts=[PN/'textures'/t/'uv'/(n+x+'.png')for x in ('','_taiga','_night')];an=json.loads((PN/'animations/polaris.animation.json').read_text())if t=='gun' else None
    save(ART/'sources'/(n+'.bbmodel'),to_bbmodel(g,ts,n,d.labels,an))
if __name__=='__main__':main();bb()
