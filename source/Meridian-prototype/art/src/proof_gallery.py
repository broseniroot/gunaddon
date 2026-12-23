from preview import *
from motion import build
def at(clip,t):
 ans={}
 for k,c in clip['bones'].items():
    d={}
    for ch,v in c.items():
       if isinstance(v,list):d[ch]=v;continue
       key=sorted((float(s),p)for s,p in v.items()); kt=[a for a,b in key];v=np.array([b.get('post',b.get('pre')) if isinstance(b,dict) else b for a,b in key]); d[ch]=[float(np.interp(t,kt,v[:,ax]))for ax in range(3)]
    ans[k]=d
 return ans
def sheet():
 entries=sorted(OUT.glob('[0-9][0-9]-*.png'));thumb=(430,208); gap=8;frame_w=thumb[0]*3+gap*4;frame_h=math.ceil(len(entries)/3)*(thumb[1]+gap)+84
 im=Image.new('RGB',(frame_w,frame_h),'#151b20');d=ImageDraw.Draw(im);d.text((18,20),'KORDON PRECISION   /   «ПОЛЯРИС»',font=font('-Bold',21),fill='#e0ded8');d.text((18,49),'Контрольная серия · фактическая игровая геометрия и UV-атласы · вне Minecraft',font=font('',14),fill='#aeb9bd')
 for i,p in enumerate(entries):
    q=Image.open(p);q.thumbnail(thumb,Image.Resampling.LANCZOS);im.paste(q,(gap+(i%3)*(thumb[0]+gap)+(thumb[0]-q.width)//2,75+(i//3)*(thumb[1]+gap)))
 im.save(OUT/'INDEX-Ракурсы.jpg',quality=91)
def bipod():
 world=Image.new('RGB',(1440,700),'#192126');draw=ImageDraw.Draw(world);draw.text((33,26),'ПОЛЯРИС    /    ДВА ПОЛОЖЕНИЯ СОШЕК',font=font('-Bold',27),fill='#deded4');draw.text((34,68),'Два кадра одной модели. Положение взято из анимации bipod_deploy, не дорисовано.',font=font('',16),fill='#a3adae')
 clip=build()['animations']['bipod_deploy']
 for i,(t,label) in enumerate([(0,'01  /  СЛОЖЕНЫ'),(.58,'02  /  РАЗЛОЖЕНЫ')]):
    fs=face_list('graphite',pose=at(clip,t));q=render(fs,(-.97,.21,-.30),(686,310),.89,[0,5.5,-7.0],70,ss=1)
    x=28+i*720;world.paste(q,(x,107),q)
    draw.text((x+14,422),label,font=font('-Bold',19),fill='#dca062')
    # show the entire supporting footprint from a more frontal angle
    q=render(fs,(.58,.15,-1.),(686,185),.92,[0,1.55,-15.8],36,ss=1);world.paste(q,(x,470),q)
    draw.line((x+12,452,x+662,452),fill='#435052',width=1)
 draw.text((1395,670),'Геометрический превиз, не кадр игрового клиента',font=font('',13),anchor='rt',fill='#9aa8ad');world.save(OUT/'09-bipod-state.png',optimize=True)
def studio():
 q=Image.open(ART/'work/cycles-model.png').convert('RGBA');frame(q,'КСВ-12 «Полярис»','10','Авторская модель  /  студийный рендер Blender Cycles').save(OUT/'10-studio-graphite.png',optimize=True)
if __name__=='__main__':bipod();studio();sheet()
