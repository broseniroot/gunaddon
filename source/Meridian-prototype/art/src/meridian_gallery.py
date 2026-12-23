"""Light warm review set; all shaded renders and silhouette chips use actual Bedrock vertices, UV and bones."""
from pathlib import Path
import argparse
import preview as pv
from preview import *
from proof_gallery import at
from motion import build
F0='#222927';F1='#525852';ACC='#925f41';WHT='#f0ece3'
def canvas(w,h):
    y,x=np.mgrid[:h,:w];g=.94*np.exp(-(((x-w*.56)/(w*.7))**2+((y-h*.32)/(h*.82))**2));col=[np.interp(g,[0,1],[b,c]) for b,c in ((211,239),(207,235),(197,226))]
    rgb=np.dstack(col);return Image.fromarray(np.uint8(np.clip(rgb+np.random.default_rng(9).normal(0,.56,(h,w,1)),0,255))).convert('RGBA')
def text(q,x,y,s,size,fill=F0,bold=False,anchor='la'):
    ImageDraw.Draw(q).text((x,y),s,font=font('-Bold'if bold else '',size),fill=fill,anchor=anchor)
def mono(raw,color='#29302e'):
    c=Image.new('RGBA',raw.size,color);c.putalpha(raw.getchannel('A'));return c
def lay(bg,im,xy,shade=True):
    if shade:
        a=im.getchannel('A').filter(ImageFilter.GaussianBlur(6)).point(lambda p:int(.16*p));sh=Image.new('RGBA',im.size,(46,36,27,0));sh.putalpha(a);bg.alpha_composite(sh,(xy[0]+2,xy[1]+7))
    bg.alpha_composite(im,xy)
def renderer(view,size,skin='graphite',pose=None,fit=.92,center=None,span=None,shadow=True):
    return render(face_list(skin,pose=pose),view,size,fit,center,span,ss=1,shadow=shadow)
def small(raw,size,angle=0):
    q=raw.crop(raw.getchannel('A').getbbox())
    if angle:q=q.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    q.thumbnail(size,Image.Resampling.LANCZOS);return q
def baseline_faces(path):
    old=pv.PN;pv.PN=Path(path)
    try:return pv.face_list('graphite')
    finally:pv.PN=old
def hero(thumb=None):
    w,h=1320,760;bg=canvas(w,h);text(bg,40,24,'KORDON PRECISION',17,ACC,True);text(bg,40,56,'«Полярис»  /  Меридиан',39,F0,True);text(bg,w-38,60,'02   ·   МАКЕТ ИГРОВОЙ МОДЕЛИ',15,F1,anchor='ra')
    v1=(-1,.015,0);v2=(-.91,.35,-.34);l=renderer(v1,(1152,291),fit=.94);a=renderer(v2,(1080,276),fit=.92)
    lay(bg,l,(77,96)); bg.getpixel((20,20));text(bg,42,357,'01',15,ACC,True);text(bg,82,356,'Левый профиль',16,F1)
    ImageDraw.Draw(bg).line((40,389,1278,389),fill='#c2bfb5',width=1)
    lay(bg,a,(86,391));text(bg,42,655,'02',15,ACC,True);text(bg,82,654,'Три четверти · реальная геометрия и текстуры',16,F1)
    thumbim=small(mono(l), (76,31)); ImageDraw.Draw(bg).rounded_rectangle((1151,564,1257,636),radius=5,fill='#e6e0d4',outline='#b7b1a5');bg.alpha_composite(thumbim,(1204-thumbim.width//2,600-thumbim.height//2));text(bg,1204,641,'СИЛУЭТ',10,F1,True,'ma')
    text(bg,42,719,'КСВ–12    /    ПОЛЕВАЯ СЕРИЯ',13,ACC,True);text(bg,w-43,717,'Кадры модели, не игрового клиента.',14,F1,anchor='ra')
    return bg
def compare(oldpath):
    size=(994,272);views=[(-1,.008,0),(-.92,.33,-.40)];v=views[0];vold=baseline_faces(oldpath);vf=face_list('graphite'); alls=[vold,vf]
    w,h=1480,820;bg=canvas(w,h);text(bg,40,26,'KORDON PRECISION  /  V1 : V2',16,ACC,True);text(bg,40,66,'Изменение силуэта',37,F0,True);text(bg,w-40,70,'ОДНА КАМЕРА, ОДИН МАСШТАБ',16,F1,anchor='ra')
    # Same physical-space center and span both rows; never normalize away differences in contour.
    for i,fs in enumerate(alls):
        raw=render(fs,v,size,.9,[0,6.0,-7.0],70,1,shadow=False);p=(178,120+i*305);m=mono(raw)
        lay(bg,m,p,False);text(bg,47,203+i*305,('V1','V2')[i],32,F0,True);text(bg,49,244+i*305,('Исходная','Меридиан')[i],15,F1)
        clean=small(m,(96,42));bg.alpha_composite(clean,(1304-clean.width//2,250+i*305-clean.height//2));text(bg,1304,287+i*305,'96 ПИКС.',11,F1,True,'ma')
    ImageDraw.Draw(bg).line((40,413,1440,413),fill='#bdb8ac')
    text(bg,46,760,'Крупный просвет в прикладе, двойной клин передней части, компактная призма с козырьком.',20,F0,True);return bg
def basic(name,angle,skin,lab,sub,where=None,width=None,pose=None):
    bg=canvas(1392,696);r=renderer(angle,(1350,475),skin,pose,.92,where,width);lay(bg,r,(17,100));text(bg,42,25,'KORDON PRECISION   /   MERIDIAN',16,ACC,True);text(bg,42,56,lab,35,F0,True);text(bg,1351,61,'КСВ–12  /  '+name[:2],15,F1,anchor='ra');text(bg,43,629,sub,19,F1);text(bg,1350,659,'Рендер игрового меша',12,F1,anchor='ra');return bg
def more():
    angle=(-.89,.33,-.45);pose=at(build()['animations']['bipod_deploy'],.58)
    info=[
    ('01-meridian-profile',(-1,.013,0),'graphite','Меридиан · профиль','Графит. Силуэт, съёмная панель и короткий козырёк.',None,None,None),
    ('02-meridian-three-quarter',angle,'graphite','Три четверти','Открытые пролёты передней части действительно сквозные.',None,None,None),
    ('03-meridian-obverse',(1,.04,0),'graphite','Правая сторона','Метка внешней панели и складная опора.',None,None,None),
    ('04-meridian-top',(0,1,0),'graphite','Вид сверху','Сверху видно ступенчатое сужение и общую линию гребня.',None,None,None),
    ('05-meridian-taiga',angle,'taiga','Тайга · развёрнутая опора','Оливковая серая эмаль / охристая линза.',None,None,pose),
    ('06-meridian-night',(.86,.32,-.49),'night','Полярная ночь','Ломаный зимний рисунок и холодная линза. Опора разложена.',None,None,pose),
    ('07-meridian-optic',(-.72,.30,-.71),'graphite','«Север-24» · корпус','Цельная восьмигранная капсула с выступающей защитной бровью.',[0,12.2,-1.5],21,None),
    ('08-meridian-map',(-1,.16,.05),'graphite','«Белый след»','Три точки маршрута и смещённая полярная звезда на эмали.',[-.4,5.45,.1],22,None),
    ('09-meridian-shutter',(-1,.37,.23),'graphite','Корпус и подвижная деталь','Механический жест привязан к исходному игровому ригу.',[-.8,7.4,3.4],21,None)]
    for nm,v,s,l,t,o,sp,po in info:basic(nm,v,s,l,t,o,sp,po).convert('RGB').save(OUT/(nm+'.png'),optimize=True)
def main():
    arg=argparse.ArgumentParser();arg.add_argument('--early',action='store_true');arg.add_argument('--compare-v1',type=Path);ap=arg.parse_args();OUT.mkdir(exist_ok=True)
    if ap.early:
        rr=hero();rr.convert('RGB').save(OUT/'00-Meridian-verification.jpg',quality=92)
        if ap.compare_v1 is not None:compare(ap.compare_v1).convert('RGB').save(OUT/'00-v1-v2-silhouette.png',optimize=True)
    else:more()
if __name__=='__main__':main()
