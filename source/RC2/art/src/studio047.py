"""Optional, offline Blender 3D workbook. Canonical near game geometry, original UVs / game atlases only."""
import importlib.util
if __name__=='__main__' and __import__('importlib').util.find_spec('bpy') is None:
 from stage047 import *
 out=[]
 for mode in ['needle','echo','eclipse']:
  geom,tx=read(mode,'object');f=rig(mode,'object','static_idle',0,arms=False);part={}
  for w,n,uv,tex,k in f:
   x,y=uv['uv'];sx,sy=uv['uv_size'];t=np.array([[x,y],[x+sx,y],[x+sx,y+sy],[x,y+sy]])/512;t[:,1]=1-t[:,1]
   if np.dot(np.cross(w[1]-w[0],w[2]-w[0]),n)<0:w=w[::-1];t=t[::-1]
   mat= 'screen' if k=='diagnostic_display' else 'amber glass' if 166<x<229 and 415<y<473 else 'anodized graphite' if 149<x<252 and 331<y<370 else 'titanium' if 300<x<350 and 331<y<369 else 'ceramic / print'
   part.setdefault(k,[]).append(([clamp(z) for z in w],[clamp(z)for z in t],mat))
  out.append(part)
 dump(ROOT/'work/scene047.json',out);print('3 native states serialized')
else:
 import bpy,json,sys
 from pathlib import Path
 from mathutils import Vector
 art=Path(__file__).resolve().parents[1];data=json.loads((art/'work/scene047.json').read_text())
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0
 tex=[]
 for s in ('','_white','_dark','_rust','_solar'):
  im=bpy.data.images.load(str(art/('pack/assets/kordon_precision/textures/gun/uv/polaris'+s+'.png')));im.pack();im.filepath='//textures/'+im.name;im.use_fake_user=True;tex.append(im)
 mats={}
 for key,rough,metal in [('screen',.36,.12),('amber glass',.20,.24),('anodized graphite',.38,.39),('titanium',.32,.46),('ceramic / print',.69,.07)]:
  mat=bpy.data.materials.new(key);mat.use_nodes=True;nt=mat.node_tree;P=nt.nodes.get('Principled BSDF');T=nt.nodes.new('ShaderNodeTexImage');T.image=tex[0];T.interpolation='Closest';nt.links.new(T.outputs['Color'],P.inputs['Base Color']);nt.links.new(T.outputs['Alpha'],P.inputs['Alpha']);P.inputs['Metallic'].default_value=metal;P.inputs['Roughness'].default_value=rough
  if key=='amber glass':P.inputs['Coat Weight'].default_value=.18
  mats[key]=mat
 def cv(p):return Vector((-p[2]/16,-p[0]/16,p[1]/16))
 def direct(o,pt):o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
 for ix,(mode,objs)in enumerate(zip(('01  ИГЛА','02  ЭХО','03  ЗАТМЕНИЕ'),data)):
  sc=bpy.context.scene if ix==0 else bpy.data.scenes.new(mode);sc.name=mode;co=bpy.data.collections.new(mode+' / игровой меш');sc.collection.children.link(co);setc=bpy.data.collections.new(mode+' / фотостудия');sc.collection.children.link(setc)
  for name,faces in objs.items():
   verts=[];inds=[];UV=[];ms=[];idx=[];p0=cv(faces[0][0][0]);lo=[];hi=[]
   for w,uv,ma in faces:
    k=len(verts);verts.extend([cv(p)-p0 for p in w]);inds.append([k,k+1,k+2,k+3]);UV.extend(uv)
    if ma not in ms:ms.append(ma)
    idx.append(ms.index(ma))
   mesh=bpy.data.meshes.new(mode+'/'+name);mesh.from_pydata(verts,[],inds);mesh.update();ch=mesh.uv_layers.new(name='Native 512');ch.data.foreach_set('uv',[x for a in UV for x in a])
   for m in ms:mesh.materials.append(mats[m])
   for i,p in enumerate(mesh.polygons):p.material_index=idx[i]
   ob=bpy.data.objects.new(name,mesh);ob.location=p0;co.objects.link(ob)
  W=bpy.data.worlds.new('047 / graphite studio');W.use_nodes=True;W.node_tree.nodes['Background'].inputs[0].default_value=(.40,.42,.45,1);W.node_tree.nodes['Background'].inputs[1].default_value=.52;sc.world=W
  point=(.47,0,.44)
  for nm,loc,power,size,col in [('atelier / key',(2,-3,5),440,4.2,(.98,.93,.81)),('atelier / north',(1,2.4,5.1),410,3.7,(.76,.85,1)),('atelier / fill',(-3.6,-2.5,2.6),240,3.3,(.89,.96,1)),('atelier / amber rim',(3.7,1.4,2),160,2.3,(1,.77,.55))]:
   a=bpy.data.lights.new(mode+nm,'AREA');a.energy=power;a.shape='DISK';a.size=size;a.color=col;o=bpy.data.objects.new(nm,a);o.location=loc;setc.objects.link(o);direct(o,point)
  cam=bpy.data.cameras.new(mode+' / офлайн-обзор');c=bpy.data.objects.new('Камера студии',cam);setc.objects.link(c);cam.type='ORTHO';cam.ortho_scale=4.90;c.location=Vector(point)+Vector((.51,-1,.35)).normalized()*9;direct(c,point);sc.camera=c
  sc.render.engine='CYCLES';sc.cycles.samples=9;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.render.resolution_x=1300;sc.render.resolution_y=640;sc.render.resolution_percentage=100;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.view_settings.view_transform='AgX'
  sc.render.filepath='//renders/'+f'beauty-{ix}.png'
 note=bpy.data.texts.new('047 / README');note.write('Три сцены содержат реальные игровые геометрии на ключевых состояниях. Студийные материалы и мягкий свет только для просмотра. Для редактирования скелета и клипов используйте polaris.bbmodel, horizon24.bbmodel и JSON. Это не игровой скриншот. Оригинальные атласы пяти окрасок упакованы в файл.')
 bpy.context.window.scene=bpy.data.scenes['01  ИГЛА'];bpy.ops.wm.save_as_mainfile(filepath=str(art/'sources/Polaris-047-Studio.blend'),compress=True)
 for ix,n in enumerate(('02  ЭХО','03  ЗАТМЕНИЕ'),1):
  bpy.data.scenes[n].render.filepath=str(art/'work'/f'beauty-{ix}.png');bpy.ops.render.render(write_still=True,scene=n)
