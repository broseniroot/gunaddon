"""Editable Blender studio scene. Builds genuine game cube/UV mesh and both textures; no reference footage used in scenery."""
from pathlib import Path
import json,math,sys,os,time
import bpy,numpy as np
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;O=P.parent/'out';O.mkdir(exist_ok=True);D=P/'original'
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def setengine(eng):
 sc.render.engine=eng
 if eng=='CYCLES':sc.cycles.samples=8;sc.cycles.use_denoising=False;sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=2;sc.cycles.glossy_bounces=2
setengine('CYCLES');sc.render.resolution_x=1920;sc.render.resolution_y=1080;sc.render.resolution_percentage=100;sc.render.fps=24;sc.frame_start=1;sc.frame_end=168
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.render.film_transparent=False;sc.render.image_settings.compression=19
sc.world=bpy.data.worlds.new('Сумеречное заполнение');sc.world.use_nodes=True;sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.085,.124,.185,1);sc.world.node_tree.nodes.get('Background').inputs[1].default_value=.29
sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.view_settings.exposure=.62
def material(name,color,rough=.48,metal=.0,em=0,texture=None):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;n=m.node_tree.nodes;bs=n.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*color,1);bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 if em:bs.inputs['Emission Color'].default_value=(*color,1);bs.inputs['Emission Strength'].default_value=em
 if texture:
  it=n.new('ShaderNodeTexImage');it.name='Утверждённая игровая UV';it.image=bpy.data.images.load(str(D/texture),check_existing=True);it.image.pack();it.interpolation='Closest';m.node_tree.links.new(it.outputs['Color'],bs.inputs['Base Color']);m.node_tree.links.new(it.outputs['Alpha'],bs.inputs['Alpha'])
 return m
def collection(n):
 q=bpy.data.collections.new(n);sc.collection.children.link(q);return q
stage=collection('Studio • Meridian gallery');weapon=collection('POLARIS • actual Art12 geometry');lights=collection('Lighting rig')
def obj(name,verts,faces,coll,mat):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);coll.objects.link(o);o.data.materials.append(mat);return o
def cub(name,c,sz,mat,bevel=0):
 x,y,z=(s/2 for s in sz)
 v=[(a*x+c[0],b*y+c[1],e*z+c[2])for a,b,e in ((-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1))]
 o=obj(name,v,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],stage,mat)
 if bevel:be=o.modifiers.new('Ground edges','BEVEL');be.width=bevel;be.segments=2
 return o
wall=material('Graphite architectural enamel',(.062,.080,.101),.43,.26);piers=material('Cast graphite uprights',(.088,.107,.13),.39,.34);ceiling=material('Ceiling velvet',(.041,.052,.069),.6,.09)
floor=material('Brushed basalt · floor',(.078,.094,.113),.31,.31)
ns=floor.node_tree.nodes;lk=floor.node_tree.links;bs=ns.get('Principled BSDF');tex=ns.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=3.8;tex.inputs['Detail'].default_value=3.2;tex.inputs['Roughness'].default_value=.68
coords=ns.new('ShaderNodeTexCoord');lk.new(coords.outputs['Object'],tex.inputs['Vector']);r=ns.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.22,.22,.22,1);r.color_ramp.elements[1].color=(.48,.48,.48,1);lk.new(tex.outputs['Fac'],r.inputs[0]);lk.new(r.outputs['Color'],bs.inputs['Roughness'])
line=material('Recess / near-black',(.014,.021,.03),.7,.1);led=material('Diffused pearl · cool',(.69,.83,.98),.5,.03,4.5)
cub('floor',(0,12,-.23),(6.5,35,.42),floor,.015);cub('ceiling',(0,12,3.85),(6.6,35,.19),ceiling,.015);cub('end wall',(0,27.5,1.9),(6.6,.45,3.9),wall,.05)
for side in [-1,1]:
 cub('side backing',(side*3.22,11.7,1.84),(.32,35,3.82),line,.012)
 for j in range(9):
  y=-2.8+j*3.6
  cub('individually inset panel %d-%d'%(side,j),(side*3.15,y,1.81),(.19,3.565,3.59),wall,.025)
  cub('wall shoe',(side*3.03,y,.105),(.08,3.55,.2),piers,.009)
  cub('upright / first row',(side*(3.01 if side==-1 else 3.09),y-1.79,1.82),(.23,.15,3.64),piers,.015)
  cub('indirect light trough',(side*3.015,y,3.63),(.16,3.54,.14),line,.012)
  cub('pearl linear luminaire',(side*2.982,y,3.61),(.073,3.43,.035),led,.009)
for y in [3.35,7,10.65,14.3,17.95,21.60,25.25]:
 for side in (-1,1):cub('stone joint',(side*1.6,y,-.0185),(3.18,.009,.006),line)
def area(name,loc,aim,power,color,size,size_y=None):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.color=color;d.shape='RECTANGLE';d.size=size;d.size_y=size if size_y is None else size_y;o=bpy.data.objects.new(name,d);lights.objects.link(o);o.location=loc;o.rotation_euler=(Vector(aim)-o.location).to_track_quat('-Z','Y').to_euler();return o
for y in (1,7,13,19,25):
 for side in (-1,1):area('wall wash',(side*2.87,y,3.54),(side*2.3,y,.65),55,(.69,.83,1),.35,4.2)
area('softbox near left',(-2.25,-.2,3.1),(.1,1.2,1.3),120,(.74,.85,1),1.9,3.6)
area('rim on ceramic',(1.65,2.8,2.94),(.17,.7,1.46),72,(.72,.82,1),.6,2.5)
area('warm bounce',(.2,-1.5,2.5),(.16,.6,1.35),36,(1,.82,.61),1.9)
bodymat=material('Object 047 · gun UV',(.6,.56,.5),.42,.24,texture='body.png')
glassmat=material('Горизонт-24 · янтарь и металл',(.45,.40,.3),.34,.33,texture='optic.png')
rig=bpy.data.objects.new('KSV-12 · visual pose',None);weapon.objects.link(rig)
camdata=bpy.data.cameras.new('Expedition film');cam=bpy.data.objects.new('Main camera',camdata);sc.collection.objects.link(cam);cam.location=(0,0,1.68);cam.rotation_euler=(math.pi/2,0,0);cam.data.lens=29;cam.data.sensor_width=36;cam.data.clip_start=.04;sc.camera=cam
ids={'north':[2,3,0,1],'south':[7,6,5,4],'east':[6,2,1,5],'west':[3,7,4,0],'up':[3,2,6,7],'down':[4,5,1,0]}
box=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]],float)
def make_t(p,deg):
 x,y,z=np.deg2rad(np.array(deg)*[-1,1,-1]);cx,cy,cz=np.cos([x,y,z]);sx,sy,sz=np.sin([x,y,z]);R=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
 T=np.eye(4);T[:3,:3]=R;T[:3,3]=p-R@p;return T
anchor=np.array([0.,10.35,-.55]);socket=np.array([0,7.655,-41.085]);artscale=.0220
stats={}
for key,mat,shift in [('body',bodymat,np.zeros(3)),('optic',glassmat,anchor)]:
 bones=json.loads((D/(key+'.json')).read_text())['minecraft:geometry'][0]['bones'];bm={b['name']:b for b in bones};cache={};quads=0
 def transform(nb):
  if nb not in cache:
   v=bm[nb];cache[nb]=(transform(v['parent']) if v.get('parent') else np.eye(4))@make_t(np.array(v.get('pivot',[0,0,0])),v.get('rotation',[0,0,0]))
  return cache[nb]
 for b in bones:
  nm=b['name']
  if nm in ('righthand_pos','lefthand_pos','division','ocular_scope'):continue
  vs=[];fs=[];uvs=[]
  for c in b.get('cubes',[]):
   if not isinstance(c.get('uv'),dict):continue
   M=transform(nm)@make_t(np.array(c.get('pivot',b.get('pivot',[0,0,0]))),c.get('rotation',[0,0,0]));w=(box*np.array(c['size'])+np.array(c['origin']))@M[:3,:3].T+M[:3,3]+shift-socket
   v=np.c_[w[:,0],-w[:,2],w[:,1]]*artscale
   for side,uv in c['uv'].items():
    if side not in ids:continue
    vv=v[ids[side]];i=len(vs);vs.extend(vv.tolist());fs.append(tuple(i+j for j in reversed(range(4))))
    u,y=uv['uv'];du,dv=uv['uv_size'];tmp=[(u/512,1-y/512),((u+du)/512,1-y/512),((u+du)/512,1-(y+dv)/512),(u/512,1-(y+dv)/512)];uvs.extend(tmp[::-1]);quads+=1
  if not fs:continue
  o=obj(key+' : '+nm,vs,fs,weapon,mat);o.parent=rig;uvlayer=o.data.uv_layers.new(name='Original game UV');uvlayer.data.foreach_set('uv',np.asarray(uvs,dtype='f').ravel());o['native_bone']=nm
 stats[key]=quads
rig.location=(.17,1.68,1.54);rig.rotation_euler=(math.radians(1.6),0,math.radians(2.45))
socketobj=bpy.data.objects.new('ECLIPSE · visual socket',None);weapon.objects.link(socketobj);socketobj.parent=rig;socketobj.location=(0,0,0)
(p:=P.parent/'work').mkdir(exist_ok=True);(p/'geometry-proof.json').write_text(json.dumps({'source':'Art12 canonical, mode ECLIPSE, native optic additively mounted','quads':stats,'socket':'muzzle_pos','occluded_player_proxy_and_reticle_planes_skipped':True},indent=2))
# Authored visual recoil: all axes are purely scene poses, never written back to game mechanics.
base=rig.location.copy();ang=rig.rotation_euler.copy()
for fr,back,rise,sway in [(1,0,0,0),(18,0,0,.0004),(22,0,0,0),(24,-.055,.027,-.006),(26,-.035,.012,-.003),(30,.008,-.002,0),(36,-.003,.002,.0008),(45,0,0,0),(71,0,0,.0002),(105,0,0,0),(168,0,0,0)]:
 rig.location=base+Vector((sway,back,rise*.14));rig.rotation_euler=(ang.x+rise,ang.y-sway*.55,ang.z+sway*.4);rig.keyframe_insert(data_path='location',frame=fr);rig.keyframe_insert(data_path='rotation_euler',frame=fr)
sc.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(O/'Polaris-Eclipse-FX15-Studio.blend'),compress=True)
if 'sample' in sys.argv:
 sc.render.resolution_percentage=55;sc.cycles.samples=12;sc.render.filepath=str(p/'camera-check.png');bpy.ops.render.render(write_still=True)
