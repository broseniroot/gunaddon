"""Reopen each editor file; compare displayed geometry and UV with native split pair and standalone HTML."""
import sys,re,base64,io
from pathlib import Path
ART=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ART/'src'))
from build import *
from scipy.ndimage import label
modes=['needle','echo','eclipse'];html=(PRE/'Polaris-047-3D.html').read_text();payload=json.loads(re.search(r'let payload=(\[.*?\]),meshes=',html).group(1))
def readbb(p):
 o=json.loads(p.read_text());eid={e['uuid']:e for e in o['elements']};seen=set();bones=[]
 def walk(g,par=None):
  b={'name':g['name'],'pivot':g['origin'],'rotation':g['rotation'],'cubes':[]};bones.append(b)
  if par:b['parent']=par
  for c in g['children']:
   if isinstance(c,dict):walk(c,g['name']);continue
   e=eid[c];assert c not in seen;seen.add(c);cubes={};pos=np.array(e['from'])
   for n,u in e['faces'].items():
    x,y,u1,v=u['uv'];cubes[n]={'uv':[x,y],'uv_size':[u1-x,v-y]}
   b['cubes'].append({'origin':e['from'],'pivot':e['origin'],'rotation':e['rotation'],'size':np.asarray(e['to'])-pos,'uv':cubes})
 for g in o['outliner']:walk(g)
 assert seen==set(eid)
 # Stable serialization order independent of outliner/nested ordering.
 return {'minecraft:geometry':[{'bones':bones}]},o
def key(face):return(face[4],*np.round(face[0].flatten(),5),*np.round(face[2]['uv']+face[2]['uv_size'],5))
results={}
for ix,mode in enumerate(modes):
 b,o=readbb(ART/'sources'/('Polaris-047-Complete-'+mode.upper()+'.bbmodel'))
 t=Image.open(PACK/'textures/gun/uv/polaris.png');expected=compose(getg(mode,supported=False),t,mode);actual=list(tree_faces(b,np.asarray(t),skip=SKIP))
 assert len(actual)==len(expected) and sorted(map(key,expected))==sorted(map(key,actual)),mode
 for i,(sf,*_) in enumerate(SKINS.values()):
  assert base64.b64decode(o['textures'][i]['source'].split(',')[1])==(PACK/('textures/gun/uv/polaris'+sf+'.png')).read_bytes()
 # Web viewer uses the documented display state for each mode, incl. supported Eclipse.
 args=compose(getg(mode),t,mode);p=np.frombuffer(base64.b64decode(payload[ix]),dtype='<i2').reshape(-1,8)
 assert len(p)==len(args)*6;ex=[]
 for w,n,uv,tx,k in args:
  X,Y=uv['uv'];U,V=uv['uv_size'];co=np.array([(X,Y),(X+U,Y),(X+U,Y+V),(X,Y+V)])
  for j in [0,1,2,0,2,3]:ex.append([*(w[j]*480),*(n*30000),*(co[j]*48)])
 assert np.array_equal(np.rint(ex).astype('<i2'),p)
 cc=[]
 for i in (0,1):
  A=np.asarray(Image.open(PRE/f'V4-assembled-{mode}-{i}.png'))[:,:,3]>180;s=label(A,np.ones((3,3),int))[1];cc.append(s);assert s==1
 results[mode]={'editor_complete_reread_and_uv_match':True,'selfcontained_skin_atlases':len(o['textures']),'editor_four_sided_faces_per_mode':len(actual),'web_packed_vertex_records_match':len(p),'connected_silhouette_components_two_views':cc}
dump(ART/'tests/art4-roundtrip.json',results);print(results)
