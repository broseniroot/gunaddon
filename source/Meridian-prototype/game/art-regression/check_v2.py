#!/usr/bin/env python3
"""Compare a full visual iteration to the *packaged* release. No game installs/edits, network or outside scripts.
Requires Python>=3.9, Pillow and numpy. Results distinguish static, native-render and actual-client coverage.
"""
import argparse,hashlib,io,json,math,pathlib,sys,zipfile
from itertools import product
from PIL import Image,ImageDraw
import numpy as np
P=pathlib.Path;N='kordon_precision';A=f'assets/{N}/';D=f'data/{N}/'
GAMEZIP='payload/tacz/Kordon-Precision.zip';CONTRACT='payload/config/paxi/datapacks/Kordon-Contracts.zip';JAR='payload/mods/Kordon-Ballistics.jar'
sha=lambda b:hashlib.sha256(b).hexdigest()
def readzip(b):
 src=io.BytesIO(b) if isinstance(b,bytes) else b
 with zipfile.ZipFile(src) as z:
  out={}
  for k in z.namelist():
   if k.endswith('/'):continue
   pp=pathlib.PurePosixPath(k)
   if k in out or '\\' in k or k.startswith('/') or '..' in pp.parts or pp.as_posix()!=k:raise ValueError('unsafe or duplicate path '+k)
   out[k]=z.read(k)
  return out
def fromdir(root):return {q.relative_to(root).as_posix():q.read_bytes() for q in sorted(P(root).rglob('*')) if q.is_file()}
def bundle(f):
 z=readzip(P(f));return readzip(z[GAMEZIP]),z[CONTRACT],z[JAR]
def from_layers(game,art): 
 orig=fromdir(game);b=fromdir(art);conflict=[k for k in set(orig)&set(b) if b[k]!=orig[k]]
 if conflict:raise ValueError('two distinct creators of '+','.join(conflict))
 return {**orig,**b}
def hashes(d):return {k:sha(v) for k,v in sorted(d.items())}
def diff(x,y):return sorted(k for k in set(x)|set(y) if x.get(k)!=y.get(k))
def ident(z,p):return json.loads(z[p])
def image(z,p):return Image.open(io.BytesIO(z[p])).convert('RGBA')
def game_id(ref):
 if not ref.startswith(N+':'):raise ValueError('expected our namespace: '+ref)
 return ref.split(':',1)[1]
def mask_geom(b):return [e['name'] for e in b]
class Report:
 def __init__(self):self.checks=[];self.stats={};self.failures=[]
 def test(self,cond,label,evidence=None):
  self.checks.append({'status':'PASS' if cond else 'FAIL','check':label,**({'evidence':evidence} if evidence is not None else {})})
  if not cond:self.failures.append(label)
def category_data(old,new,r):
 so={k:b for k,b in old.items() if k.startswith('data/') or k=='gunpack.meta.json'}
 sn={k:b for k,b in new.items() if k.startswith('data/') or k=='gunpack.meta.json'}
 mismatch=diff(so,sn);r.test(not mismatch,'ALL server gunpack data and registration unchanged',{'files':len(so),'mismatches':mismatch})
 other=[k for k in diff(old,new) if not any(k.startswith(A+prefix) for prefix in ('geo_models/','textures/','animations/','tacz_sounds/'))]
 r.test(not other,'only model/UV/animation/sound assets allowed to change',other)
 r.stats['changed_gamepack_paths']=diff(old,new)
 r.stats['old_server_files_sha256']=hashes(so);r.stats['new_server_files_sha256']=hashes(sn)
def model(z,path):return ident(z,A+'geo_models/'+path+'.json')['minecraft:geometry'][0]
def bone_map(g):return {b['name']:b for b in g['bones']}
def reduce_cube(c):return (c['origin'],c['size'],c.get('pivot'),c.get('rotation'),c.get('inflate',0))
def sig(g,name):
 xs=next(b for b in g['bones'] if b['name']==name);return (xs.get('parent'), xs.get('pivot',[0,0,0]), xs.get('rotation',[0,0,0]))
def reg_model(z,base,r):
 profiles={};gs={'gun/polaris_geo':'gun/lod/polaris','attachment/sever24_geo':'attachment/lod/sever24'}
 for n,lod in gs.items():
  fam=n.split('/')[0];static=r.stats.setdefault('models',{})
  for name in [n,lod]:
   g=model(z,name);old=model(base,name);bones=bone_map(g);faces=0;cubes=0;w=g['description']['texture_width'];h=g['description']['texture_height']
   valid=len(bones)==len(g['bones']);uv_ok=True;parents_ok=True;finite=True
   for k,b in bones.items():
    curr=k;visited=set()
    while curr:
     if curr in visited or curr not in bones:parents_ok=False;break
     visited.add(curr);curr=bones[curr].get('parent')
    for c in b.get('cubes',[]):
     cubes+=1;finite&=len(c['origin'])==len(c['size'])==3 and all(math.isfinite(v) for v in c['origin']+c['size']+c.get('rotation',[])+c.get('pivot',[])) and min(c['size'])>=0
     uv=c.get('uv',{})
     if isinstance(uv,dict):
      for face in uv.values():
       if not isinstance(face,dict):continue
       u,v=face['uv'];du,dv=face['uv_size'];faces+=1
       uv_ok &= min(u,u+du)>=-0.001 and max(u,u+du)<=w+0.001 and min(v,v+dv)>=-.001 and max(v,v+dv)<=h+.001
     else:valid=False
   r.test(valid and parents_ok and finite and uv_ok,f'{name}: finite mesh, parents, nonnegative sizes, all face UV inside atlas')
   old_n=sum(len(b.get('cubes',[]))for b in old['bones']);static[name]={'bones':len(bones),'cubes':cubes,'baseline_cubes':old_n,'faces':faces,'atlas':[w,h]}
   r.test(0<w<=1024 and 0<h<=1024 and cubes<620,f'{name}: lightweight budget')
  g=model(z,n);l=model(z,lod);ob=bone_map(model(base,n));bb=bone_map(g);bl=bone_map(l)
  anchors=(('scope_pos','muzzle_pos','muzzle_flash','shell','constraint','thirdperson_hand','fixed','ground','iron_view','idle_view','refit_view','camera','righthand','righthand_pos','lefthand','lefthand_pos') if fam=='gun' else ('scope_view','ocular_scope','division','rangefinder_text_show_pos'))
  missing=[a for a in anchors if a not in bb or a not in bl]
  moved=[a for a in anchors if a in bb and sig(g,a)!=sig(model(base,n),a)]
  r.test(not missing,f'{fam}: all native first/third-person attachment, hand or optical anchors',missing)
  # Same functional parents/neutral poses = no geometry-only knock-on to the inherited camera / animation.
  r.test(not moved,f'{fam}: existing pivot/parent/orientation of integration anchors preserved',moved)
  r.test(sum(len(b.get('cubes',[]))for b in l['bones'])<sum(len(b.get('cubes',[]))for b in g['bones']),fam+': LOD actually reduces cubes')
  profiles[fam]=g
 return profiles
def registered(z,prof,r):
 for suffix in ('','_taiga','_night'):
  for family,name,geo in (('guns','polaris','gun'),('attachments','sever24','attachment')):
   obj=ident(z,A+f'display/{family}/{name}{suffix}_display.json')
   for path in ('model','texture','slot','hud','animation','state_machine'):
    if path not in obj:continue
    dir,ext={'model':('geo_models/','.json'),'texture':('textures/','.png'),'slot':('textures/','.png'),'hud':('textures/','.png'),'animation':('animations/','.animation.json'),'state_machine':('scripts/','.lua')}[path]
    r.test(A+dir+game_id(obj[path])+ext in z,f'{name}{suffix}: {path} exact-case exists')
   for k,prefix,extension in [('model','geo_models/','.json'),('texture','textures/','.png')]:r.test(A+prefix+game_id(obj['lod'][k])+extension in z,f'{name}{suffix}: LOD {k} exact-case exists')
   tex=image(z,A+'textures/'+game_id(obj['texture'])+'.png');dims=(prof[geo]['description']['texture_width'],prof[geo]['description']['texture_height'])
   r.test(tex.size==dims,f'{name}{suffix}: model and texture dimensions match')
   if geo=='attachment':
    b=bone_map(prof['attachment']);division=b['division'];alpha_stats=[]
    for cube in division.get('cubes',[]):
     for side,f in cube['uv'].items():
      u,v=f['uv'];dx,dy=f['uv_size'];box=(int(min(u,u+dx)),int(min(v,v+dy)),int(max(u,u+dx)),int(max(v,v+dy)))
      if box[2]-box[0]<10 or box[3]-box[1]<10:continue
      a=np.asarray(tex.crop(box))[:,:,3];y,x=np.array(a.shape)//2
      alpha_stats.append([round(float((a>8).mean()),4),int(a[max(0,y-3):y+4,max(0,x-3):x+4].max()),int(max(a[0,0],a[-1,-1]))])
    r.test(any(.001<v[0]<.25 and v[1]>50 and v[2]<50 for v in alpha_stats),name+suffix+': real atlas reticle ink centered, corner transparent',alpha_stats)
 for tex,size in [('gun/slot/polaris',(128,128)),('attachment/slot/sever24',(128,128)),('gun/hud/polaris',(384,128))]:
  im=image(z,A+'textures/'+tex+'.png');a=np.asarray(im);ink=a[:,:,3]>24
  bbox=im.getchannel('A').getbbox(); r.test(im.size==size and .003<float(ink.mean())<.85 and bbox is not None and len(np.unique(a[ink,:3],axis=0))>7,tex+': readable non-empty icon on transparent background',{'size':im.size,'pixel_fraction':round(float(ink.mean()),3),'content_bounds':bbox})
forbidden_pieces=['key.keyboard.','options.txt']
def anim(z,base,prof,r):
 path=A+'animations/polaris.animation.json';an=ident(z,path)['animations'];old=ident(base,path)['animations'];bones=bone_map(prof['gun'])
 r.test(set(old)<=set(an),'all 26 original named action states retained',sorted(set(old)-set(an)))
 req={'bolt':1.15,'reload_empty':4.0,'reload_tactical':3.0,'draw':.85,'put_away':.55}
 r.test(all(abs(an[k]['animation_length']-v)<1e-4 for k,v in req.items()),'physical action clip lengths still match server feed and finish timing')
 tb=[]
 for k,o in an.items():
  for name in o.get('bones',{}):
   if name not in bones:tb.append(k+':'+name)
 r.test(not tb,'animation channels reference present gun/hand/camera bones',tb)
 for k in ('static_idle','draw','put_away','inspect','reload_empty','reload_tactical','bolt'):
  r.test(all(b in an[k]['bones'] for b in ('righthand','lefthand')),'both native arm channels remain in '+k)
 r.test(all('camera' in an[k]['bones'] for k in ('shoot','shoot_last')),'camera recoil channels retained for both shot clips')
 observed=[]
 for k,o in an.items():
  for tm,fx in o.get('sound_effects',{}).items():
   for elem in fx if isinstance(fx,list) else [fx]:
    s=elem['effect'];observed.append(A+'tacz_sounds/'+game_id(s)+'.ogg' in z and 0<=float(tm)<=o['animation_length'])
 r.test(all(observed) and len(observed)>=15,'clip time-indexed sound effects link to actual OGG inside clip',len(observed))
def worldverts(g,drop):
 bm=bone_map(g)
 def rot(deg):
  x,y,z=np.radians(deg);sx,sy,sz=np.sin([x,y,z]);cx,cy,cz=np.cos([x,y,z]);return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
 def rotate(v,d,p):return (v-p)@rot(d).T+p
 faces=[];tri=((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))
 for name,b in bm.items():
  if drop(name):continue
  for c in b.get('cubes',[]):
   size=np.array(c['size'],float);o=np.array(c['origin'],float);inflate=c.get('inflate',0);vs=np.array([o-inflate+(size+2*inflate)*np.array(b) for b in product([0,1],repeat=3)])
   if 'rotation' in c:vs=rotate(vs,c['rotation'],np.array(c.get('pivot',[0,0,0])))
   it=name
   while it:
    bb=bm[it]
    if 'rotation' in bb:vs=rotate(vs,bb['rotation'],np.array(bb.get('pivot',[0,0,0])))
    it=bb.get('parent')
   faces.extend([vs[list(face)] for face in tri])
 return np.array(faces)
def silhouettes(old,new,output):
 def geometry(z):
  g=model(z,'gun/polaris_geo');p=model(z,'attachment/sever24_geo')
  gun=worldverts(g,lambda s:'hand' in s or s in ('shell','muzzle_flash','camera','constraint'))
  sc=worldverts(p,lambda s:s in ('division','rangefinder_text_show_pos','scope_view','ocular_scope'))
  mount=bone_map(g)['scope_pos']['pivot']
  return np.concatenate((gun,sc+np.array(mount)),axis=0)
 old3=geometry(old);new3=geometry(new);canv=[];stats={}
 for label,az,ele in [('side',0,0),('three_quarter',28,12),('overhead',0,74)]:
  az,ele=np.radians([az,ele]);right=np.array([np.sin(az),0,-np.cos(az)]);up=np.array([-np.sin(ele)*np.cos(az),np.cos(ele),-np.sin(ele)*np.sin(az)])
  # Common frame for both inputs, so inflating/panning a revision cannot disguise same silhouette.
  aa=[np.stack((m@right,-m@up),axis=-1) for m in (old3,new3)]
  points=np.concatenate([q.reshape(-1,2) for q in aa]);mn=points.min(0);mx=points.max(0);s=min(630/(mx[0]-mn[0]),195/(mx[1]-mn[1]));xy=(np.array([654,217])-(mx-mn)*s)/2;views=[]
  for polys in aa:
   im=Image.new('1',(654,217));dr=ImageDraw.Draw(im)
   for poly in polys:dr.polygon([tuple(x) for x in ((poly-mn)*s+xy)],fill=1)
   views.append(np.asarray(im))
  o,n=views;both=o&n;u=o|n;stats[label]={'jaccard':round(float(both.sum()/max(1,u.sum())),4),'new_only':int((n&~o).sum()),'old_only':int((o&~n).sum())}
  col=np.full((217,654,3),(16,23,30),dtype=np.uint8);col[both]=[157,171,179];col[n&~o]=[242,192,99];col[o&~n]=[87,130,198];canv.append(Image.fromarray(col))
 if output:
  im=Image.new('RGB',(654,217*3),(16,23,30))
  for i,p in enumerate(canv):im.paste(p,(0,i*217))
  im.save(output)
 return stats
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--baseline',required=True,type=P);ap.add_argument('--sibling-baseline',type=P);ap.add_argument('--game',type=P);ap.add_argument('--art',type=P);ap.add_argument('--bundle',type=P);ap.add_argument('--contracts',type=P);ap.add_argument('--sidecar',type=P);ap.add_argument('--self-check',action='store_true');ap.add_argument('--out',required=True,type=P);args=ap.parse_args();args.out.mkdir(parents=True,exist_ok=True)
 base,bc,bj=bundle(args.baseline);r=Report();r.stats['baseline_outer_sha256']=sha(args.baseline.read_bytes())
 if args.sibling_baseline:
  o,c,j=bundle(args.sibling_baseline);r.test(hashes(o)==hashes(base) and c==bc and j==bj,'packaged v1 client/server gameplay baseline identical')
 if args.bundle:cand,cc,cj=bundle(args.bundle);r.stats['candidate_outer_sha256']=sha(args.bundle.read_bytes())
 else:cand=from_layers(args.game,args.art);cc=args.contracts.read_bytes();cj=args.sidecar.read_bytes()
 category_data(base,cand,r);r.test(cc==bc,'entire contracts archive byte-identical',{'sha256':sha(cc),'entries':len(readzip(cc))});r.test(cj==bj,'entire Java17 companion JAR byte-identical',{'sha256':sha(cj)})
 r.test(all(k==k.lower() for k in cand if k.startswith(('assets/','data/'))),'all resource paths exact lower-case')
 # Missing development files are recorded as failed checks, not an apparently green partial report.
 prof={}
 for label,func in [('complete mesh graph',lambda:prof.update(reg_model(cand,base,r))),('resolvable native presentation',lambda:registered(cand,prof,r)),('animation channels',lambda:anim(cand,base,prof,r))]:
  try:func()
  except (KeyError,ValueError,TypeError,IndexError,OSError) as er:r.test(False,label,str(er))
 try:st=silhouettes(base,cand,args.out/'silhouette-deltas.png')
 except (KeyError,ValueError,TypeError,IndexError,OSError) as er:r.test(False,'silhouette renderable',str(er));st={}
 r.stats['comparison_silhouettes']=st
 geomchanged=[k for k in diff(base,cand) if k.startswith(A+'geo_models/')];fullchanged=all(A+'geo_models/'+k+'.json' in geomchanged for k in ('gun/polaris_geo','attachment/sever24_geo'))
 if not args.self_check:r.test(fullchanged,'actual full gun AND optic geometry changed, not a presentation photo or recolor');r.test(any(v['jaccard']<.975 for v in st.values()),'silhouette moves visibly in at least one fixed orthographic view',st)
 else:r.test(not fullchanged and all(v['jaccard']==1 for v in st.values()),'null baseline comparison exact')
 report={'kind':'static asset and release parity; not an actual client view or GPU benchmark','passed':sum(c['status']=='PASS'for c in r.checks),'failed':len(r.failures),'checks':r.checks,'evidence':r.stats};(args.out/'independent-v2-qa.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
 print(json.dumps({'passed':report['passed'],'failures':r.failures,'diff':len(r.stats['changed_gamepack_paths']),'silhouettes':st},ensure_ascii=False));return 1 if r.failures else 0
if __name__=='__main__':raise SystemExit(main())
