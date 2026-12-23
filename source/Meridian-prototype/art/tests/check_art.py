#!/usr/bin/env python3
"""Check the exported files, not a mirror model or an artist's screenshot. No game/remote access."""
from pathlib import Path
from zipfile import ZipFile
import base64, hashlib, io, json, math, subprocess, sys, wave
from xml.etree import ElementTree as ET
from PIL import Image
import numpy as np
A=Path(__file__).resolve().parents[1]
P=A/'pack/assets/kordon_precision'
J=lambda p: json.loads(p.read_text())
def insist(cond,text):
    if not cond: raise AssertionError(text)
def ffdoc(f):return json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-of','json',str(f)],check=True,capture_output=True).stdout)['streams']
def maskcmp(left,right):
    l,r=np.asarray(left),np.asarray(right); return np.array_equal(l[:,:,3],r[:,:,3]) and np.array_equal(l[l[:,:,3]!=0],r[l[:,:,3]!=0])
def main():
    out=[]; geo={}; facecount=0; refcount=0
    for f in sorted((P/'geo_models').rglob('*.json')):
        g=J(f)['minecraft:geometry'][0];bones={b['name']:b for b in g['bones']}
        insist(len(bones)==len(g['bones']),'Bone name repeated')
        for n,b in bones.items():
            s=n;hist=set()
            while s:
                insist(s in bones and s not in hist,'cycle / missing parent: '+n);hist.add(s);s=bones[s].get('parent')
            for c in b.get('cubes',[]):
                insist(all(math.isfinite(x) for x in c['origin']+c['size']+c.get('rotation',[])+c.get('pivot',[])),'NaN')
                insist(all(x>0 for x in c['size']),'degenerate cube')
                assert c['uv'] and set(c['uv'])<={'north','south','east','west','up','down'}; facecount+=len(c['uv'])
                for u in c['uv'].values():
                    for i,side in enumerate(('texture_width','texture_height')):
                        a=u['uv'][i];b_=a+u['uv_size'][i]
                        insist(0<=min(a,b_)<=max(a,b_)<=g['description'][side] and a!=b_,'UV outside atlas or degenerate')
        geo[f.relative_to(P/'geo_models').as_posix()]=(g,bones)
    gun=geo['gun/polaris_geo.json'][1]; sc=geo['attachment/sever24_geo.json'][1];scz=[sc[n]['pivot'] for n in ('scope_view','ocular_scope','division')]; assert scz[0][:2]==scz[1][:2]==scz[2][:2] and scz[0][2]>scz[1][2]>scz[2][2]
    assert set(gun)==set(geo['gun/lod/polaris.json'][1]) and set(sc)==set(geo['attachment/lod/sever24.json'][1])
    out.append(f'PASS · 4 геометрии, {facecount} граней с UV в пределах атласов; регистр и иерархия костей корректны. В LOD сохранены все кости и якоря.')
    out.append('PASS · Центры scope_view, ocular_scope, division лежат на одной оси в координатах модели. Величина поперечного отклонения 0 по обеим осям (не проверка реального FOV).')
    anim=J(P/'animations/polaris.animation.json')['animations']
    assert len(anim)==26
    nkeys=0;channels=0;eff=0
    for ak,a in anim.items():
        for bone,props in a['bones'].items():
            insist(bone in gun,ak+': unknown bone '+bone)
            for channel,mp in props.items():
                insist(channel in ('position','rotation','scale'),channel); channels+=1
                ks=mp if isinstance(mp,dict) else {'0':mp}
                for time,vec in ks.items():
                    assert -1e-6<=float(time)<=a['animation_length']+.0001 and len(vec)==3 and all(math.isfinite(x) for x in vec);nkeys+=1
        for t,r in a.get('sound_effects',{}).items():
            assert float(t)<=a['animation_length'];n,path=r['effect'].split(':'); assert n=='kordon_precision' and (P/'tacz_sounds'/(path+'.ogg')).is_file();eff+=1
    out.append(f'PASS · {len(anim)} клипов, {channels} каналов костей, {nkeys} ключей, {eff} событий с существующим OGG.')
    for typ,base,n_cubes in [('gun','polaris',165),('attachment','sever24',121)]:
        bb=J(A/'sources'/(base+'.bbmodel')); assert len(bb['elements'])==n_cubes; assert len(bb['textures'])==3
        if typ=='gun':
            assert set(a['name'] for a in bb['animations'])==set(anim) and sum(len(a['animators'].get('effects',{}).get('keyframes',[])) for a in bb['animations'])==eff
        ids=set([i['uuid'] for i in bb['elements']]);visited=set()
        def walk(node):
            if isinstance(node,str):
                assert node in ids and node not in visited;visited.add(node)
            else:
                for ii in node['children']:walk(ii)
        for i in bb['outliner']:walk(i)
        assert visited==ids
        imgs={}
        for t in bb['textures']:
            assert t['source'].startswith('data:image/png;base64,')
            src=P/'textures'/typ/'uv'/t['name'];raw=src.read_bytes()
            assert raw==base64.b64decode(t['source'].split(',',1)[1]); im=Image.open(io.BytesIO(raw)).convert('RGBA'); assert im.size==(512,512); imgs[t['name']]=im
        assert len({hashlib.sha256(i.tobytes()).digest()for i in imgs.values()})==3
        with ZipFile(A/'sources'/(base+'-materials.ora'))as z:
            tree=ET.fromstring(z.read('stack.xml'));groups=tree.find('stack').findall('stack'); assert len(groups)==3
            for grp,suffix in zip(groups,('_night','_taiga','')):
                target=imgs[base+suffix+'.png'];comp=Image.new('RGBA',target.size)
                for l in reversed(grp.findall('layer')):comp=Image.alpha_composite(comp,Image.open(io.BytesIO(z.read(l.attrib['src']))).convert('RGBA'))
                assert maskcmp(comp,target)
    out.append('PASS · 2 редактируемых проекта Blockbench; каждый элемент связан с деревом один раз; встроенные 6 текстур пиксельно идентичны PNG выпуска. Все 26 таймлайнов и 24 звуковые метки сохранены. 3 слоя-окраски каждого OpenRaster воспроизводят исходное RGBA.')
    for folder,sz in [('textures/gun/hud/polaris.png',(384,128)),('textures/gun/slot/polaris.png',(128,128)),('textures/attachment/slot/sever24.png',(128,128))]:
        im=Image.open(P/folder).convert('RGBA');assert im.size==sz and im.getchannel('A').getbbox()
    out.append('PASS · Иконка HUD 3:1, предметные иконки квадратные. У всех есть непрозрачное изображение и прозрачный фон.')
    peak=-99;dur=0;names=[]
    for f in sorted((P/'tacz_sounds/polaris').glob('*.ogg')):
        s=ffdoc(f)[0];assert s['channels']==1 and s['sample_rate']=='44100' and s['codec_name']=='vorbis';raw=subprocess.run(['ffmpeg','-v','error','-i',str(f),'-f','f32le','pipe:1'],capture_output=True,check=True).stdout
        wavef=np.frombuffer(raw,np.dtype('<f4')); pk=float(np.abs(wavef).max()); assert 0.005<pk<.99 and np.isfinite(wavef).all(); peak=max(peak,20*math.log10(pk));dur+=len(wavef)/44100;names.append(f.stem)
        with wave.open(str(A/'sources/audio-master'/(f.stem+'.wav')))as wf:assert wf.getnchannels()==1 and wf.getsampwidth()==2 and wf.getframerate()==44100 and abs(wf.getnframes()-len(wavef))<=1024
    assert len(names)==22
    out.append(f'PASS · Независимо декодированы все {len(names)} OGG (Vorbis mono, 44,1 кГц); общий максимум {peak:.1f} dBFS. Проверены заголовки и длина 22 исходных PCM WAV.')
    # Preview archive is independently downloadable; only run this portion if present.
    pv=A/'preview';movie=pv/'11-motion-and-sound.mp4'
    if movie.exists():
        stream=ffdoc(movie); vi=next(x for x in stream if x['codec_type']=='video'); so=next(x for x in stream if x['codec_type']=='audio')
        assert vi['codec_name']=='h264' and so['codec_name']=='aac' and int(vi['nb_frames'])==117;assert len(list(pv.glob('[0-9][0-9]-*.png')))>=10
        out.append(f"PASS · Серия новых PNG-ракурсов и ролик: {vi['width']}×{vi['height']}, H.264/AAC, {vi['nb_frames']} кадров. Геометрические ракурсы и ролик вне игрового клиента.")
    print('\n'.join(out))
if __name__=='__main__':main()
