"""Private user-reference comparison. Supply the reference filename explicitly; it is never included in the source/release."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,io,json,sys,hashlib
P=Path(__file__).resolve().parent;W=P.parent/'work';O=P.parent/'out';ref=Path(sys.argv[1]);film=Path(sys.argv[2]) if len(sys.argv)>2 else O/'Polaris-Eclipse-FX15-Film.mp4'
fontfile='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';font=lambda s:ImageFont.truetype(fontfile,s)
def frame(f,n):
 d=subprocess.check_output(['ffmpeg','-v','error','-threads','1','-ss',str(n/24+0.00005),'-i',str(f),'-frames:v','1','-f','image2pipe','-c:v','png','-threads','1','-']);return Image.open(io.BytesIO(d)).convert('RGB')
def sheet():
 im=Image.new('RGB',(1440,1106),(16,22,29));d=ImageDraw.Draw(im);d.text((35,20),'ПОЛЯРИС   /   ЗАТМЕНИЕ',font=font(35),fill=(229,235,237));d.text((37,70),'Сверка оптического следа · три фазы от момента появления',font=font(19),fill=(160,179,195))
 d.text((40,119),'01   /   ВИДЕОРЕФЕРЕНС',font=font(17),fill=(224,198,158));d.text((733,119),'02   /   FX15 · СТУДИЙНЫЙ РЕНДЕР',font=font(17),fill=(194,220,235))
 for row,(r,s,lab) in enumerate([(25,26,'A  /  Облако у начала следа'),(42,43,'B  /  Полупрозрачная лента и частицы'),(82,83,'C  /  Две оставшиеся нити')]):
  y=154+row*307
  for ci,(src,n) in enumerate([(ref,r),(film,s)]):
   a=frame(src,n);ww,hh=a.size;roi=(int(ww*.35),int(hh*.405),int(ww*.743),int(hh*.6815));a=a.crop(roi).resize((672,266),Image.Resampling.LANCZOS);im.paste(a,(39+ci*693,y))
  d.text((40,y+271),lab,font=font(14),fill=(177,188,198))
 d.line((39,1081,1404,1081),fill=(60,74,87),width=1);im.save(O/'Polaris-Eclipse-FX15-Comparison.jpg',quality=93,optimize=True)
if __name__=='__main__':sheet()
