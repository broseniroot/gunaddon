"""Portable Bedrock cube mesh I/O for a fictional game art prop. No external assets."""
from pathlib import Path
import base64,io,uuid,json,math
from collections import defaultdict
from PIL import Image
import numpy as np
FACES=('north','east','south','west','up','down')
VERTS=np.array([[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]],float)
# Vertex winding outward; UV order top-left,top-right,bottom-right,bottom-left
FACE_IDS={'north':[2,3,0,1],'south':[7,6,5,4],'east':[6,2,1,5],'west':[3,7,4,0],'up':[3,2,6,7],'down':[4,5,1,0]}
def rotation(a):
    x,y,z=np.deg2rad(a); cx,cy,cz=np.cos([x,y,z]); sx,sy,sz=np.sin([x,y,z]); return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
def transform(piv,ang,pos=(0,0,0)):
    m=np.eye(4); m[:3,:3]=rotation(ang); m[:3,3]=np.array(piv)+pos-m[:3,:3]@np.array(piv); return m
def clamp(s):return [round(float(x),5) for x in s]
def tree_faces(geom, tex, offset=(0,0,0), skip=(), pose=None, prefix=''):
    """Actual model faces; never invent a face to illustrate a missing feature."""
    bs={b['name']:b for b in geom['minecraft:geometry'][0]['bones']}; cache={}
    def tr(k):
        if not k:return np.eye(4)
        if k in cache:return cache[k]
        b=bs[k]; ang=b.get('rotation',[0]*3); p=b.get('pivot',[0]*3); ap=(pose or {}).get(k,{})
        cache[k]=tr(b.get('parent'))@transform(p,np.array(ang)+np.array(ap.get('rotation',[0,0,0])),ap.get('position',[0,0,0]));return cache[k]
    def ignored(k):
        while k:
            if k in skip:return True
            k=bs[k].get('parent')
        return False
    for k,b in bs.items():
        if ignored(k):continue
        t=tr(k)
        for c in b.get('cubes',[]):
            uvs=c.get('uv',{})
            if isinstance(uvs,list):continue
            cr=transform(c.get('pivot',b['pivot']),c.get('rotation',[0]*3)); m=t@cr
            v=(np.array(c['origin'])+VERTS*np.array(c['size']))@m[:3,:3].T+m[:3,3]+offset
            for d,uv in uvs.items():
                if d not in FACE_IDS:continue
                w=v[FACE_IDS[d]]; no=np.cross(w[0]-w[1],w[2]-w[1]); mag=np.linalg.norm(no)
                if mag<1e-7:continue
                # ordered face maps above; outward normal is derived from cube frame, also handles zero-depth billboards
                vec={'north':[0,0,-1],'south':[0,0,1],'east':[1,0,0],'west':[-1,0,0],'up':[0,1,0],'down':[0,-1,0]}[d]
                n=m[:3,:3]@np.array(vec,float); yield (w,n,uv,tex,prefix+k)
def stable_id(n):return str(uuid.uuid5(uuid.NAMESPACE_URL,'kordon-precision-art://'+n))
def to_bbmodel(geom,texes,name,labels=None,animations=None):
    doc=geom['minecraft:geometry'][0]; bs=doc['bones']; w,h=doc['description']['texture_width'],doc['description']['texture_height']; out=[]; elements=[]; groups={}; children={}
    for b in bs:
        k=b['name']; g={'name':k,'origin':b['pivot'],'rotation':b.get('rotation',[0,0,0]),'color':(len(groups)%7),'uuid':stable_id(name+'/group/'+k),'export':True,'isOpen':False,'children':[]}
        if k in ('righthand_pos','lefthand_pos','division','ocular_scope'):g['visibility']=False
        groups[k]=g;children[k]=g['children']
    for b in bs:
        k=b['name']; g=groups[k]
        (children[b['parent']] if b.get('parent') in groups else out).append(g)
        for i,c in enumerate(b.get('cubes',[])):
            cid=stable_id(f'{name}/{k}/{i}')
            faces={}
            for d,uv in c.get('uv',{}).items():
                x,y=uv['uv']; sx,sy=uv['uv_size']; faces[d]={'uv':[x,y,round(x+sx,5),round(y+sy,5)],'texture':0}
            e={'name':(labels or {}).get((k,i),k+f' {i+1:02d}'),'from':c['origin'],'to':clamp(np.array(c['origin'])+c['size']),'autouv':0,'box_uv':False,'rescale':False,'locked':False,'light_emission':0,'render_order':'default','faces':faces,'type':'cube','uuid':cid,'origin':c.get('pivot',b['pivot']),'color':len(groups)%8,'rotation':c.get('rotation',[0,0,0])};elements.append(e);g['children'].append(cid)
    textures=[]
    for i,tp in enumerate(texes):
        dat=Path(tp).read_bytes(); textures.append({'path':Path(tp).name,'name':Path(tp).name,'folder':'','namespace':'kordon_precision','id':str(i),'uuid':stable_id(name+'/tex/'+str(i)),'mode':'bitmap','uv_width':w,'uv_height':h,'width':w,'height':h,'render_mode':'default','layers_enabled':False,'source':'data:image/png;base64,'+base64.b64encode(dat).decode()})
    obj={'meta':{'format_version':'4.10','model_format':'bedrock','box_uv':False},'name':name,'model_identifier':name,'visible_box':[6,3,1],'resolution':{'width':w,'height':h},'elements':elements,'outliner':out,'textures':textures,'ambientocclusion':True}
    if animations:
        aa=[]
        for ak,an in animations.get('animations',{}).items():
            animators={}
            for bn,v in an.get('bones',{}).items():
                if bn not in groups:continue
                keys=[]
                for ch,mp in v.items():
                    if ch not in ('rotation','position','scale'):continue
                    if isinstance(mp,list):mp={'0':mp}
                    for tm,val in mp.items():
                        if isinstance(val,dict):val=val.get('post',val.get('pre',[0,0,0]))
                        if isinstance(val,dict):val=val.get('vector',[0,0,0])
                        if ch=='rotation':val=[-val[0],val[1],-val[2]] # game native mirrored Y vs visible Blockbench editor
                        keys.append({'channel':ch,'data_points':[dict(zip('xyz',map(str,val)))],'uuid':stable_id(name+ak+bn+ch+str(tm)),'time':float(tm),'color':-1,'interpolation':'linear'})
                animators[groups[bn]['uuid']]={'name':bn,'type':'bone','keyframes':keys}
            if an.get('sound_effects'):
                animators['effects']={'type':'effect','keyframes':[{'channel':'sound','data_points':[{'effect':v['effect']}],'uuid':stable_id(name+ak+'sound'+str(tm)),'time':float(tm),'color':-1,'interpolation':'linear'} for tm,v in an['sound_effects'].items()]}
            aa.append({'uuid':stable_id(name+'/anim/'+ak),'name':ak,'loop':'loop' if an.get('loop') is True else 'once','override':False,'length':an.get('animation_length',0.1),'snapping':24,'animators':animators})
        obj['animations']=aa
    return obj
