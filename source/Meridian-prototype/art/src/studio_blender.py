"""Open Blender --background --python studio_blender.py. Actual in-game mesh and texture plus non-game studio lights."""
from pathlib import Path
import bpy,math,json,sys,os
from mathutils import Vector
ART=Path(__file__).resolve().parent.parent;PN=ART/'pack/assets/kordon_precision';data=json.loads((ART/'work/blender_mesh.json').read_text())
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.preferences.filepaths.save_version=0;sc=bpy.context.scene;sc.name='Polaris | material study';sc['appearance']=0;sc.id_properties_ui('appearance').update(min=0,max=2,description='0 Graphite, 1 Taiga, 2 Polar Night')
def cv(v):return Vector((v[0]/12,-v[2]/12,v[1]/12))
def collection(name):c=bpy.data.collections.new(name);sc.collection.children.link(c);return c
collections={k:collection(n)for k,n in [('polaris','POLARIS | exterior'),('sever24','SEVER-24 | optic'),('studio','STUDIO | non-game objects')]}
textures={};mats={}
for part,kind in [('polaris','gun'),('sever24','attachment')]:
 for i,s in enumerate(['','_taiga','_night']):
    p=PN/'textures'/kind/'uv'/(part+s+'.png');im=bpy.data.images.load(str(p));im.name=part+s;im.pack();im.filepath='//'+part+s+'.png';im.use_fake_user=True;textures[part,i]=im
def material(part,ty):
 typ=('lens' if 'glass' in ty else 'polymer' if ty in ['rubber','ribber','poly','cheek','check','knurl','sleeve'] else 'bright' if ty in ['silver','screw','brushed'] else 'paint')
 key=(part,typ)
 if key in mats:return mats[key]
 m=bpy.data.materials.new(part+' • '+typ);m.use_nodes=True;nodes=m.node_tree.nodes;links=m.node_tree.links;bs=nodes.get('Principled BSDF');bs.inputs['Metallic'].default_value={'lens':.28,'polymer':.06,'bright':.53,'paint':.12}[typ];bs.inputs['Roughness'].default_value={'lens':.24,'polymer':.57,'bright':.37,'paint':.47}[typ]
 for i in range(3):
    tex=nodes.new('ShaderNodeTexImage');tex.image=textures[part,i];tex.interpolation='Closest';tex.label=['Graphite','Taiga','Polar Night'][i];tex.location=(-750,250-i*280)
    if i==0:out=tex.outputs['Color'];al=tex.outputs['Alpha']
    else:
       mix=nodes.new('ShaderNodeMixRGB');mix.location=(-540+120*i,80-i*50);links.new(out,mix.inputs[1]);links.new(tex.outputs['Color'],mix.inputs[2]);d=mix.inputs[0].driver_add('default_value').driver;var=d.variables.new();var.name='skin';var.targets[0].id_type='SCENE';var.targets[0].id=sc;var.targets[0].data_path='["appearance"]';d.expression='1 if skin == %d else 0'%i;out=mix.outputs[0]
 links.new(out,bs.inputs['Base Color']);links.new(al,bs.inputs['Alpha']);mats[key]=m;return m
for p in data:
 vs=[];faces=[];uvs=[];ms=[];midx=[];pivot=cv(p['pivot'])
 for f in p['faces']:
    vt=[cv(v)-pivot for v in f['p']];n=len(vs);faces.append((n,n+1,n+2,n+3));vs+=vt;uvs.extend(f['uv']);m=material(p['part'],f['mat'])
    if m not in ms:ms.append(m)
    midx.append(ms.index(m))
 mesh=bpy.data.meshes.new(p['part']+'/'+p['bone']);mesh.from_pydata(vs,[],faces);mesh.update();uv=mesh.uv_layers.new(name='Bedrock atlas');uv.data.foreach_set('uv',[value for pair in uvs for value in pair])
 for m in ms:mesh.materials.append(m)
 for i,poly in enumerate(mesh.polygons):poly.material_index=midx[i];poly.use_smooth=False
 ob=bpy.data.objects.new(p['bone'],mesh);collections[p['part']].objects.link(ob);ob.location=pivot
# Studio: editable scene with softbox lighting; no HDRI/texture, no copied third-party art or tracked names.
world=bpy.data.worlds.new('Meridian / warm neutral studio');sc.world=world;world.use_nodes=True;bg=world.node_tree.nodes['Background'];bg.inputs[0].default_value=(.34,.33,.29,1);bg.inputs[1].default_value=.56
def aim(o,point):o.rotation_euler=(Vector(point)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,power,size,color):
 a=bpy.data.lights.new(name,'AREA');a.energy=power;a.shape='DISK';a.size=size;a.color=color;o=bpy.data.objects.new(name,a);collections['studio'].objects.link(o);o.location=loc;aim(o,(0,.5,.5))
area('Softbox • warm',(3.4,-2.4,5.9),390,5.0,(1,.94,.85));area('Top strip',(-1,2,6),460,5,(.88,.94,1));area('Back edge',(-3,-2.8,3.7),390,3.0,(.83,.9,1));area('Nose bounce',(2.5,3,1.8),150,3.5,(1,.93,.81))
ca=bpy.data.cameras.new('Orthographic studio lens');co=bpy.data.objects.new('Studio camera',ca);collections['studio'].objects.link(co);sc.camera=co;ca.type='ORTHO';ca.ortho_scale=5.74
target=Vector((0,.61,.50));direction=Vector((-.92,.47,.35)).normalized();co.location=target+direction*11;aim(co,target)
sc.render.engine='CYCLES';sc.cycles.samples=30;sc.cycles.use_denoising=False;sc.render.threads_mode='FIXED';sc.render.threads=3;sc.render.resolution_x=1280;sc.render.resolution_y=640;sc.render.resolution_percentage=100;sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA';sc.view_settings.view_transform='AgX'
q=ART/'sources/Polaris-Studio.blend';bpy.ops.wm.save_as_mainfile(filepath=str(q),compress=True)
sc.render.filepath=str(ART/'work/cycles-model.png');bpy.ops.render.render(write_still=True)
