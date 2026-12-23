"""Original game animation choreography. Timelines use fictional animation clips, never real-world instructions."""
from meshkit import *
import copy
ART=Path(__file__).resolve().parent.parent; P=ART/'pack/assets/kordon_precision'; X,Y,Z=0,1,2; N=(0,0,0)
basehand={'righthand':{'rotation':[99,17,-172],'position':[-6.40,-16.43,-.31],'scale':[1,1.32,1]},'lefthand':{'rotation':[105,-23,-154],'position':[6.68,-13.83,-16.85],'scale':[1,1.40,1]}}
def curve(items,base=None):
    t=np.array([e[0]for e in items]);v=np.array([e[1]for e in items],float)
    if base is not None:v+=np.array(base)
    out={}
    for a in range(len(t)-1):
        n=max(2,min(10, math.ceil((t[a+1]-t[a])*13)));times=np.linspace(0,1,n+1)[:-1]
        for u in times:
            # cubic ease with zero derivative at authored holds, no overshoot
            g=u*u*(3-2*u);out[f'{t[a]+u*(t[a+1]-t[a]):.4f}']=clamp(v[a]*(1-g)+v[a+1]*g)
    out[f'{t[-1]:.4f}']=clamp(v[-1]);return out
def track(items,b=None):return curve(items,b)
def clip(length,bones,sfx=None,loop=False):
 j={'animation_length':length,'bones':bones}
 if loop:j['loop']=True
 if sfx:j['sound_effects']={str(t):{'effect':'kordon_precision:polaris/'+s} for t,s in sfx}
 return j
def hand(side,positions=None,rotations=None):
 b=copy.deepcopy(basehand[side])
 if positions:b['position']=track(positions,b['position'])
 if rotations:b['rotation']=track(rotations,b['rotation'])
 return b
def rootrot(pts):return {'rotation':track(pts)}
def build():
 a={}
 a['static_idle']=clip(.1,dict(basehand, constraint={'rotation':[.15,.15,.22],'position':[0,.05,.05]}),loop=True)
 a['idle']=clip(3.6,{'root':{'rotation':track([(0,N),(.75,[.15,.05,.28]),(1.7,[0,-.12,.04]),(2.65,[-.13,.09,-.32]),(3.6,N)]),'position':track([(0,N),(.85,[.04,.10,0]),(2.6,[-.028,-.095,0]),(3.6,N)])}},loop=True)
 for mode in ('draw','put_away'):
    if mode=='draw':
       dt=.85; rt=[(0,[-18,11,25]),(.16,[-12,9,21]),(.48,[2.4,-1,3.5]),(.68,[-.9,.4,-.8]),(.85,N)];ps=[(0,[3,-5,2]),(.21,[1.6,-3,1]),(.54,[0,.13,-.14]),(.85,N)]
    else:
       dt=.55;rt=[(0,N),(.12,[1.1,2,1.5]),(.33,[-7,9,14]),(.55,[-18,13,26])];ps=[(0,N),(.15,[.1,.16,-.1]),(.55,[2.9,-5.0,1.8])]
    a[mode]=clip(dt,{'root':{'rotation':track(rt),'position':track(ps)},**basehand},[(.04,mode)])
 for mode in ('shoot','shoot_last'):
    frames=[(0,N),(.035,[-4.1,.46,.55]),(.080,[-5.4,.12,1.05]),(.17,[-2.1,-.28,-.20]),(.35,[.55,.09,-.1]),(.48,[.18,0,.03]),(.56,N)]
    a[mode]=clip(.56,{'root':{'rotation':track(frames),'position':track([(0,N),(.04,[.03,.18,1.42]),(.09,[.02,.32,1.58]),(.22,[-.02,.21,.53]),(.40,[0,-.07,-.21]),(.56,N)])},'camera':rootrot([(0,N),(.06,[-.28,0,.18]),(.20,[.14,0,-.04]),(.45,N),(.56,N)])})
 a['bolt']=clip(1.15,{
   'root':rootrot([(0,N),(.22,[1.8,-1.1,-3.3]),(.47,[3.8,-1.3,-4.6]),(.72,[2.8,-.8,-1.9]),(1.15,N)]),
   'handle':rootrot([(0,N),(.16,N),(.30,[0,0,-38]),(.72,[0,0,-38]),(.88,N),(1.15,N)]),
   'bolt':{'position':track([(0,N),(.26,N),(.49,[0,0,2.8]),(.56,[0,0,3.05]),(.74,N),(1.15,N)])},
   'righthand':hand('righthand',[(0,N),(.18,[-.75,1.2,-2.05]),(.30,[-1.45,2.7,-2.13]),(.50,[-1.47,2.66,.58]),(.74,[-1.46,2.62,-2.14]),(.89,[-1.10,1.35,-1.64]),(1.15,N)],[(0,N),(.30,[12,3,19]),(.77,[8,3,16]),(1.15,N)]),'lefthand':hand('lefthand')},
   [(.19,'bolt_open'),(.48,'shell_eject'),(.76,'bolt_close'),(.92,'shell_drop')])
 a['static_bolt_caught']=clip(.12,{'bolt':{'position':[0,0,.10]}},loop=True)
 for name,dt,lock in [('reload_tactical',3.0,2.30),('reload_empty',4.0,3.20)]:
    t0=.38;take=.63;low=1.06;mid=lock*.64; transit=lock-.38; rise=lock-.13;end=dt
    a[name]=clip(dt,{
      'root':rootrot([(0,N),(t0,[2.2,-4,5]),(low,[2,-9,12]),(mid,[2.4,-8.7,12.4]),(rise,[2.0,-6.8,8.5]),(lock+.13,[1.3,-3.3,2.7]),(dt,N)]),
      'mag':{'position':track([(0,N),(take,N),(low,[1.40,-7.9,1.05]),(mid,[1.98,-8.9,1.93]),(transit,[.74,-4.5,1.16]),(rise,[.17,-.83,.22]),(lock,N),(dt,N)]),'rotation':track([(0,N),(take,N),(low,[6,2,11]),(mid,[8,2,14]),(transit,[4,.7,6]),(lock,N),(dt,N)])},
      'lefthand':hand('lefthand',[(0,N),(take,[.92,-3.25,7.55]),(low,[2.32,-11.15,8.6]),(mid,[2.9,-12.15,9.48]),(transit,[1.66,-7.75,8.71]),(rise,[1.09,-4.08,7.77]),(lock,[.92,-3.25,7.55]),(dt,N)],[(0,N),(take,[8,8,10]),(low,[18,5,18]),(mid,[15,4,20]),(lock,[8,8,11]),(dt,N)]),
      'righthand':hand('righthand')},[(.10,'cloth'),(take,'mag_out'),(lock,'mag_in'),(dt-.22,'reload_settle')])
    if name=='reload_empty':
       a[name]['bones']['handle']=rootrot([(0,N),(lock,N),(lock+.14,[0,0,-30]),(lock+.43,[0,0,-30]),(lock+.56,N),(dt,N)])
       a[name]['bones']['bolt']={'position':track([(0,N),(lock+.10,N),(lock+.29,[0,0,1.7]),(lock+.46,N),(dt,N)])}
       a[name]['sound_effects'][str(lock+.12)]={'effect':'kordon_precision:polaris/bolt_open'}
       a[name]['sound_effects'][str(lock+.43)]={'effect':'kordon_precision:polaris/bolt_close'}
 for name in ('inspect','inspect_empty'):
    dt=3.45
    a[name]=clip(dt,{'root':{'rotation':track([(0,N),(.49,[5,10,-15]),(.96,[9,18,-24]),(1.52,[9,18,-24]),(2.13,[2,-8,14]),(2.52,[2,-9,14]),(3.14,[-.7,-.4,-1]),(dt,N)]),'position':track([(0,N),(.92,[-.25,.50,.3]),(1.52,[-.25,.50,.3]),(2.22,[.34,.13,.15]),(2.62,[.34,.13,.15]),(dt,N)])},'righthand':hand('righthand'),'lefthand':hand('lefthand',[(0,N),(.81,[.5,-.70,1.15]),(1.52,[.5,-.70,1.15]),(2.18,[-.2,-.24,.35]),(dt,N)])},[(.14,'inspect'),(2.05,'cloth')])
 sprint=(-18,21,-19)
 a['run_start']=clip(.46,{'root':{'rotation':track([(0,N),(.20,[-9,11,-12]),(.38,[-18.5,21.5,-20]),(.46,sprint)]),'position':track([(0,N),(.46,[1.1,-1.6,.2])])}})
 a['run']=clip(.74,{'root':{'rotation':track([(0,sprint),(.17,[-16.3,20.2,-21.2]),(.37,[-18.2,21,-19.6]),(.56,[-19.4,22.2,-17.2]),(.74,sprint)]),'position':track([(0,[1.1,-1.6,.2]),(.19,[.91,-1.32,.13]),(.38,[1.1,-1.59,.2]),(.56,[1.29,-1.73,.28]),(.74,[1.1,-1.6,.2])])}},loop=True)
 a['run_hold']=clip(.2,{'root':{'rotation':list(sprint),'position':[1.1,-1.6,.2]}},loop=True)
 a['run_end']=clip(.43,{'root':{'rotation':track([(0,sprint),(.23,[-4.1,8,-6]),(.36,[.25,-.60,.40]),(.43,N)]),'position':track([(0,[1.1,-1.6,.2]),(.43,N)])}})
 a['aim_start']=clip(.44,{'root':rootrot([(0,N),(.16,[-.88,.75,-1.5]),(.30,[.6,-.44,.61]),(.44,N)])})
 a['aim']=clip(2.85,{'root':rootrot([(0,N),(.72,[.06,.015,.03]),(1.42,N),(2.14,[-.055,-.024,-.027]),(2.85,N)])},loop=True)
 a['aim_end']=clip(.35,{'root':rootrot([(0,N),(.13,[.85,-.45,1.28]),(.25,[-.32,.2,-.4]),(.35,N)])})
 a['ADS_up']=copy.deepcopy(a['aim_start']);a['ADS_down']=copy.deepcopy(a['aim_end'])
 for name,openit in [('bipod_deploy',True),('bipod_fold',False),('bipod_deployed',True)]:
    dt=.58;near=[0,0,0];bo={}
    for sg,k in [(-1,'bipod_L'),(1,'bipod_R')]:
      far=[82,0,sg*22]; start,end=(near,far) if openit else (far,near)
      bo[k]={'rotation':list(far) if name=='bipod_deployed' else track([(0,start),(.10,start),(.46,end),(.58,end)])}
    a[name]=clip(dt,bo,None if name=='bipod_deployed' else [(.41,'bipod' if openit else 'bipod_fold')],loop=name=='bipod_deployed')
 a['breath_hold']=clip(1.8,{'root':rootrot([(0,N),(.35,[-.16,.1,.08]),(1.2,[-.16,.1,.08]),(1.8,N)])},[(.10,'breath')])
 a['zoom_step']=clip(.28,{'root':rootrot([(0,N),(.12,[.12,-.4,.68]),(.28,N)])},[(.08,'zoom')])
 return {'format_version':'1.8.0','animations':a}
def main():
 p=P/'animations/polaris.animation.json';p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(build(),separators=(',',':'))+'\n');print(len(build()['animations']),'clips')
if __name__=='__main__':main()
