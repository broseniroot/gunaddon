"""Original stylized exterior art for Polaris 047. Units are 2-D drawing pixels, never physical dimensions.
Rotating/deforming states are presentation transforms, not mechanisms or fabrication geometry."""
from pathlib import Path
from math import *
from copy import deepcopy
import numpy as np, json
from meshkit import clamp, rotation
ROOT=Path(__file__).resolve().parents[1]
SC=.055; ANCH=(0.,(320-190)*SC+3.20,(490-500)*SC)
def p3(u,v,x=0):return np.array([x*SC,(320-v)*SC+3.2,(490-u)*SC])
def v3(du,dv,dx):return np.array([dx*SC,-dv*SC,-du*SC])
class Prop:
 def __init__(self,kind,lod=0):
  self.kind=kind;self.lod=lod;self.off=np.array(ANCH if kind=='attachment' else (0,0,0));self.b={};self.parts=[];self.labels={};self.stage=0
 def pt(self,u,v,x=0):return clamp(p3(u,v,x)-self.off)
 def bone(self,n,parent='',u=500,v=248,x=0,pivot=None):
  b={'name':n,'pivot':self.pt(u,v,x) if pivot is None else list(pivot)}
  if parent:b['parent']=parent
  self.b[n]=b;return n
 def box(self,b,name,u,v,x,l,h,w,mat='metal',rot=None,d=0,tile=None,visible=None):
  if d>2-self.lod or min(l,h,w)<=0.001:return
  ctr=np.array(self.pt(u,v,x));sz=SC*np.array([w,h,l]);item={'origin':clamp(ctr-sz*.5),'size':clamp(sz)}
  if rot and any(abs(t)>.001 for t in rot):item.update(pivot=clamp(ctr),rotation=clamp(rot))
  self.parts.append((b,name,item,mat,(u,v,x,l,h,w),tile,visible))
 def beam(self,b,name,a,c,th,w,mat='metal',xx=0,d=0,tile=None):
  u,v=a; U,V=c; self.box(b,name,(u+U)/2,(v+V)/2,xx,hypot(U-u,V-v),th,w,mat,(-degrees(atan2(V-v,U-u)),0,0),d,tile)
 def plate(self,b,name,poly,x0,x1,mat,step=None,d=0,tag=None):
  # Smooth contours are stair-stepped at a controlled artistic density; all pieces are solid cuboids.
  us=sorted(set(q[0] for q in poly));segs=[]
  for lo,hi in zip(us,us[1:]):
   if hi-lo<.1:continue
   def limits(u):
    vs=[]
    for (a,b0),(c,d0) in zip(poly,poly[1:]+poly[:1]):
     if (a<=u<c) or (c<=u<a):vs.append(b0+(u-a)*(d0-b0)/(c-a))
    return sorted(vs)
   a=limits(lo+.0001);z=limits(hi-.0001)
   if len(a)!=len(z) or not a:continue
   num=max(1,ceil(max(abs(v-w)/(1+((v-w)/(hi-lo))**2)**.5 for v,w in zip(a,z))/((step or 4.7)*(.91 if not self.lod else 3.9))))
   for j in range(num):
    l=lo+(hi-lo)*j/num;r=lo+(hi-lo)*(j+1)/num;li=limits((l+r)/2)
    for y,Y in zip(li[::2],li[1::2]):segs.append((l,r,y,Y))
  for i,(l,r,y,Y) in enumerate(segs):self.box(b,name+f'.{i:02}',(l+r)/2,(Y+y)/2,(x0+x1)/2,r-l,Y-y,x1-x0,mat,d=d,tile=tag or 'side')
 def oct(self,b,name,a,z,v,rad,mat='metal',x=0,rad2=None,cap=True,d=0):
  # Octagonal external optical housings and ornamental bands with flat normals.
  if d>2-self.lod:return
  r2=rad if rad2 is None else rad2
  if self.lod>=1 and (z-a)<5:
   self.box(b,name,a+(z-a)/2,v,x,z-a,(rad+r2)*.91,(rad+r2)*.91,mat,d=d);return
  for j in range(8):
   f=j*pi/4;t=(rad+r2)/2;th=max(1.2,min(t*.22,4));mid=t-th/2
   self.box(b,name+' facet '+str(j),(a+z)/2,v-mid*cos(f),x+mid*sin(f),hypot(z-a,r2-rad),th,2*max(rad,r2)*tan(pi/8)+.25,mat,(degrees(atan2(r2-rad,z-a)),0,-degrees(f)),d,visible=('up','north','south') if cap else ('up','down','north','south'))
  if cap:
   for xx,rr,end in [(a+.02,rad,'south'),(z-.02,r2,'north')]:
    self.box(b,name+' endface '+end,xx,v,x,.15,rr*2,rr*2,mat,d=d,tile=('cap',mat),visible=(end,))
 def glass(self,b,name,u,v,r,x=0,facing='north'):
  # Five shallow slabs form the recessed amber glass, actual octagonal opening.
  for j in range(7 if not self.lod else 3):
   n=7 if not self.lod else 3;y0=-r+j*2*r/n;y1=y0+2*r/n;y=(y0+y1)/2
   w=min(r,(1+tan(pi/8))*r-abs(y));self.box(b,name+str(j),u,v+y,x,1.2,y1-y0,2*w,'glass',tile=('glass',y/r,w/r))
 def geom(self,name,uvfun):
  bs=deepcopy(self.b)
  for b,n,c,m,desc,tile,vis in self.parts:
   cc=deepcopy(c);cc['uv']=uvfun(b,n,c,m,desc,tile,vis); idx=len(bs[b].get('cubes',[])); self.labels[b,idx]=n;bs[b].setdefault('cubes',[]).append(cc)
  return {'format_version':'1.12.0','minecraft:geometry':[{'description':{'identifier':'geometry.kordon_precision.'+name,'texture_width':512,'texture_height':512,'visible_bounds_width':8,'visible_bounds_height':4,'visible_bounds_offset':[0,1,0]},'bones':list(bs.values())}]}
def body(L=0):
 q=Prop('gun',L); B=q.bone;X=q.box;P=q.plate;D=q.beam;O=q.oct
 for b,p,u,v,x in [('root','',410,275,0),('gun_body','root',430,250,0),('receiver','gun_body',545,239,0),('stock','gun_body',250,248,0),('cheek_rest','stock',168,222,0),('buttpad','stock',70,268,0),('grip','gun_body',346,293,0),('trigger','gun_body',404,286,0),('magazine','gun_body',531,288,0),('magazine_release','gun_body',479,277,0),('magazine_visual_ammo','magazine',532,315,0),('bolt','gun_body',438,229,0),('bolt_handle','bolt',438,228,18),('mode_selector','receiver',642,248,19),('mode_indicator','receiver',613,241,21),('diagnostic_display','receiver',542,246,-22),('forearm','gun_body',698,255,0),('forearm_panel_left','forearm',837,247,10),('forearm_panel_right','forearm',837,247,-10),('forearm_panel_top','forearm',835,239,0),('forearm_panel_bottom','forearm',835,261,0),('internal_trim','forearm',890,251,0),('bipod_root','forearm',731,296,0),('bipod_left','bipod_root',736,299,8),('bipod_right','bipod_root',903,299,-8),('bipod_foot_left','bipod_left',841,301,8),('bipod_foot_right','bipod_right',799,299,-8),('muzzle','gun_body',989,239,0),('ejection_effect','bolt',447,225,17),('service_hatch','receiver',521,265,-19),('echo_tabs','forearm',785,280,0),('case','gun_body',435,232,0),('frame','root',424,250,0)]:B(b,p,u,v,x)
 for b,p,u,v,x in [('scope_pos','gun_body',500,190,0),('muzzle_pos','gun_body',1237,239,0),('muzzle_flash','gun_body',1244,239,0),('shell','gun_body',443,226,19),('constraint','gun_body',493,220,0),('thirdperson_hand','',363,308,0),('fixed','',611,249,0),('ground','',562,385,0),('iron_view','',291,157,0),('idle_view','',102,88,162),('refit_view','',641,220,500),('camera','',102,88,162)]:B(b,p,u,v,x)
 q.b['idle_view']['rotation']=[-4.5,13.5,0];q.b['camera']['rotation']=[-4.5,13.5,0]
 q.b['fixed']['rotation']=[0,90,0];q.b['refit_view']['rotation']=[0,90,0]
 for n,sg in [('righthand',1),('lefthand',-1)]:
  B(n,'root',pivot=[sg*6,19,8]);B(n+'_pos',n,pivot=[0,8,8]); q.parts.append((n+'_pos','Minecraft player arm transform',{'origin':[4 if sg>0 else -8,8,6],'size':[4,12,4]},'rubber',(0,0,0,10,10,10),None,None))
 # Actual open stock frame. Five solid islands link at genuine triangular opening, never texture-black.
 P('stock','Upper ceramic stock',[(54,215),(83,204),(220,214),(246,220),(293,220),(310,238),(338,244),(282,318),(217,320),(188,298),(133,279),(74,281)],-15,15,'ceramic',d=0)
 P('stock','Butt support spine',[(61,226),(98,247),(104,277),(98,356),(118,362),(132,390),(60,390)],-14,14,'ceramic',step=7)
 D('stock','Carbon inner diagonal',(121,384),(219,307),31,28,'graphite')
 D('stock','Ceramic diagonal rim',(120,380),(211,309),23,29.7,'ceramic')
 X('stock','Sole',107,384,0,60,13,30,'ceramic',tile='side')
 D('stock','Inner void rear liner',(104,282),(103,353),9,22,'rubber')
 P('stock','Rear liner fillet',[(99,281),(140,281),(132,297),(123,299),(118,319),(117,344),(104,351)],-13,13,'rubber',step=7)
 D('stock','Inner void roof',(101,283),(179,288),12,24,'rubber')
 P('stock','Upper seam / dark backbone',[(243,224),(370,224),(382,213),(503,209),(498,250),(296,255)],-13,13,'graphite',step=6)
 P('stock','Bridge livery',[(227,246),(385,243),(436,250),(451,271),(323,275),(284,320),(250,320)],-16.1,16.1,'ceramic',step=6)
 # Shoulder pad: deeply stepped, ribbing in silhouette; cheek sculpted and chamfered.
 for i,(u,v,l,h,w,m) in enumerate([(59,299,35,181,40,'graphite'),(40,300,37,180,45,'rubber'),(27,303,13,159,43,'rubber'),(57,211,25,14,37,'titan'),(59,389,30,9,36,'metal')]):X('buttpad','Pad tier '+str(i),u,v,0,l,h,w,m)
 for j in range(8):X('buttpad','Grip rib '+str(j),24,234+j*20,0,12,7,46,'graphite',d=1)
 P('cheek_rest','Cheek dark cushion',[(81,201),(93,188),(231,188),(246,198),(249,218),(229,224),(214,243),(86,243),(78,233)],-21,21,'rubber',step=7)
 P('cheek_rest','Upper pad bevel',[(84,199),(95,185),(233,185),(243,192),(235,199),(96,199)],-18,18,'metal',step=6,d=1)
 for u in [116,205]:D('cheek_rest','Panel stitching',(u,196),(u-3,232),2.5,43,'graphite',d=2)
 # Lower grip and actual guard aperture.
 P('grip','Grip / moulded main silhouette',[(322,276),(376,276),(379,290),(373,302),(365,308),(361,326),(355,339),(348,371),(366,375),(369,388),(359,394),(301,393),(296,383),(298,370),(307,344),(313,327),(319,310),(326,300)],-17,17,'rubber',step=7)
 P('grip','Grip cheek inset',[(334,286),(366,286),(368,298),(358,307),(352,329),(344,347),(337,368),(311,372),(313,358),(323,328),(331,306)],-18.5,18.5,'graphite',step=9)
 X('grip','Grip shoe',332,384,0,76,17,41,'rubber');X('grip','Grip cap',332,393,0,72,6,39,'metal')
 for j in range(4):D('grip','Moulded angular grip rib',(320-j*4,325+j*12),(333-j*4,328+j*12),3,38,'metal',d=1)
 D('trigger','Rear arch',(371,285),(379,319),12,24,'graphite')
 X('trigger','Guard base',422,331,0,98,12,23,'graphite');X('trigger','Guard upright',468,307,0,11,54,23,'metal');D('trigger','Guard rear',(378,316),(393,333),11,23,'graphite')
 D('trigger','Curved control tip',(396,291),(391,308),9,13,'metal');D('trigger','Curved control return',(391,307),(402,321),6,13,'metal')
 # Visual magazine has a dark base, flutes and detent plate.
 P('magazine','Magazine broad shell',[(480,278),(583,278),(582,357),(577,363),(482,363)],-17,17,'graphite',step=8)
 X('magazine','Magazine lip',532,289,0,110,18,38,'metal');X('magazine','Magazine shoe',531,357,0,98,10,38,'rubber')
 for j in range(3):X('magazine','Magazine recessed flute',495+j*30,327,0,7,48,35,'metal',d=1)
 X('magazine_visual_ammo','Magazine / orange Eclipse livery',530,344,0,85,6,1.1,'amber',d=0)
 X('magazine_visual_ammo','Magazine inspection tablet',546,345,18.1,26,5,1.8,'serial',d=1)
 X('magazine_release','Magazine release',469,282,16,17,12,6,'titan',d=1)
 # Receiver underbody and top rail, game-art-only cavities.
 P('receiver','Main chassis',[(368,216),(383,198),(619,195),(650,212),(667,228),(807,229),(821,247),(811,271),(716,277),(689,293),(467,294),(456,277),(373,270)],-16.5,16.5,'graphite',step=8)
 P('receiver','Bolt recess',[(383,212),(499,208),(505,240),(473,259),(381,256)],-18,18,'metal',step=6)
 for a,c in [(377,424),(458,502)]:X('receiver','Exposed sliding rail',.5*(a+c),222,0,c-a,6,38,'titan',d=1)
 P('receiver','Monocoque face',[(325,245),(488,244),(503,232),(505,212),(517,204),(626,204),(651,222),(681,223),(695,264),(670,288),(586,289),(568,274),(486,274),(474,282),(321,281)],-20,20,'ceramic',step=5)
 P('receiver','Upper ceramic bevel',[(509,209),(518,201),(625,201),(648,216),(642,220),(624,211)],-16,16,'ceramic_edge',step=7,d=1)
 X('receiver','Top mounting runner',513,198,0,249,9,29,'graphite')
 X('bolt','Decorative slider cassette',421,230,17.5,52,18,6,'rubber',d=1)
 D('bolt_handle','External lever',(439,228),(419,288),18,16,'titan',xx=27)
 X('bolt_handle','Lever mount',438,229,22,21,15,18,'metal')
 # Head shaped in stepped radius; visible in side AND oblique preview.
 for k,(radius,x0,x1) in enumerate([(15,15,22),(20,22,28),(22,28,37),(18,37,45),(12,45,48.8)]):
  bands=[(-1,-.65,.6),(-.65,.65,1.),(.65,1,.6)]
  for o,(a,c,f) in enumerate(bands):
   X('bolt_handle','Control end facet '+str(k)+str(o),420,294+(a+c)*radius/2,(x1+x0)/2,radius*2*f,(c-a)*radius,x1-x0,'metal' if k<2 else 'graphite',d=0)
 X('bolt_handle','Faceted graphite distal face',420,294,48.9,23,23,.5,'metal',tile='knob',visible=('east',))
 # Fore: layered shell with viewport/ornamental insert. Upper and lower split 3D pieces on independent pivots.
 P('forearm','Fore underlay',[(641,220),(971,218),(991,223),(996,237),(977,277),(756,280),(741,288),(662,286),(649,271)],-15,15,'graphite',step=7)
 P('forearm','Long rear shell',[(645,225),(662,217),(807,217),(825,225),(838,232),(839,263),(821,273),(743,273),(731,283),(669,284),(650,270)],-18.2,18.2,'ceramic',step=6)
 X('forearm','Tapered rail shadow',737,217,0,157,8,28,'graphite')
 X('internal_trim','Copper core visible only in ECLIPSE',905,248,0,138,29,32,'copper')
 for j in range(10):X('internal_trim','Copper highlight rib '+str(j),847+j*12,247.5,0,5,30.5,33.5,'copper_lit' if j%3 else 'copper_dark',d=1)
 top=[(812,219),(954,218),(968,221),(977,231),(973,243),(823,245),(815,241)]
 bot=[(819,247),(978,246),(978,257),(964,273),(948,276),(826,275),(817,266)]
 P('forearm_panel_top','Upper independently sliding shell',top,-19,19,'ceramic',step=5)
 P('forearm_panel_bottom','Lower independently sliding shell',bot,-19.15,19.15,'ceramic',step=6)
 for bn,x in [('forearm_panel_left',19.6),('forearm_panel_right',-19.6)]:
  X(bn,'Recessed narrow vent',872,239,x,87,7,1.4,'rubber',d=1);X(bn,'Vent lip',873,235.5,x,80,1.2,1.6,'ceramic_edge',d=2)
 X('forearm','Underside frame',814,285,0,252,13,26,'graphite')
 for u in (771,883):X('echo_tabs','Echo witness inset',u,269,0,39,8,32,'amber',d=1)
 # Separate folding supports (the spec/ref front and back legs use independent pivots).
 for bn,ft,a,c,x in [('bipod_left','bipod_foot_left',736,839,9),('bipod_right','bipod_foot_right',903,800,-9)]:
  X('bipod_root','Mount housing '+bn,a,297,x,31,22,20,'graphite')
  X(bn,'Raised knee panel',(a*.69+c*.31),293,x+4,39,6,15,'ceramic_shadow',d=1);X(bn,'Telescoping leg',.5*(a+c),299,x,abs(c-a),19,18,'graphite');D(bn,'Leg wear stripe',(a,296),(c,296),3,13,'titan',xx=x,d=1)
  X(ft,'Distinct support shoe',c,299,x,42,13,23,'ceramic_shadow',d=0);X(ft,'Shoe / bottom rubber',c,306,x,43,4,25,'rubber',d=1)
 # The ordinary outer dark tube and slotted blocky end have no internal functional geometry.
 O('muzzle','Dark single tube',976,1168,239,13,'metal');O('muzzle','Front collar',976,994,239,21,'graphite');O('muzzle','End collar',1158,1177,239,16,'graphite',d=1)
 P('muzzle','Stepped outer terminal',[(1163,222),(1170,217),(1235,217),(1241,222),(1241,252),(1235,259),(1169,259),(1162,254)],-18,18,'metal',step=6)
 for x in (-18.5,18.5):
  for u in (1192,1213,1233):X('muzzle','Dark decorative vent',u,237,x,9,18,1.2,'rubber')
 X('muzzle','Front decorative inset',1241,239,0,1,22,22,'rubber')
 # small original marks are brushwork in the atlas, not polygons / text meshes.
 X('mode_indicator','Circular screen plate',613,242,20.35,52,50,1.2,'mode',tile='mode')
 from mark047 import details
 details(q)
 X('mode_selector','Mode selection tab',647,266,20.3,12,5,3,'graphite',d=2)
 X('service_hatch','Service hatch',548,264,-20.55,58,12,1.5,'serial',d=1)
 return q
def optic(L=0):
 q=Prop('attachment',L);B=q.bone;X=q.box;O=q.oct;P=q.plate;D=q.beam
 for b,p,u,v,x in [('scope_root','',500,188,0),('mount','scope_root',510,194,0),('ads_hide','scope_root',506,158,0),('scope_front','ads_hide',627,157,0),('scope_rear','ads_hide',401,157,0),('scope_cap','scope_front',743,126,0),('scope_adjustment','ads_hide',519,134,0),('scope_eyepiece','scope_rear',347,157,0),('scope_shade','scope_front',654,157,0),('scope_shade_inner','scope_front',660,157,0),('scope_shade_horn','scope_front',710,122,0),('echo_sensor_base','ads_hide',526,141,0),('echo_sensor','ads_hide',570,89,0),('echo_sensor_lens','echo_sensor',604,138,0),('ocular_ring','scope_root',320,157,0),('ocular_scope','scope_root',320,157,0),('division','scope_root',1759,157,0),('scope_view','',259,157,0),('rangefinder_text_show_pos','scope_root',317,167,0)]:B(b,p,u,v,x)
 # Stepped polygonal armature and two square saddles, chunky scale of reference.
 X('mount','Saddle bridge',522,197,0,204,8,31,'graphite')
 for i,u in enumerate((464,582)):
  X('mount','Short mounting foot '+str(i),u,189,0,30,28,30,'graphite')
  O('ads_hide','Clamp ring '+str(i),u-17,u+16,157,24,'titan')
  X('ads_hide','Saddle clamp flange',u,158,24,29,24,8,'metal');X('ads_hide','Recessed pin',u,158,28.5,8,8,1.3,'rubber',d=1)
 O('scope_rear','Central optical neck',394,623,157,18.5,'graphite');O('scope_eyepiece','Rear stepped ring',321,341,157,25,'rubber')
 O('scope_eyepiece','Eyepiece casing',337,413,157,28,'graphite');O('scope_eyepiece','Brushed ocular band',351,366,157,28.6,'titan');O('scope_eyepiece','Compact front bevel',409,427,157,23,'metal')
 for u in (323,342,391,410): O('scope_eyepiece','Fine grip ring',u,u+3.8,157,28.8,'metal',cap=False,d=2)
 O('scope_front','Objective octagonal flare A',603,630,157,19,'metal',rad2=26)
 O('scope_front','Objective octagonal flare B',629,654,157,26,'metal',rad2=35)
 O('scope_front','Objective octagonal flare C',653,679,157,35,'graphite',rad2=36.5)
 O('scope_front','Objective cup',673,726,157,36.6,'graphite');O('scope_front','Titan objective band',684,698,157,37.3,'titan',cap=False)
 O('scope_shade_inner','Telescoping shade liner',698,790,157,30.0,'metal',cap=False);O('scope_shade','Deep protective housing',699,749,157,37.9,'graphite',cap=False);O('scope_shade','Faceted black bezel',743,757,157,38.3,'rubber',cap=False)
 q.glass('scope_shade','Recessed honey glass',744.5,157,33)
 q.glass('scope_eyepiece','Ocular lens',322.9,157,19,facing='south')
 P('scope_shade_horn','Asymmetric visor brow',[(703,124),(717,118),(745,117),(759,120),(761,133),(755,132),(750,126),(709,132)],-25,25,'graphite',step=5)
 X('scope_cap','Hinge ridge above lip',744,120.8,0,14,4,27,'metal',d=1)
 X('scope_adjustment','Adjustment eye',518,148,0,36,32,41,'graphite');X('scope_adjustment','Dial base',519,132,0,26,12,25,'rubber');X('scope_adjustment','Knurled turret',519,121,0,52,21,47,'graphite');X('scope_adjustment','Top metal cap',519,111,0,48,4,43,'metal')
 for u in (500,509,518,527,536):X('scope_adjustment','Dial groove',u,120,0,3,14,48,'rubber',d=2)
 # Sensor folded harmlessly into the centre and raised in ECHO. Surface changes are actual geometry.
 D('echo_sensor_base','Hinged optical strut',(527,145),(575,91),16,20,'graphite')
 P('echo_sensor','Stepped survey pod',[(515,92),(520,81),(538,60),(552,54),(642,54),(649,60),(650,88),(643,94),(631,94),(626,100),(524,100)],-16,16,'graphite',step=7)
 P('echo_sensor','Ceramic sensor hood',[(530,80),(548,60),(562,54),(629,54),(631,60),(623,72),(596,72),(586,81)],-17,17,'ceramic_shadow',step=6)
 X('echo_sensor','Sensor brow',656,58,0,17,8,34,'metal');X('echo_sensor','Sensor sill',656,90,0,17,8,34,'metal');X('echo_sensor','Sensor outer flank',656,74,15,17,27,6,'graphite');X('echo_sensor','Sensor inner flank',656,74,-15,17,27,6,'graphite');X('echo_sensor_lens','Amber sensor pane',655.5,74,0,2,26,24,'glass',tile=('glass',0,.88));X('echo_sensor_lens','Amber witness',660.5,74,12.5,5,14,2,'amber')
 # TaCZ scopes mask/reticle hooks with explicit transparent and white UV islands.
 for j in range(7):
  y=(j-3)*5.1; w=sqrt(max(0,18.6**2-y*y))*2;X('ocular_scope','Scope aperture',318.6,157+y,0,0.11,5.2,w,'white',tile='white',visible=('south',))
 X('division','Conventional angular crosshair',1758,157,0,.2,520,520,'reticle',tile='reticle',visible=('south',))
 O('ocular_ring','Ocular physical bezel',319,325,157,22,'rubber',cap=False)
 return q
