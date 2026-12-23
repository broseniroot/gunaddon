#!/usr/bin/env python3
"""Compose recorded CC0 audio only. No oscillators, synthetic noise, TTS, or synthetic effects."""
import numpy as np, pathlib, subprocess, json, wave, hashlib, sys
from concurrent.futures import ThreadPoolExecutor
R=pathlib.Path(__file__).resolve().parent;SR=44100
records={x['key']:x for x in json.loads((R/'sources.json').read_text()) if x['status']=='PASS'}
old=json.loads((R/'event-abi.json').read_text())
W=R/'masters';O=R/'pack/assets/kordon_precision/tacz_sounds/polaris';W.mkdir(exist_ok=True);O.mkdir(parents=True,exist_ok=True)
cache={};events={}; provenance={}
def get(k):
 if k not in records:raise KeyError(k)
 if k not in cache:
  p=R/'raw'/records[k]['file'];x=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(p),'-ac','1','-ar',str(SR),'-f','f32le','-'])
  v=np.frombuffer(x,dtype=np.float32).astype(float);v-=np.mean(v);cache[k]=v
 return cache[k]
def select(keys):
 if isinstance(keys,str):keys=[keys]
 for k in keys:
  if k in records:return k
 raise ValueError('No licensed recorded source: '+str(keys))
def take(keys,d,variant=0,kind='hit',gain=1):
 k=select(keys);raw=get(k);N=max(1,round(SR*d))
 if len(raw)<=N:a=0
 else:
  hop=max(1,SR//100)
  envelope=np.sqrt(np.mean(np.pad(raw,(0,(-len(raw))%hop)).reshape(-1,hop)**2,axis=1))
  if kind=='continuous':
   w=max(1,N//hop)
   e=np.convolve(envelope,np.ones(w)/w,'valid')
   candidates=np.argsort(-e)
   choices=[]
   for i in candidates:
    if all(abs(i-j)>max(1,w//2) for j in choices):choices.append(i)
    if len(choices)>=8:break
   a=min(len(raw)-N,int(choices[variant%len(choices)]*hop))
  else:
   # choose available distinct recorded transients; trim silence before attack.
   distance=max(4,N//hop//2);peaks=[]
   for i in np.argsort(-envelope):
    if envelope[i]<max(envelope)*.12:break
    if all(abs(i-j)>=distance for j in peaks):peaks.append(i)
    if len(peaks)>=10:break
   if not peaks:peaks=[int(np.argmax(envelope))]
   center=peaks[variant%len(peaks)]*hop
   a=min(max(0,center-int(.016*SR)),max(0,len(raw)-N))
 v=raw[a:a+N].copy();v=v*gain
 if len(v)<N:v=np.pad(v,(0,N-len(v)))
 fi=min(80,N//4);fo=min(round(.025*SR),N//3)
 if fi:v[:fi]*=np.linspace(0,1,fi)
 if fo:v[-fo:]*=np.linspace(1,0,fo)
 pk=max(np.max(np.abs(v)),1e-9);v=v/pk
 return v,{'source':k,'id':records[k]['id'],'start_seconds':round(a/SR,5),'recorded_segment_seconds':round(min(N,len(raw)-a)/SR,5),'gain_before_event_peak_normalization':gain}
def mix(name,segments,level=.63,seconds=None):
 d=seconds or old[name];y=np.zeros(max(1,round(d*SR)));trace=[]
 for spec in segments:
  at,keys,dt,variant,kind,gain=spec
  s,p=take(keys,dt,variant,kind);n=min(len(s),len(y)-round(at*SR))
  if n>0:
   offset=round(at*SR);y[offset:offset+n]+=gain*s[:n];trace.append({**p,'offset_seconds':at,'mix_gain':gain})
 if not trace or np.max(np.abs(y))<.00001:raise ValueError('Blank recording '+name)
 y-=np.mean(y)/100
 # measured peak normalization, short ramp only; no generated acoustic signal.
 y=y*(level*.82)/np.max(np.abs(y))
 events[name]=y;provenance[name]=trace
def single(n,ks,variant=0,kind='hit',level=.6):
 mix(n,[(0,ks,old[n],variant,kind,1)],level)
def two(n,k1,k2,dt1,dt2,t2,variant=0,level=.58):
 mix(n,[(0,k1,dt1,variant,'hit',1),(t2,k2,dt2,variant,'hit',.52)],level)
# Short mechanical actions. All selections are physical foley recordings.
singles={
 'bolt_unlock':(['latch_a','switch'],0),'bolt_movement':(['metal_slide_a','metal_handle_a'],0),
 'bolt_movement_2':(['metal_slide_b','metal_handle_b'],1),'bolt_return':(['metal_slide_c','metal_handle_c'],0),
 'bolt_lock':(['latch_b','switch'],0),'bolt_lock_2':(['latch_c','metal_clicks'],1),
 'magazine_release':(['ratchet','switch'],0),'magazine_removal':(['metal_handle_a','metal_slide_a'],1),
 'magazine_insertion':(['metal_handle_b','metal_slide_d'],0),'magazine_click':(['switch','latch_b'],0),
 'magazine_click_2':(['metal_clicks','latch_c'],1),'magazine_check':(['metal_handle_d','camera'],0),
 'empty_trigger':(['switch','latch_a'],0),'empty_trigger_2':(['ratchet','metal_clicks'],2),
 'mode_selector':(['latch_c','camera'],0),'mode_selector_2':(['latch_a','ratchet'],1),
 'scope_zoom_up':(['camera','ratchet'],1),'scope_zoom_down':(['ratchet','camera'],3),
 'scope_cover':(['metal_handle_c','latch_a'],2),'casing_ejection':(['case_a','case_b'],0),
 'casing_landing_on_metal':(['case_b','case_c'],0),'casing_landing_on_metal_2':(['case_d','case_c'],1),
 'casing_landing_on_soft_ground':(['case_soft','case_wood'],0),
 'casing_landing_on_stone':(['case_stone','case_b'],0),'casing_landing_on_stone_2':(['case_stone','case_d'],1),
 'casing_landing_on_wood':(['case_wood','case_soft'],0),'impact_glass':(['glass','case_b'],0),
 'impact_metal':(['metal','case_c'],1),'impact_soft':(['soft_hit','cloth_c'],0),
 'impact_stone':(['stone','case_stone'],0),'impact_wood':(['wood','case_wood'],0),
 'flyby':(['whoosh','cloth_b'],0)
}
for n,(k,v) in singles.items():single(n,k,v,level=.36 if n.startswith('casing_') else .52)
two('draw',['cloth_a','cloth_b'],['metal_handle_c','latch_b'],.68,.23,.49,0,.54)
two('put_away',['cloth_b','cloth_c'],['metal_handle_d','latch_a'],.55,.16,.40,1,.49)
two('inspect_movement',['cloth_a','cloth_c'],['camera','metal_handle_a'],.65,.24,.46,2,.47)
two('bipod_deploy',['metal_slide_d','metal_handle_b'],['latch_c','metal_clicks'],.59,.22,.49,0,.57)
two('bipod_retract',['metal_slide_e','metal_handle_d'],['latch_b','ratchet'],.51,.19,.40,0,.55)
two('echo_cycling',['metal_slide_b','metal_handle_b'],['latch_a','switch'],.43,.18,.34,0,.59)
two('echo_sensor_open',['servo_a','servo_b'],['latch_c','camera'],.38,.15,.28,0,.52)
two('echo_sensor_close',['servo_b','servo_c'],['switch','latch_b'],.31,.13,.22,0,.50)
two('eclipse_panel_unlock',['latch_a','ratchet'],['metal_slide_c','metal_handle_b'],.24,.18,.14,0,.54)
two('eclipse_panel_open',['servo_b','servo_c'],['metal_slide_d','metal_handle_b'],.66,.42,.18,0,.64)
two('eclipse_panel_close',['servo_c','servo_a'],['metal_slide_e','metal_handle_c'],.5,.22,.35,0,.61)
two('eclipse_ready',['latch_b','switch'],['beep_a','beep_b'],.20,.17,.12,0,.56)
two('eclipse_cancel',['servo_c','servo_b'],['latch_c','metal_slide_a'],.50,.21,.36,0,.49)
two('cooling_start',['steam_a','steam_b'],['metal_handle_d','latch_c'],.64,.21,.02,0,.55)
single('cooling_loop',['steam_b','steam_a','steam_c'],0,'continuous',.36)
two('cooling_end',['steam_c','steam_a'],['latch_b','metal_handle_a'],.37,.22,.27,0,.46)
single('breath_hold',['breath_a','breath_c'],0,'continuous',.22)
single('breath_recovery',['breath_b','breath_a'],0,'continuous',.25)
two('power_on_electronics',['servo_a','camera'],['beep_a','beep_b'],.59,.20,.46,0,.42)
mix('diagnostic_startup',[(0,['beep_a','beep_b'],.22,0,'hit',1),(.35,['beep_b','beep_c'],.18,0,'hit',.9),(.73,['beep_a','beep_c'],.25,1,'hit',.65)],.40)
mix('overheat_warning',[(0,['beep_c','beep_a'],.26,0,'hit',1),(.48,['beep_c','beep_b'],.28,1,'hit',.85)],.44)
mix('first_equip',[(0,['cloth_a','cloth_b'],.8,2,'hit',.6),(.42,['metal_handle_a','metal_slide_b'],.46,1,'hit',.75),(.98,['servo_a','servo_b'],.75,0,'continuous',.6),(1.69,['beep_b','beep_a'],.27,0,'hit',.85),(2.06,['latch_a','switch'],.25,1,'hit',.75)],.62)
mix('eclipse_prepare',[(0,['metal_slide_a','metal_handle_b'],.45,0,'hit',.75),(.36,['servo_b','servo_c'],.71,0,'continuous',.50),(.95,['steam_a','steam_b'],.41,1,'continuous',.30),(1.4,['metal_slide_d','latch_a'],.27,1,'hit',.7),(1.62,['latch_b','switch'],.18,0,'hit',1)],.68)
# Three different cinematic game action signatures assembled ONLY out of recorded reports and Foley.
# Source labels are media IDs, not parameters or representations of a real weapon.
for i in range(3):
 suffix='' if i==0 else '_'+str(i+1)
 mix('shoot_needle'+suffix,[(0,(['shot_a','shot_c'] if i==0 else ['shot_c','shot_a']),.70,i,'hit',1),(0,['shot_b','shot_far'],1.15,i,'hit',.23),(.28,['shot_distant','shot_far'],.9,i,'hit',.12)],.82 if i==0 else .79)
 mix('shoot_echo_first'+suffix,[(0,['shot_c','shot_a'],.97,i,'hit',1),(.015,['shot_theatre','shot_b'],.72,i,'hit',.17)],.78)
 mix('shoot_echo_second'+suffix,[(0,['shot_c','shot_a'],.96,i+3,'hit',1),(.06,['shot_distant','shot_far'],.99,i,'hit',.23)],.80)
 mix('shoot_eclipse'+suffix,[(0,(['shot_theatre','shot_b'] if i!=2 else ['shot_b','shot_theatre']),1.75,i,'hit',1),(0,(['shot_a','shot_c'] if i==0 else ['shot_c','shot_a']),.69,i,'hit',.48),(.04,['shot_b','shot_far'],2.19,i,'hit',.39),(.40,['shot_distant','shot_far'],1.7,i,'hit',.17)],.83)
single('shoot_needle_far',['shot_far','shot_distant'],0,'hit',.54)
single('shoot_echo_first_far',['shot_distant','shot_far'],0,'hit',.49)
single('shoot_echo_second_far',['shot_far','shot_distant'],1,'hit',.50)
mix('shoot_eclipse_far',[(0,['shot_far','shot_distant'],2.30,0,'hit',1),(.25,['shot_distant','shot_far'],1.84,0,'hit',.38)],.60)
single('interior_reflection',['shot_far','shot_distant'],0,'hit',.29)
single('mountain_echo',['shot_distant','shot_far'],0,'hit',.32)
# RC3: no spoken archive or radio noise. A restrained tactile diagnostic cue,
# made only from verified recorded camera movement and physical button sounds.
mix('archive_signal',[(0,['camera'],.43,0,'hit',.56),(.45,['beep_a'],.15,0,'hit',.22),(.83,['latch_b'],.24,0,'hit',.37)],.37,seconds=3.45)
# Compatibility aliases use original recorded material rather than obsolete synthetic clips.
aliases={'shoot':'shoot_needle','shoot_3p':'shoot_needle_far','silence':'shoot_needle_far','silence_3p':'shoot_echo_first_far','empty':'empty_trigger','bolt_open':'bolt_unlock','bolt_close':'bolt_return','mag_in':'magazine_insertion','mag_out':'magazine_removal','reload_settle':'magazine_click','zoom':'scope_zoom_up','bipod':'bipod_deploy','bipod_fold':'bipod_retract','shell_drop':'casing_landing_on_stone','shell_eject':'casing_ejection','inspect':'inspect_movement','cloth':'draw','breath':'breath_hold','echo':'mountain_echo','archive':'archive_signal'}
for n,original in aliases.items(): events[n]=events[original].copy(); provenance[n]=provenance[original]+[{'alias_of':original}]
assert set(events)==set(old),(set(old)-set(events),set(events)-set(old))
def write(item):
 n,y=item;w=W/(n+'.wav');o=O/(n+'.ogg')
 with wave.open(str(w),'wb') as f:
  f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes(np.int16(np.clip(y,-1,1)*32767).tobytes())
 subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(w),'-c:a','libvorbis','-q:a','5',str(o)],check=True)
 return {'name':n,'duration':len(y)/SR,'peak_dbfs':round(20*np.log10(np.max(np.abs(y))),2),'ogg_sha256':hashlib.sha256(o.read_bytes()).hexdigest(),'wav_sha256':hashlib.sha256(w.read_bytes()).hexdigest(),'source':provenance[n]}
if '--archive-only' in sys.argv:
 old_rows={x['name']:x for x in json.loads((R/'audio_manifest.json').read_text())}
 for n in ('archive_signal','archive'):
  old_rows[n]=write((n,events[n]))
 rows=[old_rows[n] for n in sorted(old_rows)]
else:
 with ThreadPoolExecutor(max_workers=5) as pool: rows=list(pool.map(write,sorted(events.items())))
(R/'audio_manifest.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n')
used=sorted({x['source'] for row in rows for x in row['source'] if 'source' in x})
print('All',len(events),'logical events,',len(used),'distinct licensed recordings used, no synthesis. Max peak',max(r['peak_dbfs'] for r in rows))
# Sample showcase includes actual event sounds, not synthetic labels or background.
parts=[(.2,'shoot_needle'),(2.0,'bolt_unlock'),(2.24,'bolt_movement'),(2.6,'bolt_return'),(2.97,'bolt_lock'),(3.7,'echo_sensor_open'),(4.2,'shoot_echo_first'),(4.9,'shoot_echo_second'),(6.8,'eclipse_panel_open'),(7.7,'eclipse_prepare'),(9.5,'eclipse_ready'),(9.95,'shoot_eclipse'),(12.5,'cooling_loop'),(16.1,'archive_signal')]
y=np.zeros(round(17.6*SR))
for at,key in parts:
 i=round(at*SR);x=events[key];N=min(len(y)-i,len(x));y[i:i+N]+=x[:N]
y*=.72/max(np.max(np.abs(y)),1e-8)
with wave.open(str(R/'Polaris-047-Recorded-Audio-Preview.wav'),'wb') as f:
 f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes(np.int16(y*32767).tobytes())
subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(R/'Polaris-047-Recorded-Audio-Preview.wav'),'-c:a','libvorbis','-q:a','5',str(R/'Polaris-047-Recorded-Audio-Preview.ogg')],check=True)
with (R/'AUDIO-CREDITS.md').open('w') as f:
 f.write('# Polaris 047 RC3 — источники звука\n\nВсе источники ниже опубликованы на Freesound как CC0 1.0. Использованы публичные высококачественные preview MP3, а не оригинальные lossless WAV; загрузка оригиналов может требовать аккаунт. Никакой синтез речи, осциллятор, искусственный шум или старый синтетический OGG не использовался. Только обрезка, сведённые слои запиcей, короткие fades и регулировка амплитуды. Речевые записи и радиофрагмент исключены, событие archive — короткое записанное механическое подтверждение. Записи остаются CC0; сохранены авторы и ссылки.\n\n')
 for k in used:
  i=records[k];f.write(f'- {i["title"]} — {i["author"]}, {i["url"]}, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), media SHA-256 {i["sha256"]}.\n')
 f.write('\nМаппинг каждого OGG, всех записанных сегментов и контрольных сумм — audio_manifest.json. Список загруженных/отклонённых кандидатов — sources.json.\n')
