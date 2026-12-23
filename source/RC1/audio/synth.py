#!/usr/bin/env python3
"""Original procedural Foley and stylized impact effects for the fictional Minecraft addon. No samples or real-world acoustic model."""
from pathlib import Path
import numpy as np, subprocess, wave, json, hashlib
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parent
WAV=ROOT/'masters'; OGG=ROOT/'pack/assets/kordon_precision/tacz_sounds/polaris'; WAV.mkdir(exist_ok=True); OGG.mkdir(parents=True,exist_ok=True)
SR=44100
rng=np.random.default_rng(4702055)
def times(d): return np.arange(int(SR*d))/SR
def peak(y,level=.76):
    y=np.asarray(y,dtype=float); y=np.nan_to_num(y); y-=np.mean(y)
    fade=min(len(y)//2,1000)
    if fade: y[-fade:]*=np.linspace(1,0,fade)
    return y*level/max(np.max(np.abs(y)),1e-8)
def noise(t, smooth=3):
    s=rng.standard_normal(len(t))
    if smooth>1: s=np.convolve(s,np.ones(smooth)/smooth,'same')*np.sqrt(smooth)
    return s
def hit(d=.12, pitch=650, decay=20, power=.6):
    t=times(d)
    return power*(.55*noise(t,3)+.35*np.sin(2*np.pi*pitch*t)*np.exp(-9*t)+.10*np.sin(2*np.pi*1.47*pitch*t))*np.exp(-decay*t)
def step(d=.32,pitch=160):
    t=times(d)
    return (.65*noise(t,18)+.35*np.sin(2*np.pi*pitch*t))*np.sin(np.pi*np.minimum(t/d,1))**2*np.exp(-2*t)
def chirp(d=.17, f=440, end=660):
    t=times(d); phase=2*np.pi*(f*t+(end-f)/(2*d)*t*t)
    return np.sin(phase)*np.sin(np.pi*t/d)**2*.4
def mix(d, parts):
    y=np.zeros(int(d*SR))
    for at,x,amp in parts:
        a=int(at*SR); n=min(len(x),len(y)-a)
        if n>0:y[a:a+n]+=amp*x[:n]
    return y
def clanks(d, points, p=500):
    return mix(d,[(at,hit(min(.22,d-at),p*(1+0.13*i),20+3*i),vol) for i,(at,vol) in enumerate(points)])
def foley(d, points, p=500, sw=.2):
    return mix(d,[(0,step(d,p/3),sw),(0,clanks(d,points,p),1)])
def impact(kind,far=False,var=0):
    d={'needle':1.25,'echo_first':1.12,'echo_second':1.22,'eclipse':2.35}[kind]
    t=times(d)
    size={'needle':1,'echo_first':.84,'echo_second':.88,'eclipse':1.4}[kind]
    # Abstract cinematic thud/noise palette; no physical source or real ammunition data.
    attack=(1-np.exp(-t*900))*np.exp(-t*32)
    body=(1-np.exp(-t*160))*np.exp(-t*(8 if kind!='eclipse' else 5))
    thud=np.sin(2*np.pi*(64+var*3)*t + .6*np.sin(t*28))*np.exp(-t*11)
    core=.86*noise(t,2)*attack+.62*noise(t,14)*body+.34*thud*size
    ring=np.sin(2*np.pi*(310+var*11)*t)*np.exp(-t*16)
    y=mix(d,[(0,core,1),(.021,ring,.13),(.17,core,.14),(.32,core,.073),(.51,core,.035),(.83,core,.018)])
    if far:
        y=np.convolve(y,np.ones(47)/47,'same'); y=mix(d,[(.018,y,.7),(.18,y,.26)])
    return peak(y,.77 if not far else .54)
assets={}
def put(name,y,lvl=.59): assets[name]=peak(y,lvl)
# Main, third-person, and alternative takes
for k in ('needle','echo_first','echo_second','eclipse'):
    put('shoot_'+k,impact(k),.79)
    put('shoot_'+k+'_far',impact(k,True),.52)
    for i in (2,3): put('shoot_'+k+'_'+str(i),impact(k,var=i),.76)
defs={
'draw':(.78,[(.12,.42),(.42,.65),(.65,.5)],390,.52),
'put_away':(.62,[(.1,.42),(.38,.35),(.51,.45)],320,.45),
'first_equip':(2.4,[(.12,.4),(.57,.7),(1.25,.46),(2.07,.75)],470,.4),
'bolt_unlock':(.20,[(.02,.95),(.10,.55)],890,.10),
'bolt_movement':(.32,[(.02,.5),(.13,.35),(.26,.68)],470,.65),
'bolt_return':(.29,[(.03,.4),(.20,.85)],650,.43),
'bolt_lock':(.20,[(.015,.95),(.105,.5)],730,.15),
'magazine_release':(.22,[(.02,.9),(.102,.44)],560,.12),
'magazine_removal':(.39,[(.03,.45),(.22,.7),(.3,.28)],410,.48),
'magazine_insertion':(.49,[(.03,.38),(.30,.9),(.40,.68)],350,.32),
'magazine_click':(.22,[(.04,.9),(.09,.5)],970,.08),
'magazine_check':(.51,[(.10,.65),(.35,.82)],780,.24),
'empty_trigger':(.17,[(.015,1),(.064,.38)],1010,.06),
'mode_selector':(.23,[(.025,.58),(.12,.84)],640,.07),
'echo_sensor_open':(.45,[(.01,.47),(.17,.44),(.36,.78)],510,.30),
'echo_sensor_close':(.36,[(.025,.45),(.29,.73)],465,.25),
'eclipse_panel_unlock':(.35,[(.02,.56),(.15,.88),(.25,.49)],310,.28),
'eclipse_panel_open':(.72,[(.03,.50),(.18,.3),(.42,.5),(.62,.88)],280,.40),
'eclipse_panel_close':(.60,[(.01,.4),(.25,.35),(.51,.95)],340,.45),
'eclipse_ready':(.32,[(.02,.96),(.18,.55)],530,.05),
'eclipse_cancel':(.61,[(.08,.45),(.33,.52),(.51,.61)],350,.25),
'scope_zoom_up':(.15,[(.022,.58),(.10,.96)],1190,.06),
'scope_zoom_down':(.16,[(.022,.70),(.11,.90)],780,.06),
'scope_cover':(.26,[(.03,.45),(.18,.79)],620,.12),
'bipod_deploy':(.72,[(.04,.5),(.22,.65),(.34,.5),(.57,.8)],580,.24),
'bipod_retract':(.61,[(.03,.55),(.24,.39),(.49,.77)],480,.24),
'cooling_start':(.7,[(.04,.6),(.25,.4),(.57,.72)],300,.36),
'cooling_end':(.5,[(.03,.46),(.28,.65),(.41,.75)],440,.25),
'casing_ejection':(.35,[(.014,.8),(.12,.31),(.24,.26)],1500,.07),
'casing_landing_on_stone':(.52,[(.02,1),(.12,.55),(.24,.25),(.35,.14)],1400,.08),
'casing_landing_on_metal':(.65,[(.02,1),(.10,.7),(.21,.45),(.37,.25),(.49,.15)],1950,.04),
'casing_landing_on_wood':(.42,[(.03,.9),(.16,.42),(.29,.16)],770,.13),
'casing_landing_on_soft_ground':(.3,[(.03,.65),(.17,.22)],220,.28),
'inspect_movement':(.76,[(.22,.42),(.48,.48),(.64,.38)],500,.55)}
for name,(d,pts,p,sw) in defs.items():
    put(name,foley(d,pts,p,sw),.54 if name!='empty_trigger' else .44)
    if name in ('bolt_lock','bolt_movement','magazine_click','casing_landing_on_stone','casing_landing_on_metal','empty_trigger','mode_selector'):
        put(name+'_2',foley(d,pts,p*1.11,sw),.50)
put('power_on_electronics',mix(.72,[(.03,chirp(.12,350,490),.7),(.24,chirp(.21,480,620),.7),(.49,hit(.12,850),.3)]),.34)
put('diagnostic_startup',mix(1.2,[(.08,chirp(.16,396,530),.7),(.37,chirp(.17,520,670),.55),(.64,chirp(.19,650,530),.4),(.92,chirp(.15,530,820),.5)]),.30)
put('overheat_warning',mix(.97,[(.05,chirp(.2,520,460),.7),(.43,chirp(.2,520,450),.7)]),.31)
t=times(3.4); put('cooling_loop',(noise(t,17)*(.4+.6*np.sin(t*np.pi/3.4)**2)+np.sin(t*2*np.pi*73)*.07)*np.sin(np.pi*t/3.4)**.8,.34)
put('breath_hold',step(.88,180),.18); put('breath_recovery',step(1.45,140),.23)
put('eclipse_prepare',mix(1.8,[(.01,foley(.38,[(.02,.65),(.18,.8)],280,.3),.8),(.36,foley(.48,[(.05,.55),(.3,.71)],440,.46),.6),(.75,step(.74,78),.6),(1.48,hit(.26,540),.76)]),.56)
put('echo_cycling',foley(.54,[(.03,.78),(.20,.37),(.46,.82)],490,.28),.48)
put('flyby',mix(.4,[(.02,chirp(.26,730,230),.3),(.03,step(.31,160),.8)]),.35)
for name,p in [('wood',300),('stone',550),('glass',1650),('soft',150),('metal',920)]:
    put('impact_'+name,foley(.34,[(.015,.9),(.12,.28)],p,.42),.40)
put('interior_reflection',mix(.96,[(.03,impact('needle',True),.25),(.18,impact('needle',True),.13)]),.28)
put('mountain_echo',mix(2.8,[(.31,impact('needle',True),.34),(.91,impact('needle',True),.20),(1.55,impact('needle',True),.12)]),.29)
# An original Morse-like archive identification, not impersonated voice.
archive=mix(2.4,[(.08,step(.48,100),.13),(.2,chirp(.09,600,600),.5),(.40,chirp(.22,600,600),.43),(.75,chirp(.09,600,600),.5),(1.12,chirp(.25,670,670),.5),(1.51,chirp(.09,670,670),.5),(1.80,chirp(.20,480,480),.4)])
put('archive_signal',archive,.32)
aliases={'shoot':'shoot_needle','shoot_3p':'shoot_needle_far','silence':'shoot_needle_far','silence_3p':'shoot_needle_far','empty':'empty_trigger','bolt_open':'bolt_unlock','bolt_close':'bolt_return','mag_in':'magazine_insertion','mag_out':'magazine_removal','reload_settle':'magazine_click','zoom':'scope_zoom_up','bipod':'bipod_deploy','bipod_fold':'bipod_retract','shell_drop':'casing_landing_on_stone','shell_eject':'casing_ejection','inspect':'inspect_movement','cloth':'draw','breath':'breath_hold','echo':'mountain_echo','archive':'archive_signal'}
for name,src in aliases.items(): assets[name]=assets[src]
def write(item):
    name,y=item
    w=WAV/(name+'.wav'); o=OGG/(name+'.ogg')
    with wave.open(str(w),'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes(np.int16(np.clip(y,-1,1)*32767).tobytes())
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-i',str(w),'-c:a','libvorbis','-q:a','5',str(o)],check=True)
    return {'name':name,'duration':round(len(y)/SR,4),'peak_dbfs':round(20*np.log10(np.max(np.abs(y))),2),'wav_sha256':hashlib.sha256(w.read_bytes()).hexdigest(),'ogg_sha256':hashlib.sha256(o.read_bytes()).hexdigest()}
with ThreadPoolExecutor(max_workers=6) as pool: results=list(pool.map(write,sorted(assets.items())))
(ROOT/'audio_manifest.json').write_text(json.dumps(results,indent=2)+'\n')
print(f'{len(results)} OGG, {len(assets)-len(aliases)} original effects, {len(aliases)} aliases; max peak {max(x["peak_dbfs"] for x in results):.2f} dBFS')
# Listening sample of modes and core Foley with pauses.
sample=mix(16.8,[(.2,assets['shoot_needle'],1),(2.2,assets['bolt_unlock'],1),(2.44,assets['bolt_movement'],1),(2.83,assets['bolt_return'],1),(3.2,assets['bolt_lock'],1),(4.1,assets['echo_sensor_open'],1),(4.7,assets['shoot_echo_first'],1),(5.4,assets['shoot_echo_second'],1),(7.1,assets['eclipse_panel_open'],1),(8.0,assets['eclipse_prepare'],1),(9.7,assets['eclipse_ready'],1),(10.15,assets['shoot_eclipse'],1),(12.5,assets['cooling_loop'],1),(16.0,assets['cooling_end'],1)])
with wave.open(str(ROOT/'Polaris-047-Audio-Preview.wav'),'wb') as f:
    f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes(np.int16(peak(sample,.84)*32767).tobytes())
