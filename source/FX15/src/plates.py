"""Render real 3D light plates; also export true camera/mesh coordinates to compositing."""
import bpy,json,math,sys,os
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as proj
P=Path(__file__).resolve().parent;W=P.parent/'work';sc=bpy.context.scene;cam=sc.camera;coll=bpy.data.collections['POLARIS • actual Art12 geometry'];rig=bpy.data.objects['KSV-12 · visual pose'];sock=bpy.data.objects['ECLIPSE · visual socket']
def xy(co):
 x,y,d=proj(sc,cam,Vector(co));return [x*1920,(1-y)*1080,d]
def shot(file,percent,samples):
 sc.render.resolution_percentage=percent;sc.cycles.samples=samples;sc.render.filepath=str(W/(file+'.png'));bpy.ops.render.render(write_still=True)
def main():
 if 'hall' in sys.argv:
  coll.hide_render=True;sc.frame_set(1);shot('hall',75,32)
 elif 'hero' in sys.argv:
  sc.frame_set(8);cam.location=(2.28,-.49,2.03);aim=Vector((.125,.95,1.515));cam.rotation_euler=(aim-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=47;shot('hero',83,32)
 else:
  mat=[]
  for obj in coll.objects:
   if obj.type!='MESH':continue
   me=obj.data;uv=me.uv_layers.active.data;tt='optic' if obj.name.startswith('optic') else 'body'
   for poly in me.polygons:
    ind=list(poly.loop_indices);v=[list(obj.matrix_local@me.vertices[me.loops[j].vertex_index].co) for j in ind]; tex=[list(uv[j].uv) for j in ind];mat.append([tt,v,tex])
  (W/'poly.json').write_text(json.dumps(mat,separators=(',',':')))
  frames=[]
  for fr in range(1,169):
   sc.frame_set(fr);mp=rig.matrix_world.copy();frames.append(dict(pose=[list(row) for row in mp],near=xy(sock.matrix_world.translation),far=xy(mp@Vector((0,22,0)))))
  (W/'frames.json').write_text(json.dumps(frames))
main()
