"""Separately authored registration, markings and a blank 3-line live screen. All graphics are cosmetic."""
from prop import *
# Portrait pixel chart coordinates; decalled art is separable from low-frequency baked shading.
LABELS=[('047','047','stock',253,262,16.65,54,27,(2,169,73,28)),('maker','НИИ МЕРИДИАН','stock',148,253,15.65,87,10,(82,169,137,16)),('model','КСВ-12','forearm',743,233,19.38,55,15,(224,169,79,20)),('polaris','ПОЛЯРИС','forearm',750,250,19.38,70,11,(308,169,105,16)),('series','ОПЫТНАЯ СЕРИЯ','forearm_panel_top',896,226,19.2,105,10,(2,201,149,18)),('kordon','СЕВЕРНЫЙ КОРДОН','stock',401,259,16.67,101,9,(158,201,168,18)),('modbadge','НИИ ⋮ 047','receiver',544,211,20.55,65,8,(332,201,86,14))]
def details(q,full=True):
 X=q.box;B=q.bone
 # Recorded plane, outside the authentic polygon, below its metallic bezel; x is lateral model coord.
 X('diagnostic_display','Graphite display surround',548,237,-21.25,91,55,2.25,'metal')
 X('diagnostic_display','Cut iris-free black display glass',548,237,-22.6,84,45,.64,'display',tile='display',visible=('west',))
 for n,v in [('screen_top_pos',223.2),('screen_mid_pos',236.0),('screen_low_pos',248.8)]:
  B(n,'diagnostic_display',548,v,-23.16);q.b[n]['rotation']=[0,-90,0]
 for key,txt,b,u,v,x,ll,hh,uv in LABELS:
  if not full and key not in ('047','model'):continue
  for sg,face in [(1,'east'),(-1,'west')]:
   if key=='modbadge' and sg==-1:continue
   X(b,'Screenprinted '+txt,u,v,x*sg,ll,hh,.1,'serial',tile=('label',key),visible=(face,))
 return q
