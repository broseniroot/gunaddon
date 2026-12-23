import bpy,json
from pathlib import Path
r=Path(__file__).resolve().parents[1];d={'scenes':{},'packed_paint_files':{}}
for s in bpy.data.scenes:
 n=len([o for o in s.objects if o.type=='MESH']);assert n>=30 and s.camera;assert s.render.filepath.startswith('//');d['scenes'][s.name]={'meshes':n,'camera':s.camera.name,'render_path':s.render.filepath}
for i in bpy.data.images:
 if i.source=='FILE':
  assert i.packed_file and i.filepath.startswith('//');d['packed_paint_files'][i.name]=int(i.packed_file.size)
assert len(d['scenes'])==3 and len(d['packed_paint_files'])==5
(r/'tests/blend-reopen.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');print('PASS',len(d['scenes']),len(d['packed_paint_files']))
