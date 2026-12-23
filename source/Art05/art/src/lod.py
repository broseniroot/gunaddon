"""Hand-laid LOD, distinct kept negative spaces, no unbounded render distance."""
from prop import *
def lowbody(L=1):
 q=body(2);q.parts=[];X=q.box;D=q.beam;O=q.oct;P=q.plate
 X('buttpad','Pad',44,300,0,50,185,42,'rubber');X('stock','rear support',81,299,0,35,164,31,'ceramic',tile='side')
 X('stock','Stock heel',105,379,0,63,23,30,'ceramic',tile='side');D('stock','Lower stock truss',(123,376),(220,305),24,31,'ceramic');D('stock','Void interior lip',(119,365),(206,301),12,26,'rubber')
 P('stock','Stock core',[(70,221),(292,221),(315,243),(347,244),(284,317),(209,317),(176,297),(132,280),(71,280)],-15,15,'ceramic',step=100)
 X('stock','Upper dark runner',318,232,0,145,14,24,'metal');D('cheek_rest','Pad', (89,216),(236,216),43,41,'rubber')
 P('grip','Handle',[(328,279),(374,279),(346,376),(362,380),(362,392),(297,392),(301,367)],-17,17,'graphite',step=100);X('grip','Shoe',331,385,0,74,15,39,'rubber')
 X('trigger','Lower guard',422,331,0,102,12,22,'graphite');X('trigger','Front guard',468,307,0,10,55,22,'graphite');X('trigger','Rear guard',380,310,0,9,33,22,'graphite')
 X('magazine','Magazine',532,315,0,100,84,35,'graphite');X('magazine','Mag cap',532,357,0,99,9,38,'rubber')
 X('magazine_visual_ammo','Eclipse mark',530,343,0,83,7,1,'amber')
 X('receiver','Dark arch',510,246,0,278,86,32,'graphite');X('receiver','Lower runner',532,280,0,151,17,33,'metal')
 P('receiver','Light outer face',[(299,246),(495,243),(507,208),(628,208),(659,223),(734,221),(727,283),(578,286),(562,272),(299,277)],-20,20,'ceramic',step=100)
 D('bolt_handle','Handle',(439,229),(419,294),16,15,'titan',xx=27);X('bolt_handle','Knob',420,293,34,37,36,27,'graphite');X('bolt_handle','Distal',420,293,47,28,27,1,'metal',tile='knob',visible=('east',))
 X('forearm','U floor',788,274,0,352,27,25,'graphite');X('forearm','Long upper moulding',743,245,0,190,50,35,'ceramic',tile='side')
 X('internal_trim','Copper insert',907,247,0,140,24,32,'copper'); 
 for u in (851,873,895,917,939,961):X('internal_trim','Copper ridges',u,247,0,5,27,33,'copper_lit')
 X('forearm_panel_top','Upper shell',899,231,0,155,25,37,'ceramic',tile='side');X('forearm_panel_bottom','Lower shell',899,260,0,155,27,37,'ceramic',tile='side')
 for b,x in [('forearm_panel_left',19),('forearm_panel_right',-19)]:X(b,'Vent',872,238,x,80,7,1.2,'rubber')
 for u in (771,883):X('echo_tabs','Inset light',u,269,0,40,8,32,'amber')
 for bn,ft,a,c,x in [('bipod_left','bipod_foot_left',736,839,9),('bipod_right','bipod_foot_right',903,800,-9)]:
  X('bipod_root','Hub',a,297,x,31,23,21,'graphite');X(bn,'Leg',.5*(a+c),299,x,abs(c-a),19,18,'graphite');X(ft,'Shoe',c,299,x,43,13,24,'ceramic_shadow')
 X('muzzle','Tube',1072,239,0,193,25,25,'metal');X('muzzle','Shoulder',985,238,0,17,40,38,'graphite');X('muzzle','End',1201,239,0,77,39,35,'metal')
 X('mode_indicator','Mode mark',613,242,20.4,52,50,1.1,'mode',tile='mode')
 from mark047 import details
 details(q,False)
 for n,sg in [('righthand',1),('lefthand',-1)]:q.parts.append((n+'_pos','Arm transform',{'origin':[4 if sg>0 else -8,8,6],'size':[4,12,4]},'rubber',(0,0,0,10,10,10),None,None))
 return q
def lowoptic(L=1):
 q=optic(2);q.parts=[];X=q.box;P=q.plate;D=q.beam;O=q.oct
 X('mount','Bridge',522,196,0,205,8,31,'graphite')
 for u in (464,582):
  X('mount','Foot',u,186,0,31,31,28,'graphite');X('ads_hide','Clamp',u,157,0,33,45,44,'metal')
 X('scope_rear','Optic neck',511,157,0,229,34,34,'graphite')
 O('scope_eyepiece','Faceted eyepiece',322,415,157,27,'graphite',cap=False);X('scope_eyepiece','Band',358,157,0,13,52,52,'titan')
 O('scope_front','Front flare',605,661,157,18,'metal',rad2=35);O('scope_front','Objective',659,716,157,36,'graphite');O('scope_shade_inner','Sleeve',697,789,157,30,'metal',cap=False);O('scope_shade','Shade',700,754,157,37.1,'graphite',cap=False)
 X('scope_shade_horn','Hood brow',742,122,0,32,6,48,'graphite');q.glass('scope_shade','Front pane',748,157,32);q.glass('scope_eyepiece','Rear pane',321.6,157,18);X('scope_adjustment','Turret',518,125,0,50,27,43,'graphite')
 D('echo_sensor_base','Sensor link',(527,145),(575,89),16,19,'graphite');P('echo_sensor','Sensor',[(516,95),(535,63),(548,55),(649,55),(655,67),(654,91),(627,94),(622,99)],-16,16,'graphite',step=100)
 X('echo_sensor','Pod cap',592,60,0,76,10,34,'ceramic_shadow');X('echo_sensor_lens','Amber pane',660,75,0,4,20,25,'amber')
 for j in range(3):
  y=(j-1)*12.;X('ocular_scope','Aperture',318,157+y,0,.1,12.1,32-abs(y)*.6,'white',tile='white',visible=('south',))
 X('division','Reticle',1758,157,0,.1,520,520,'reticle',tile='reticle',visible=('south',)); O('ocular_ring','Rim',319,324,157,21,'rubber',cap=False)
 return q
def combined(L=0):
 a=lowbody() if L else body();b=lowoptic() if L else optic()
 from rc3_exterior import prepare
 prepare(a,b)
 from relief047 import sculpt
 sculpt(a,b)
 from echo_style5 import shape
 shape(b)
 from feedback5 import shape as fix
 fix(a,b)
 from feedback5 import finish,flank
 finish(a)
 flank(b)
 # Animation ownership: move independent external cosmetic parts onto the gun's standard animation rig.
 # Core optical image/aperture remains in the user's intrinsic TaCZ attachment.
 mobile={'scope_shade','scope_shade_inner','scope_shade_horn','scope_cap','echo_sensor_base','echo_sensor','echo_sensor_lens','scope_adjustment'}
 a.bone('scope_animation_rig','gun_body',500,188,0)
 for n,bo in b.b.items():
  if n not in mobile:continue
  bb=deepcopy(bo);bb['pivot']=clamp(np.asarray(bb['pivot'])+b.off);pa=bb.get('parent');bb['parent']=pa if pa in mobile else 'scope_animation_rig';a.b[n]=bb
 keep=[]
 for bn,lab,c,m,ds,tl,vs in b.parts:
  if bn in mobile:
   cc=deepcopy(c);cc['origin']=clamp(np.asarray(cc['origin'])+b.off)
   if 'pivot'in cc:cc['pivot']=clamp(np.asarray(cc['pivot'])+b.off)
   a.parts.append((bn,lab,cc,m,ds,tl,vs))
  else:keep.append((bn,lab,c,m,ds,tl,vs))
 b.parts=keep
 for n in mobile:b.b.pop(n,None)
 return a,b
