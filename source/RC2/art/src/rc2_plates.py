from stage047 import *
from scipy.spatial import ConvexHull
def support():
 W,H=695,230;out=Image.new('RGB',(2*W,3*H+98),(224,224,213));dr=ImageDraw.Draw(out);dr.text((21,9),'ОПОРА / 047 — одна геометрия на колонку, одинаковый масштаб',font=ff(22,True),fill=(44,50,49))
 for i,(m,s)in enumerate([('needle','ИГЛА'),('echo','ЭХО'),('eclipse','ЗАТМЕНИЕ')]):
  for j,p in enumerate((False,True)):
   fs=rig(m,'object','static_idle',0,arms=False,supported=p);im=render(fs,(.94,.14,-.3),(W-9,H-29),center=p3(630,243),span=74,ss=2,shadow=False);sheet=Image.new('RGB',im.size,(201,205,200));sheet.paste(im,mask=im.getchannel('A'));out.paste(sheet,(j*W+4,55+i*H+24));dr.text((j*W+10,55+i*H),s+' · '+('с опорой' if p else 'без опоры'),font=ff(14,True),fill=(48,62,59))
 dr.text((22,3*H+65),'Студийный рендер шести экспортированных моделей TaCZ. При отсутствии опоры сложено во всех режимах; число треугольников не меняется.',font=ff(13),fill=(65,73,68));out.save(PRE/'I-01-six-support-displays.jpg',quality=94)
def skins(row,slim):
 fs=[];tex,_=aux('neutral')
 for side in ['right','left']:
  key=('slim' if slim else 'classic')+'_'+side;points=np.asarray(row['native_skins'][key])[-8:];h=ConvexHull(points);planes={}
  for ids,eq in zip(h.simplices,h.equations):
   plane=tuple(np.round(eq[:3],4));planes.setdefault(plane,set()).update(ids)
  wrist=np.array(row['rw' if side=='right' else 'lw'])
  for normal,inds in planes.items():
   if len(inds)!=4:continue
   n=np.array(normal);vs=points[list(inds)];mid=vs.mean(0);X=vs[0]-mid;X/=np.linalg.norm(X);Y=np.cross(n,X)
   vs=vs[np.argsort(np.arctan2((vs-mid)@Y,(vs-mid)@X))]
   seg=[np.linalg.norm((vs[(i+1)%4]+vs[i])*.5-wrist) for i in range(4)];i=int(np.argmin(seg));vs=np.roll(vs,-i,axis=0)
   uv={'uv':[0,0],'uv_size':[31,75] if max(seg)-min(seg)>4 else [31,15]}
   fs.append((vs,n,uv,tex,side+'_actual_vanilla_sleeve'))
 return fs
def hands():
 dat=json.loads((ROOT/'work/native-skins-poses.json').read_text())['samples'];cases=[('bolt_needle',.45,'Затвор · контакт','needle'),('reload_tactical',1.32,'Магазин · извлечение','needle'),('reload_eclipse',3.00,'Магазин · возвращение','eclipse'),('inspect_service',3.7,'Сервисная панель','eclipse')];W,H=460,257
 out=Image.new('RGB',(2*W,4*H+80),(223,224,213));dr=ImageDraw.Draw(out);dr.text((15,9),'ШТАТНЫЕ РУКИ MINECRAFT 1.20.1 / РЕАЛЬНЫЕ ВЕРШИНЫ',font=ff(20,True),fill=(40,51,48))
 for i,(clip,time,label,mode) in enumerate(cases):
  row=min([r for r in dat if r['clip']==clip and 'native_skins' in r],key=lambda a:abs(time-a['time']));t=row['time'];xx=i%2
  for j in range(2):
   fs=rig(mode,'object',clip,t,False,supported=False)+skins(row,j==1)
   if i==0:view=(.82,.43,-.38);center=p3(447,258,18);span=40
   elif i in (1,2):view=(-.89,.14,.28);center=p3(494,300,-6);span=42
   else:view=(-.80,.55,-.44);center=p3(500,218,-10);span=55
   im=render(fs,view,(W-7,H-29),center=center,span=span,ss=2,shadow=False);bgc=Image.new('RGB',im.size,(202,206,201));bgc.paste(im,mask=im.getchannel('A'));x=j*W+3;y=46+i*H;out.paste(bgc,(x,y+24));dr.text((x+4,y),label+(' · Alex' if j else ' · Steve')+f' · {t:.2f} с',font=ff(13,True),fill=(49,62,59))
 dr.text((14,4*H+56),'Геометрия стандартной/узкой руки и слоя рукава из PlayerModel; собственный нейтральный материал. Это не скриншоты игрового клиента.',font=ff(11),fill=(60,73,67));out.save(PRE/'I-02-native-steve-alex-hands.jpg',quality=94)
if __name__=='__main__':
 if 'support' in sys.argv:support()
 if 'hands' in sys.argv:hands()
