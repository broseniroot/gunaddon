"""Distant silhouette of Meridian. Keeps all animation anchors, deployed legs and native optical mask."""
from meshkit import *
from design import rifle,optic
from build_visual import PN,save
import copy
def main():
 for d,kind,name in ((rifle(),'gun','polaris'),(optic(),'attachment','sever24')):
    path=PN/'geo_models'/kind/(name+'_geo.json');g=json.loads(path.read_text())
    for b in g['minecraft:geometry'][0]['bones']:
     k=b['name'];keep=[]
     for i,c in enumerate(b.get('cubes',[])):
        label=d.labels[k,i].lower()
        if k in ('division','ocular_ring','ocular_scope','handle','righthand_pos','lefthand_pos'):keep.append(c);continue
        remove=any(tok in label for tok in ('copper','datum','reinforcing shoulder','thin ','welt','heel band','check welt','reinforcement','lug','hairline','index','microbevel','micro-bevel','inspection','short lower pad','pin','light','piping','faceted shutter ornament second','optic deck front','main deck lower bevel','reinforcing','web','leading lip','ice-cut','single cloth','support toe','finesse','interrupted','fore heel','heel outer','front inset','robe','shallow','stock panel','shroud flat tip','corner','swept side','lower pad','sector label','diagonal base','wing tail skew','tiny','side insert','folded external','accent','scope trim','beam rear trim','root inset','buttress','lower shroud leading','thin ledge','shallow','thumb paddle'))
        if k in ('marks','objective_lid','ocular_lid'):remove=True
        if k=='tube' and ('threshold around face' in label or 'ocular underframe' in label):remove=True
        # Distant-only, open four-panel shells. All dedicated ADS aperture/ring/reticle surfaces stay intact.
        if k=='tube' and ' facet ' in label and 'angular extended impact brow' not in label and not remove:
          idx=int(label.rsplit(' ',1)[1])
          if idx not in (1,3,5,7):remove=True
          else:
            c=copy.deepcopy(c);ov=c['size'][0];c['size'][0]=round(ov*1.64,5);c['origin'][0]=round(c['origin'][0]-(c['size'][0]-ov)/2,5)
        if k=='tube' and ('floating side inset' in label or 'sidenut' in label):remove=True
        if not remove:keep.append(c)
     if keep:b['cubes']=keep
     else:b.pop('cubes',None)
    save(PN/'geo_models'/kind/'lod'/(name+'.json'),g);print(name,'LOD:',sum(len(b.get('cubes',[]))for b in g['minecraft:geometry'][0]['bones']))
if __name__=='__main__':main()
