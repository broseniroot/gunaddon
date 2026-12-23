"""Original authorship: explicit rig-keyed stage performance of a fictional inventory item.
Clip units are game seconds / art-space motion. No real hardware calculations."""
from model import *
from rc3_exterior import LEG_ART,feet_inverse
from copy import deepcopy
from meshkit import rotation
from fk047 import remap_hands,encode_motion,delta_from_baked,route_sleeves
M={}
ZERO=[0.,0.,0.]
RIGHT=clamp(p3(344,320,38)-[6,19,8]); LEFT=clamp(p3(709,302,-39)-[-6,19,8]); RA=[101.,15.,-169.];LA=[105.,-23.,-151.]
def add(a,b):return clamp(np.array(a)+b)
def mult(a,n):return clamp(np.array(a)*n)
def target(side,u,v,x=0):
 return clamp(p3(u,v,x+(18 if side=='righthand' else -18))-([6,19,8] if side=='righthand' else [-6,19,8]))
class Clip:
 def __init__(self,n,length,loop=False,full=False):
  self.name=n;self.D=length;self.j={'animation_length':length,'bones':{}};self.loop=loop
  if loop:self.j['loop']=True
  if full:
   self.hand('righthand',[(0,RIGHT,RA)],[(0,RIGHT,RA)])
  M[n]=self.j
 def channel(self,b,ch,pairs):
  if not pairs:return self
  if len(pairs)==1:
   self.j['bones'].setdefault(b,{})[ch]=clamp(pairs[0][1]);return self
  p=sorted(pairs)
  if p[0][0]>0:p=[(0,p[0][1])]+p
  if p[-1][0]<1:p=p+[(1,p[-1][1])]
  out={}
  for (lo,a),(hi,z) in zip(p,p[1:]):
   if hi<=lo:continue
   periods=max(1,min(7,ceil((hi-lo)*self.D*9)))
   for k in range(periods):
    t=k/periods;h=t*t*(3-2*t); val=clamp(np.array(a)*(1-h)+np.array(z)*h);out[f'{(lo+(hi-lo)*t)*self.D:.4f}']=val
  out[f'{self.D:.4f}']=clamp(p[-1][1]);self.j['bones'].setdefault(b,{})[ch]=out;return self
 def rot(self,b,*p):return self.channel(b,'rotation',p)
 def pos(self,b,*p):return self.channel(b,'position',p)
 def move(self,b,keys):return self.pos(b,*[(f,p)for f,p,r in keys]).rot(b,*[(f,r)for f,p,r in keys])
 def hand(self,b,keys,unused=None):return self.move(b,keys)
 def base(self):
  self.hand('righthand',[(0,RIGHT,RA)]);self.hand('lefthand',[(0,LEFT,LA)]);self.j['bones']['righthand']['scale']=[.90,1.44,.93];self.j['bones']['lefthand']['scale']=[.93,1.47,.92];return self
 def sound(self,*pairs):
  self.j['sound_effects']={f'{f*self.D:.4f}':{'effect':'kordon_precision:polaris/'+s} for f,s in pairs};return self
def C(n,d,l=False):return Clip(n,d,l)
def swing(c,b,channel,arr):
 return c.channel(b,channel,[(t,a)for t,a in arr])
def rstride(c,r0,r1,r2=(0,0,0)):
 return c.rot('root',(0,r0),(.65,r1),(1,r2))
def inspectgesture(name,t,style):
 c=C(name,t).base(); angle={'standard':(11,-10,35),'diag':(7,16,-46),'service':(9,23,-59),'rare':(7,21,-66)}[style]
 c.rot('root',(0,ZERO),(.11,[5,-5,9]),(.24,angle),(.47,add(angle,[2,3,2])),(.68,[12,25,-17] if style=='standard' else add(angle,[-4,4,-2])),(.83,[9,4,14]),(1,ZERO))
 c.pos('root',(0,ZERO),(.20,[1.1,1.6,-.4]),(.57,[1.6,1.2,-.9]),(.83,[.2,.6,-.3]),(1,ZERO))
 if style=='standard':
  c.hand('lefthand',[(0,LEFT,LA),(.17,LEFT,LA),(.34,target('lefthand',669,285,-16),[114,-14,-158]),(.57,target('lefthand',718,281,-18),[101,-29,-148]),(.83,LEFT,LA),(1,LEFT,LA)]).sound((.08,'inspect_movement'),(.48,'inspect_movement'))
 else:
  c.hand('lefthand',[(0,LEFT,LA),(.14,LEFT,LA),(.31,target('lefthand',566,273,-36),[117,8,-154]),(.43,target('lefthand',548,252,-27),[116,7,-159]),(.65,target('lefthand',548,255,-29),[113,11,-151]),(.83,target('lefthand',622,288,-27),[100,-7,-143]),(1,LEFT,LA)])
  if style=='service':c.rot('service_hatch',(0,ZERO),(.29,ZERO),(.41,[0,0,54]),(.64,[0,0,54]),(.77,ZERO),(1,ZERO))
  if style in ('diag','rare'):c.pos('mode_selector',(0,ZERO),(.34,ZERO),(.39,[0,-.12,0]),(.47,ZERO),(1,ZERO))
  c.sound((.08,'inspect_movement'),(.33,'diagnostic_startup' if style!='service' else 'eclipse_panel_unlock'),(.53,'archive' if style=='rare' else 'magazine_check'),((8.23/9 if style=='rare' else .78),'inspect_movement'))
 return c
def make():
 c=C('static_idle',.25,True).base(); c.rot('gun_body',(0,ZERO))
 c=C('idle',4,True);c.rot('root',(0,ZERO),(.25,[.36,0,.17]),(.54,[.02,.07,.02]),(.76,[-.28,0,-.13]),(1,ZERO)).pos('root',(0,ZERO),(.3,[0,.035,0]),(.70,[.015,-.018,0]),(1,ZERO))
 c=C('first_equip',2.4).base();c.rot('root',(0,[-29,17,24]),(.21,[-4,7,12]),(.41,[8,23,-36]),(.69,[8,25,-39]),(.86,[5,3,7]),(1,ZERO)).pos('root',(0,[2,-6,3]),(.26,[0,.25,-.7]),(.53,[-1,1.8,-.4]),(.80,[-.5,.6,0]),(1,ZERO)).sound((.10,'first_equip'),(.31,'power_on_electronics'),(.55,'diagnostic_startup'))
 c=C('draw',.85).base();rstride(c,[-25,11,28],[4,-2,-4]);c.pos('root',(0,[3,-5.1,2.2]),(.59,[-.3,.2,-.24]),(1,ZERO)).sound((.11,'draw'))
 c=C('put_away',.65).base();c.rot('root',(0,ZERO),(.22,[.8,-1,-4]),(1,[-30,16,25])).pos('root',(0,ZERO),(.28,[.1,.3,0]),(1,[3,-6,3])).sound((.34,'put_away'))
 c=C('walk',.78,True);c.rot('root',(0,[.5,0,-.65]),(.25,[-.28,.44,0]),(.5,[.42,0,.65]),(.75,[-.28,-.44,0]),(1,[.5,0,-.65])).pos('root',(0,[0,.11,0]),(.25,[.16,-.09,.11]),(.5,[0,.11,0]),(.75,[-.16,-.09,.11]),(1,[0,.11,0]))
 # TaCZ 1.2.0-hotfix2 dispatches four different keys rather than the generic example name.
 for n,amp,side in [('walk_forward',1,.10),('walk_backward',.73,-.09),('walk_sideway',.86,.28),('walk_aiming',.24,.025)]:
  cc=C(n,.78,True)
  for ch,v in M['walk']['bones']['root'].items():
   seq=[(float(t)/.78,clamp(np.array(x)*amp+[side*np.sin(float(t)*np.pi*2/.78),0,0])) for t,x in v.items()]
   cc.channel('root',ch,seq)
 for n,d,a,z in [('sprint_start',.32,ZERO,[-14,9,12]),('sprint_end',.44,[-14,9,12],ZERO)]:
  c=C(n,d);c.rot('root',(0,a),(.75,add(z,[-.7,.6,.3])),(1,z)).pos('root',(0,[-.3,-.6,.7] if n.endswith('end') else ZERO),(1,ZERO if n.endswith('end') else [-.3,-.6,.7]))
 c=C('sprint_loop',.62,True);c.rot('root',(0,[-14,8,10]),(.25,[-12,9,12]),(.5,[-14,10,14]),(.75,[-12,9,12]),(1,[-14,8,10])).pos('root',(0,[-.4,-.5,.7]),(.25,[-.15,-.8,1]),(.5,[-.4,-.5,.7]),(.75,[-.65,-.8,.4]),(1,[-.4,-.5,.7]))
 for n,t,angle in [('aim_in_needle',.45,1.9),('aim_in_echo',.35,1.5),('aim_in_eclipse',.75,2.5),('aim_out',.34,-1.6)]:
  c=C(n,t);c.rot('gun_body',(0,ZERO),(.45,[angle,.6,angle*.7]),(.80,[-angle*.14,0,-.1]),(1,ZERO));c.pos('gun_body',(0,ZERO),(.45,[0,.18,.16]),(1,ZERO))
 for n,d,k in [('fire_needle',.46,1.0),('fire_echo_first',.34,.67),('fire_echo_second',.46,.83),('fire_eclipse',.69,1.42)]:
  c=C(n,d);c.rot('gun_body',(0,ZERO),(.08,mult([6.8,-.65,-1.3],k)),(.27,mult([3.2,-.28,-.7],k)),(.66,mult([-.46,.07,.15],k)),(1,ZERO)).pos('gun_body',(0,ZERO),(.08,[0,.22,1.45*k]),(.36,[0,.08,.62*k]),(.72,[0,-.012,-.09]),(1,ZERO)).rot('camera',(0,ZERO),(.10,[.74*k,-.09,0]),(.40,[-.12,0,0]),(1,ZERO)).rot('trigger',(0,ZERO),(.1,[-8,0,0]),(.45,ZERO),(1,ZERO))
  if 'echo' in n:c.pos('bolt',(0,ZERO),(.32,[0,0,1.15*k]),(.74,ZERO),(1,ZERO))
 c=C('bolt_needle',.96).base()
 c.hand('righthand',[(0,RIGHT,RA),(.13,target('righthand',411,304,30),[108,20,-148]),(.25,target('righthand',421,290,39),[111,28,-143]),(.47,target('righthand',391,275,38),[118,31,-132]),(.62,target('righthand',393,275,38),[118,31,-132]),(.80,target('righthand',421,289,38),[113,26,-143]),(1,RIGHT,RA)])
 c.rot('bolt_handle',(0,ZERO),(.19,ZERO),(.30,[0,0,29]),(.7,[0,0,29]),(.83,ZERO),(1,ZERO)).pos('bolt',(0,ZERO),(.27,ZERO),(.48,[0,0,1.65]),(.60,[0,0,1.65]),(.79,ZERO),(1,ZERO)).rot('gun_body',(0,ZERO),(.31,[1,-1.5,3.1]),(.69,[.7,-1.6,3.0]),(1,ZERO)).sound((.21,'bolt_unlock'),(.38,'bolt_movement'),(.48,'casing_ejection'),(.65,'bolt_return'),(.82,'bolt_lock'))
 c=C('cancel_echo',.23);c.pos('mode_selector',(0,[0,-.09,0]),(1,ZERO)).rot('gun_body',(0,[.42,0,-.35]),(1,ZERO))
 c=C('prepare_eclipse',1.8).base();c.rot('gun_body',(0,ZERO),(.21,[-2,-1,1.8]),(.59,[-.6,0,.6]),(1,[.12,0,0])).pos('gun_body',(0,ZERO),(.28,[0,-.19,.22]),(.72,[0,0,.10]),(1,[0,0,0])).pos('mode_selector',(0,ZERO),(.19,[.1,0,0]),(.63,[.1,0,0]),(1,ZERO));c.sound((.06,'eclipse_panel_unlock'),(.34,'bolt_movement'),(.94,'eclipse_ready'))
 c=C('ready_eclipse',1.2,True);c.pos('gun_body',(0,ZERO),(.50,[0,.008,.012]),(1,ZERO))
 c=C('cancel_eclipse',.41);c.rot('gun_body',(0,[.2,0,0]),(.4,[-1,0,.7]),(1,ZERO)).pos('mode_selector',(0,[.12,0,0]),(1,ZERO)).sound((.18,'eclipse_cancel'))
 c=C('recover_eclipse',3.2).base();c.rot('gun_body',(0,[2,-.6,-.7]),(.19,[.8,-.3,1.1]),(.38,[2,-1.8,2.4]),(.65,[.28,-.14,.7]),(1,ZERO))
 c.pos('bolt',(0,ZERO),(.22,ZERO),(.35,[0,0,1.8]),(.44,[0,0,1.8]),(.58,ZERO),(1,ZERO)).rot('bolt_handle',(0,ZERO),(.22,[0,0,28]),(.48,[0,0,28]),(.62,ZERO),(1,ZERO))
 c.hand('righthand',[(0,RIGHT,RA),(.14,target('righthand',416,301,66),[107,21,-147]),(.29,target('righthand',405,268,68),[115,29,-139]),(.46,target('righthand',396,273,69),[116,30,-139]),(.58,target('righthand',421,285,64),[109,24,-144]),(.71,RIGHT,RA),(1,RIGHT,RA)]).sound((.18,'bolt_unlock'),(.30,'casing_ejection'),(.48,'bolt_return'),(.6,'bolt_lock'))
 # Left gloved wrist and removable model magazine follow the SAME deliberate spatial path during each lift.
 for name,T,tilt in [('reload_tactical',2.8,11),('reload_empty',4.1,17),('reload_eclipse',4.8,23)]:
  c=C(name,T).base();out=np.array([-.4,-4.1,1.05]);keys=[(0,0),(.17,0),(.31,.18),(.47,1),(.56,1.04),(.74,.18),(.8,0),(.85,.04),(.90,0),(1,0)]
  c.pos('magazine',*[(f,mult(out,a))for f,a in keys]);c.rot('magazine',*[(f,mult([4,2,-6],a))for f,a in keys]);c.rot('gun_body',(0,ZERO),(.18,[2,-6,tilt]),(.50,[3,-8,tilt+2]),(.79,[2,-7,tilt]),(1,ZERO))
  mg=target('lefthand',533,330,-22);c.hand('lefthand',[(0,LEFT,LA),(.10,target('lefthand',641,308,-29),[110,-13,-149]),(.21,mg,[118,13,-144])]+[(f,add(mg,mult(out,a)),add([118,13,-144],mult([4,2,-6],a)))for f,a in keys if .21<f<.91]+[(.96,target('lefthand',653,292,-24),[108,-10,-148]),(1,LEFT,LA)])
  c.pos('magazine_release',(0,ZERO),(.17,ZERO),(.23,[-.10,0,0]),(.31,ZERO),(1,ZERO)).sound((.19,'magazine_release'),(.36,'magazine_removal'),(.74,'magazine_insertion'),(.83,'magazine_click'))
  if name!='reload_tactical':c.rot('bolt_handle',(0,ZERO),(.83,ZERO),(.88,[0,0,15]),(.98,ZERO),(1,ZERO))
 c=C('reload_interrupt',.38);c.rot('gun_body',(0,[1,-3,5]),(.41,[.5,-1.9,3.8]),(1,ZERO)).sound((.35,'inspect_movement'))
 c=C('empty_trigger',.16);c.rot('trigger',(0,ZERO),(.32,[-9,0,0]),(1,ZERO)).rot('gun_body',(0,ZERO),(.38,[.12,0,-.13]),(1,ZERO))
 c=C('check_magazine',1.2).base();c.rot('gun_body',(0,ZERO),(.28,[1,-6,17]),(.53,[2,-7,20]),(1,ZERO));c.hand('lefthand',[(0,LEFT,LA),(.36,target('lefthand',540,331,-22),[117,7,-148]),(.57,target('lefthand',541,326,-22),[118,8,-147]),(1,LEFT,LA)]).sound((.38,'magazine_check'))
 for s,z in [('needle','echo'),('echo','eclipse'),('eclipse','needle'),('echo','needle'),('needle','eclipse'),('eclipse','echo')]:
  T=.65 if {s,z}=={'echo','needle'} else 1.3;c=C('mode_'+s+'_to_'+z,T);a=poses(s);e=poses(z)
  for bn in sorted(set(a)|set(e)):
   spec=a.get(bn,{});fin=e.get(bn,{})
   for ch in sorted(set(spec)|set(fin)):
    delta=clamp(np.array(fin.get(ch,ZERO))-np.array(spec.get(ch,ZERO)))
    if not any(abs(w)>.00001 for w in delta):continue
    lead,end=(.17,.77) if 'sensor' in bn else (.32,.86) if 'shade' in bn else (.42,.94) if 'bipod' in bn else (.22,.8)
    c.channel(bn,ch,[(0,ZERO),(lead,ZERO),(end,delta),(1,delta)])
  c.pos('mode_selector',(0,ZERO),(.12,[.11,0,0]),(.34,[-.09,0,0]),(.56,ZERO),(1,ZERO)).sound((.05,'mode_selector'),(.24,'echo_sensor_close' if s=='echo' else 'echo_sensor_open' if z=='echo' else 'eclipse_panel_unlock'),(.66,'eclipse_panel_open' if z=='eclipse' else 'eclipse_panel_close' if s=='eclipse' else 'scope_cover'),(.95,'eclipse_ready' if z=='eclipse' else 'bolt_lock'))
 for name,k in [('zoom_in',1),('zoom_out',-1)]:
  c=C(name,.18);c.rot('scope_adjustment',(0,ZERO),(.55,[0,14*k,0]),(1,ZERO)).pos('scope_adjustment',(0,ZERO),(.38,[0,-.035,0]),(1,ZERO)).sound((.51,'scope_zoom_up' if k==1 else 'scope_zoom_down'))
 for name,D,z in [('bipod_deploy',.51,True),('bipod_retract',.47,False)]:
  c=C(name,D)
  for bn,ar in LEG_ART.items():
   right=bn.endswith('right');foot=bn.replace('bipod_','bipod_foot_')
   # Distinct but overlapping beats. Shoes follow the same sampled parent transform.
   keys=[(0.,0.),(.07 if not right else .18,0.),(.23 if not right else .34,.14),(.51 if not right else .62,.76),(.71 if not right else .84,1.018),(.88 if not right else .96,1.),(1.,1.)]
   if not z:keys=[(1-f,w)for f,w in keys[::-1]]
   c.rot(bn,*[(f,mult(ar,w))for f,w in keys]);c.rot(foot,*[(f,feet_inverse(mult(ar,w)))for f,w in keys])
  c.sound((.27,'bipod_deploy' if z else 'bipod_retract'))
 # Same performance relative to a different *static* native display, with no second application of the support angle.
 for src,spec in [('bipod_deploy','bipod_deploy_settle'),('bipod_retract','bipod_retract_from_supported')]:
  M[spec]=deepcopy(M[src])
  for bn,kv in M[spec]['bones'].items():
   if bn not in support_pose():continue
   rest=np.array(support_pose()[bn]['rotation'])
   kv['rotation']={t:delta_from_baked(rest,v) for t,v in kv['rotation'].items()}
 c=C('breath_hold',.52);c.pos('gun_body',(0,ZERO),(.38,[0,.04,.05]),(1,ZERO)).sound((.2,'breath_hold'))
 c=C('breath_recovery',1.16);c.rot('gun_body',(0,ZERO),(.27,[.55,0,.2]),(.60,[-.32,0,-.15]),(1,ZERO)).sound((.12,'breath_recovery'))
 for n,t,amount in [('cooling_start',.42,1),('cooling_loop',1.12,.20),('cooling_end',.6,-1)]:
  c=C(n,t,n.endswith('loop'))
  for bn,k in [('forearm_panel_top',1),('forearm_panel_bottom',-1)]:
   a=[0,.24*k,0]
   if n.endswith('loop'):c.pos(bn,(0,a),(.5,add(a,[0,.028*k,0])),(1,a))
   else:c.pos(bn,(0,ZERO if amount>0 else a),(.15,ZERO if amount>0 else a),(1,a if amount>0 else ZERO))
  if n=='cooling_start':c.sound((.15,n),(.32/t,'cooling_loop')) # 3.4 s recorded tail exactly once, never on the repeated visual loop
  elif n=='cooling_end':c.sound((.15,n))
 # A small, distinct graphic opening at 70 heat, not the much larger ECLIPSE silhouette.
 # No new audio IDs: warm vents use the existing recorded mechanical family; snapshot is silent.
 for name,tt,start,finish in [('heat_vent_open',.38,0,1),('heat_vent_close',.44,1,0),('heat_vent_held',.2,1,1)]:
  q=C(name,tt,name=='heat_vent_held')
  for bn,amount in [('forearm_panel_top',.69),('forearm_panel_bottom',-.56)]:
   q.pos(bn,(0,[0,start*amount,0]),(.16,[0,start*amount,0]),(1,[0,finish*amount,0]))
  if name!='heat_vent_held':q.sound((.36,'eclipse_panel_unlock' if finish else 'eclipse_panel_close'))
 for n,t,sty in [('inspect_standard',6,'standard'),('inspect_diagnostic',7,'diag'),('inspect_service',8,'service'),('inspect_rare',9,'rare')]:inspectgesture(n,t,sty)
 from rc3_motion import polish
 polish(M,C,RIGHT,LEFT,RA,LA)
 remap_hands(M);route_sleeves(M)
 # Native TaCZ action aliases reference the same genuinely authored performance; not counted as separate designs.
 for alias,key in {'shoot':'fire_needle','shoot_last':'fire_needle','bolt':'bolt_needle','inspect':'inspect_standard','inspect_empty':'check_magazine','run_start':'sprint_start','run':'sprint_loop','run_hold':'sprint_loop','run_end':'sprint_end','aim_start':'aim_in_needle','aim_end':'aim_out','ADS_up':'aim_in_needle','ADS_down':'aim_out','bipod_fold':'bipod_retract','zoom_step':'zoom_in','mode_reverse':'mode_echo_to_needle'}.items():M[alias]=deepcopy(M[key])
 C('aim',1,True).pos('gun_body',(0,ZERO))
 C('static_bolt_caught',.2,True).pos('bolt',(0,[0,0,1.5])).rot('bolt_handle',(0,[0,0,22]))
 c=C('bipod_deployed',.2,True)
 for b,ds in support_pose().items():
  if b.startswith('bipod'):c.rot(b,(0,ds['rotation']))
 encode_motion(M)
 return {'format_version':'1.8.0','animations':M}
if __name__=='__main__':
 a=make();dump(PACK/'animations/polaris.animation.json',a);dump(ROOT/'sources/animation-cue-sheet.json',{k:{'duration_seconds':v['animation_length'],'sounds':v.get('sound_effects',{})}for k,v in M.items()})
 print(len(M),'clips',sum(len(x)if isinstance(x,dict) else 1 for k,v in M.items()for e,z in v['bones'].items()for ch,x in z.items()),'keyframes')
