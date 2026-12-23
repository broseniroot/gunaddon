"""Build neutral mesh for Blender from taCZ geo JSON and existing UV atlas, never from references."""
from meshkit import *
from pathlib import Path
from design import rifle,optic
ART=Path(__file__).resolve().parent.parent;PN=ART/'pack/assets/kordon_precision'
def main():
 (ART/'work').mkdir(exist_ok=True);out=[];scope_off=None
 for D,kind,name in [(rifle(),'gun','polaris'),(optic(),'attachment','sever24')]:
    j=json.loads((PN/'geo_models'/kind/(name+'_geo.json')).read_text());g=j['minecraft:geometry'][0];sz=g['description']['texture_width'];base= [0,0,0] if scope_off is None else scope_off; bs={b['name']:b for b in g['bones']}; ignored={'lefthand_pos','righthand_pos','ocular_scope','division'}
    for bn,b in bs.items():
     if bn in ignored or not b.get('cubes'):continue
     faces=[];idxmat=[(lab,m)for k,lab,c,m,*_ in D.parts if k==bn]
     for i,c in enumerate(b['cubes']):
      lab,mat=idxmat[i];a=np.array(c['origin']);s=np.array(c['size']);v=a+s*VERTS;mc=transform(c.get('pivot',b['pivot']),c.get('rotation',[0]*3));v=v@mc[:3,:3].T+mc[:3,3]+base
      for f,uv in c['uv'].items():
       vt=v[FACE_IDS[f]];x,y=uv['uv'];sx,sy=uv['uv_size'];t=np.array([[x,y],[x+sx,y],[x+sx,y+sy],[x,y+sy]])/sz;t[:,1]=1-t[:,1]
       # meshkit face ordering gives CCW opposing desired normals on some axes; derive and orient before export
       expected=mc[:3,:3]@np.array({'north':[0,0,-1],'south':[0,0,1],'east':[1,0,0],'west':[-1,0,0],'up':[0,1,0],'down':[0,-1,0]}[f]); normal=np.cross(vt[1]-vt[0],vt[2]-vt[0])
       if normal@expected<0:vt=vt[::-1];t=t[::-1]
       faces.append({'p':[clamp(z)for z in vt],'uv':[clamp(z)for z in t],'mat':mat})
     out.append({'part':name,'kind':kind,'bone':bn,'pivot':clamp(np.array(b['pivot'])+base),'faces':faces})
    if scope_off is None:scope_off=next(b['pivot'] for b in g['bones'] if b['name']=='scope_pos')
 (ART/'work/blender_mesh.json').write_text(json.dumps(out,separators=(',',':')))
if __name__=='__main__':main()
