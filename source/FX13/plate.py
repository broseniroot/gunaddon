"""Black studio plate for comparing the exported texture's axis, tint, tail and end against refs 1/4."""
from preview import *
def run():
 tex=Image.open(P/'art/eclipse_frost_thread.png').convert('RGBA')
 im=Image.new('RGBA',(W,H),(3,7,12,255));smear(im,tex,(39,508),(1218,207))
 d=ImageDraw.Draw(im);d.text((45,43),'E C L I P S E    /    0 4 7',font=font(18,True),fill=(224,230,235));d.text((46,77),'ОПТИЧЕСКИЙ СЛЕД   ·   FX13',font=font(15),fill=(143,164,181));d.text((46,H-45),'ФАКТИЧЕСКАЯ ТЕКСТУРА  /  СТУДИЙНЫЙ ПРОСМОТР',font=font(14),fill=(141,156,166))
 im.convert('RGB').save(P.parent/'out'/'Polaris-Eclipse-FX13-Thread.jpg',quality=95)
if __name__=='__main__':run()
