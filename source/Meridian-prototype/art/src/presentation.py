"""Document actual Meridian artwork in a warm paper studio. These are not game screenshots."""
from meridian_gallery import *
from PIL import ImageOps
def bipod():
    bg=canvas(1428,675);text(bg,35,24,'KORDON PRECISION   /   MERIDIAN',15,ACC,True);text(bg,33,54,'Два положения опоры',34,F0,True); clip=build()['animations']['bipod_deploy']
    for i,(t,nam) in enumerate([(0.,'01   Сложены'),(.58,'02   Разложены')]):
        pose=at(clip,t); x=28+i*708;raw=renderer((-.88,.24,-.35),(687,265),'graphite',pose,.92,[0,4.27,-6.13],70);lay(bg,raw,(x,101));text(bg,x+17,364,nam,20,ACC,True)
        close=renderer((-.41,.24,-1),(685,182),'graphite',pose,.90,[0,2.4,-14.92],38);lay(bg,close,(x,408))
    ImageDraw.Draw(bg).line((715,120,715,583),fill='#b1ad9f');text(bg,42,631,'Две позиции одной анимации. На обоих кадрах показаны ноги самой игровой модели.',17,F1)
    bg.convert('RGB').save(OUT/'10-meridian-support.png',optimize=True)
def studio():
    q=Image.open(ART/'work/cycles-model.png').convert('RGBA')
    bg=canvas(1400,716);q.thumbnail((1300,530),Image.Resampling.LANCZOS);lay(bg,q,((1400-q.width)//2,(716-q.height)//2+10))
    text(bg,42,26,'KORDON PRECISION    /    СОБСТВЕННАЯ 3D-МОДЕЛЬ',15,ACC,True);text(bg,40,57,'Полярис  /  Меридиан',36,F0,True);text(bg,1355,65,'ГРАФИТ   ·   BLENDER CYCLES',15,F1,anchor='ra')
    text(bg,45,650,'Фасочная оптика со смещённым поясом, матовая эмаль и медная линия.',18,F1);text(bg,1356,673,'Студийный рендер, не скриншот игры.',12,F1,anchor='ra')
    bg.convert('RGB').save(OUT/'12-meridian-cycles.png',optimize=True)
def sheet():
    files=sorted(p for p in OUT.glob('[0-9][0-9]-*.png')if not p.name.startswith('00-')); thumb=(427,208); cols=3;rows=math.ceil(len(files)/3)
    im=canvas(1316,115+rows*221);text(im,26,22,'KORDON PRECISION   /   «МЕРИДИАН»',24,F0,True);text(im,27,60,'Фактические меши и авторские текстуры · не игровые скриншоты',16,F1)
    for i,p in enumerate(files):
        x=12+(i%3)*435;y=97+(i//3)*221;source=Image.open(p).convert('RGB');source.thumbnail(thumb,Image.Resampling.LANCZOS);im.paste(source,(x+(427-source.width)//2,y));ImageDraw.Draw(im).rectangle((x,y,x+426,y+208),outline='#cbc5b8',width=1)
    im.convert('RGB').save(OUT/'INDEX-Ракурсы.jpg',quality=92)
if __name__=='__main__':
    import sys
    if len(sys.argv)>1 and sys.argv[1]=='--finish':studio();sheet()
    else:bipod()
