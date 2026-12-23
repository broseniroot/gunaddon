"""Original synthetic score & foley. No samples, recordings or licensed third-party sound effects."""
from pathlib import Path
import numpy as np, subprocess, json, math, wave, sys
from scipy import signal
ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'pack/assets/kordon_precision/tacz_sounds/polaris'
SR=44100
def rng(n):return np.random.default_rng(78410+n)
def bp(raw,lo,hi):
 lo=max(30,lo);hi=min(20000,hi)
 return signal.sosfilt(signal.butter(3,[lo,hi],btype='bandpass',fs=SR,output='sos'),raw)
def hp(raw,f):return signal.sosfilt(signal.butter(2,f,btype='highpass',fs=SR,output='sos'),raw)
def low(raw,f):return signal.sosfilt(signal.butter(2,f,btype='lowpass',fs=SR,output='sos'),raw)
def env(t,at,dec,dur):
 u=t-at;return np.where(u>=0,(1-np.exp(-np.maximum(u,0)*1800))*np.exp(-np.maximum(u,0)/dec)*np.clip((dur-np.maximum(u,0))*240,0,1),0)
def burst(n,mode):
 length={'shoot':1.19,'shoot_3p':1.56,'silence':.69,'silence_3p':.81,'echo':1.24}[mode];t=np.arange(round(SR*length))/SR;g=rng(n);r=g.normal(size=len(t));base= np.zeros_like(t); damp=mode.startswith('silence'); far=mode.endswith('3p') or mode=='echo'
 if mode!='echo':
  raw=bp(r,180 if damp else 400,2800 if damp else 8200)
  base+=raw*env(t,.010,.025 if damp else .037,.20)*(1 if not far else .66)
  base+=bp(g.normal(size=len(t)),90,490)*env(t,.012,.12 if not damp else .070,.58)*1.25
  base+=np.sin(2*math.pi*(68*t+8.5*(1-np.exp(-t*16))))*env(t,.012,.094,.4)*.32
  base+=bp(g.normal(size=len(t)),740,4400)*env(t,.039,.018,.10)*.20
 for delay,amp,dc,lo,hi in [(.083,.27,.10,130,2400),(.17,.22,.12,80,1970),(.285,.16,.16,80,1570),(.434,.11,.19,75,1200),(.60,.082,.19,70,1000),(.81,.045,.15,80,790)]:
  if damp:amp*=.19;delay*=.70
  if far:amp*=2.2;delay*=1.09
  base+=amp*bp(g.normal(size=len(t)),lo,hi)*env(t,delay,dc,.75)
 if far:base=low(base,1830 if not damp else 1150)
 return base
def item(n,style,strikes,extra=0):
 length=max(w[0]+w[1]*6 for w in strikes)+.055;t=np.arange(round(SR*length))/SR;g=rng(n);out=np.zeros_like(t)
 for i,(a,d,pitch,amp) in enumerate(strikes):
  noise=g.normal(size=len(t));e=env(t,a,d,max(.05,d*5));raw=bp(noise,450 if style!='soft' else 240,3500 if style!='bright' else 6500)
  harmonic=(np.sin(2*np.pi*pitch*(t-a))+.46*np.sin(2*np.pi*pitch*2.76*(t-a))+.13*np.sin(2*np.pi*pitch*4.28*(t-a)))
  out+=(.45*raw+.4*harmonic)*e*amp
 if extra:
  a=.015;dur=min(.24,length*.58);gate=np.clip(np.sin(np.pi*np.clip((t-a)/dur,0,1)),0,1)**1.4;out+=bp(g.normal(size=len(t)),480,4300)*gate*extra*np.clip(1+.55*np.sin(2*np.pi*(33*t+40*t*t)),0,2)
 return out
def whoosh(n,dt,lo,hi):
 t=np.arange(int(dt*SR))/SR;g=rng(n);x=t/dt
 e=(np.sin(np.pi*x))**2*np.clip(1+.20*np.sin(2*np.pi*3*x),0,2)
 return bp(g.normal(size=len(t)),lo,hi)*e
def put(name,wav,peak):
 wav=hp(wav,42);wav*=np.linspace(0,1,len(wav)).clip(0,.001)/.001
 wav[-min(360,len(wav)):]*=np.linspace(1,0,min(360,len(wav)));wav=wav*.79+.21*np.tanh(wav*1.45);wav*=10**(peak/20)/max(1e-8,np.abs(wav).max())
 if '--source-only' in sys.argv:
  p=ROOT/'sources/audio-master'/(name+'.wav');p.parent.mkdir(parents=True,exist_ok=True)
  with wave.open(str(p),'wb') as f:
   f.setsampwidth(2);f.setnchannels(1);f.setframerate(SR);f.writeframes(np.rint(np.clip(wav,-1,1)*32767).astype('<i2').tobytes())
 else:
  proc=subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac','1','-i','pipe:0','-c:a','libvorbis','-q:a','4','-map_metadata','-1','-metadata','artist=Kordon Precision','-metadata','comment=Original synthetic game audio',str(OUT/(name+'.ogg'))],input=wav.astype('<f4').tobytes(),check=True)
 return round(len(wav)/SR,3)
def main():
 OUT.mkdir(parents=True,exist_ok=True);(ROOT/'work').mkdir(exist_ok=True);stats={}
 for i,(name,peak) in enumerate([('shoot',-3.2),('shoot_3p',-5.5),('silence',-10.3),('silence_3p',-12.5),('echo',-15.5)]):stats[name]=put(name,burst(13+i,name),peak)
 defs={
 'bolt_open':('firm',[(.008,.014,480,.81),(.028,.029,255,.67),(.082,.035,652,.43)],.14,-11.3),
 'bolt_close':('firm',[(.013,.028,214,.76),(.071,.018,744,.82),(.087,.034,346,.31)],.09,-10.5),
 'mag_out':('soft',[(.012,.018,420,.61),(.055,.036,161,.83),(.101,.020,357,.31)],.10,-13.3),
 'mag_in':('firm',[(.008,.023,173,.75),(.024,.049,225,.93),(.071,.019,647,.56),(.118,.018,382,.26)],.08,-11.6),
 'empty':('bright',[(.008,.017,1151,.51),(.021,.020,565,.76)],.0,-17),
 'shell_eject':('bright',[(.009,.019,1810,.56),(.028,.016,835,.37)],0,-19),
 'shell_drop':('bright',[(.010,.061,1780,.81),(.142,.030,2090,.48),(.201,.020,1540,.26),(.238,.014,2060,.13)],0,-20.5),
 'draw':('soft',[(.018,.025,414,.45),(.157,.036,198,.73),(.217,.020,784,.23)],.30,-16.7),
 'put_away':('soft',[(.025,.015,518,.34),(.139,.042,185,.83),(.205,.023,269,.28)],.25,-17.0),
 'inspect':('soft',[(.015,.025,443,.36),(.112,.029,323,.50),(.271,.016,570,.35)],.24,-20),
 'reload_settle':('soft',[(.025,.032,253,.68),(.108,.025,467,.32)],.15,-17.3),
 'zoom':('bright',[(.015,.012,1220,.43),(.054,.016,835,.62),(.077,.009,1190,.21)],.0,-19),
 'bipod':('firm',[(.014,.019,804,.76),(.084,.023,327,.68),(.136,.016,671,.39),(.197,.026,288,.52)],.076,-14.8),
 'bipod_fold':('firm',[(.014,.014,540,.76),(.096,.020,488,.62),(.154,.024,352,.61)],.06,-15.5)}
 for i,(name,(st,db,extra,pk)) in enumerate(defs.items()): stats[name]=put(name,item(80+i,st,db,extra),pk)
 for i,(name,dt,lo,hi,pk) in enumerate([('breath',.82,160,1140,-26),('cloth',.33,240,2800,-24),('flyby',.40,470,3900,-17.5)]):
  w=whoosh(180+i,dt,lo,hi)
  if name=='flyby':
   t=np.arange(len(w))/SR;w+=.24*np.sin(2*np.pi*(760*t-580*t*t/.40))*np.sin(np.pi*t/dt)**4
  stats[name]=put(name,w,pk)
 (ROOT/'work/soundbank.json').write_text(json.dumps(stats,indent=2))
 print('OGG mono 44100 Hz',len(stats),'files',round(sum(stats.values()),2),'s')
if __name__=='__main__':main()
