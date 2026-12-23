from pathlib import Path
from meshkit import *
from design import rifle,optic
from atlas import unwrap,paint
ART=Path(__file__).resolve().parent.parent;PN=ART/'pack/assets/kordon_precision'
def save(p,j):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(j,ensure_ascii=False,separators=(',',':'))+'\n')
def main():
 (ART/'work').mkdir(exist_ok=True);(ART/'sources').mkdir(exist_ok=True)
 for D,typ,bname in ((rifle(),'gun','polaris'),(optic(),'attachment','sever24')):
    sz,coords=unwrap(D); g=D.geom();desc=g['minecraft:geometry'][0]['description']; desc['texture_width']=desc['texture_height']=sz
    gp=PN/'geo_models'/typ/(bname+'_geo.json');save(gp,g); ts=[]
    for skin,suff in [('graphite',''),('taiga','_taiga'),('night','_night')]:
       p=PN/'textures'/typ/'uv'/(bname+suff+'.png');p.parent.mkdir(parents=True,exist_ok=True);paint(D,sz,coords,p,skin);ts.append(p)
    an=PN/"animations/polaris.animation.json";bb=to_bbmodel(g,ts,D.name,D.labels,json.loads(an.read_text()) if typ=="gun" and an.exists() else None);save(ART/'sources'/(D.name+'.bbmodel'),bb)
    print(D.name,'bones',len(D.b),'cubes',len(D.parts),'sz',sz,flush=True)
if __name__=='__main__':main()
