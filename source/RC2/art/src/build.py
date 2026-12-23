from model import *
from fk047 import geoplane
from lod import combined
from meshkit import VERTS,FACE_IDS,rotation
import time
def cull(g):
 """Cull faces entirely contained in a rigid sibling; never cull between animated siblings."""
 for b in g['minecraft:geometry'][0]['bones']:
  cs=b.get('cubes',[])
  if len(cs)<2:continue
  X=[]
  for c in cs:
   o=np.array(c['origin']);s=np.array(c['size']);pv=np.array(c.get('pivot',b['pivot']));r=rotation(c.get('rotation',[0,0,0]));vs=(o+VERTS*s-pv)@r.T+pv;X.append((vs,r,pv,o,s))
  rs=np.array([a[1] for a in X]);ps=np.array([a[2] for a in X]);os=np.array([a[3] for a in X]);ss=np.array([a[4] for a in X]);opaque=np.array([all(z>.025 for z in c['size']) and 'display' not in b['name'] for c in cs])
  for i,(c,(vs,r,pv,o,sz)) in enumerate(zip(cs,X)):
   for f in list(c.get('uv',{})):
    ids=FACE_IDS[f];vf=vs[ids];center=np.mean(vf,axis=0);normal=center-np.mean(vs,axis=0);normal/=np.linalg.norm(normal) or 1
    # Truncate microscopic seams only; corner inclusion in convex cube is exact.
    ws=(vf-center)*.9995+center+normal*.00013
    pts=np.einsum('nki,nij->nkj',ws[None,:,:]-ps[:,None,:],rs)+ps[:,None,:]-os[:,None,:]
    inside=((pts>=-.00006)&(pts<=ss[:,None,:]+.00006)).all(axis=(1,2));inside[i]=False
    if (inside&opaque).any():del c['uv'][f]
 return g
def export():
 tm=time.time()
 for skin,(suff,*_) in SKINS.items():
  a=make_atlas(skin)
  for part,bn in [('gun','polaris'),('attachment','horizon24')]:
   folder=PACK/'textures'/part/'uv';folder.mkdir(parents=True,exist_ok=True);a.save(folder/(bn+suff+'.png'),optimize=True)
 for mode in ('needle','echo','eclipse'):
  mo='' if mode=='needle' else '_'+mode
  for L in (0,1):
   pair=combined(L)
   for q,bn in zip(pair,('polaris','horizon24')):
    master=cull(q.geom(bn,uv_for(mode)))
    for supported in ([False,True] if q.kind=='gun' else [False]):
     extra='_supported' if supported else ''
     gp=PACK/'geo_models'/q.kind/(('lod/'+bn+mo+extra+'.json') if L else (bn+mo+extra+'_geo.json'))
     dump(gp,geoplane(bake_pose(master,poses(mode,supported))))
    g=bake_pose(master,poses(mode,False))
    if L==0 and mode=='needle':
     anim=PACK/'animations/polaris.animation.json';aa=json.loads(anim.read_text()) if anim.exists() else None
     ts=[PACK/'textures'/q.kind/'uv'/(bn+suff+'.png') for suff,*_ in SKINS.values()]
     dump(ROOT/'sources'/(bn+'.bbmodel'),to_bbmodel(g,ts,bn,q.labels,aa))
    print(mode,q.kind,L,len(q.parts),sum(len(c['uv']) for b in g['minecraft:geometry'][0]['bones'] for c in b.get('cubes',[]))*2)
 print('elapsed',time.time()-tm)
def getg(mode,lod=False,supported=None):
 if supported is None:supported=mode=="eclipse" # exhibition views only; authoritative display explicitly selects support state
 mo='' if mode=='needle' else '_'+mode
 def one(p,n):
  k=n+mo+('_supported' if p=='gun' and supported else '')
  return geoplane(json.loads((PACK/'geo_models'/p/(('lod/'+k+'.json') if lod else k+'_geo.json')).read_text()))
 return [one('gun','polaris'),one('attachment','horizon24')]
def gallery():
 rows=[]
 for mode in ('needle','echo','eclipse'):
  gs=getg(mode);tx=Image.open(PACK/'textures/gun/uv/polaris.png');fs=compose(gs,tx,mode);im=render(fs,(1,.055,-.165),(1254,374),center=p3(627,229),span=70.7,ss=2);bg=Image.new('RGB',im.size,(202,202,198));bg.paste(im,mask=im.getchannel('A'));d=ImageDraw.Draw(bg);d.text((22,12),{'needle':'01   ИГЛА','echo':'02   ЭХО','eclipse':'03   ЗАТМЕНИЕ'}[mode],font=ff(23,True),fill=(32,38,43));rows.append(bg)
 o=Image.new('RGB',(1254,1126),(66,69,72));[o.paste(r,(0,i*376)) for i,r in enumerate(rows)];o.save(PRE/'E-01-047-modes-actual.jpg',quality=95)
 for mode in ('needle','echo','eclipse'):
  fs=compose(getg(mode),Image.open(PACK/'textures/gun/uv/polaris.png'),mode);im=render(fs,(.9,.31,-.52),(1290,560),.89,ss=2);simple_plate(im,PRE/(mode+'-three-quarter.png'),mode.upper()+'   /   OBJECT 047')
if __name__=='__main__':
 export();gallery()
