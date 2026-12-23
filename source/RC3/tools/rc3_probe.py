"""Timed loopback-only Forge QA with an explicit receipt, never a live deployment."""
import argparse, json, os, pathlib, re, signal, socket, subprocess, threading, time
P=pathlib.Path
root=P(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('label',choices=('baseline','047-integrated','047-reopen','047-realworld-copy','047-final','047-final-reopen','047-final-r2','047-rc2','047-rc2-reopen','047-rc3','047-rc3-reopen','047-rc3-final'))
parser.add_argument('--stage',default=str(root/'tests/server047'))
parser.add_argument('--timeout',type=int,default=740)
parser.add_argument('--observe',type=int,default=45)
a=parser.parse_args()
stage=P(a.stage).resolve()
assert stage.is_relative_to(root/'tests') and (stage/'local-launch.sh').is_file()
props=dict(s.split('=',1) for s in (stage/'server.properties').read_text().splitlines() if s and not s.startswith('#') and '=' in s)
assert props['server-ip']=='127.0.0.1' and props['enable-rcon']=='false'
port=int(props['server-port'])
def listen():
 try:
  with socket.create_connection(('127.0.0.1',port),1):return True
 except OSError:return False
assert not listen(),'QA port is in use'
base=root/'logs'/a.label
start=time.monotonic()
proc=subprocess.Popen(['sh','./local-launch.sh'],cwd=stage,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,bufsize=1)
r={'stage':stage.name,'label':a.label,'started_at':time.strftime('%Y-%m-%dT%H:%M:%S%z'),'done':False,'bind_loopback':False,'stop_requested':False,'commands':[],'events':[]}
def reader():
 with open(str(base)+'.log','w',encoding='utf-8',buffering=1) as lg:
  for line in proc.stdout:
   lg.write(line)
   x=re.search(r'Done \(([0-9.]+)s\)!',line)
   if x:
    r['done']=True;r['forge_done_s']=float(x.group(1));r['wall_ready_s']=round(time.monotonic()-start,2)
   if any(t in line for t in ('Kordon-Precision','kordon_precision:','Kordon-Expedition','Overall:','Uncaught exception','Mixin apply failed','Exception in server tick loop','Failed to load mod list','Failed to load datapacks','Unknown function','Time is','Stopping server','All dimensions are saved','There are 0 of a max','POLARIS_NQA','TPS from last','Tick durations','Tick duration','Load from last')):
    r['events'].append(line.strip()[:380])
thread=threading.Thread(target=reader,daemon=True)
thread.start()
def send(s):
 try:
  proc.stdin.write(s+'\n');proc.stdin.flush()
  r['commands'].append(s)
 except (BrokenPipeError,OSError):pass
try:
 while not r['done'] and proc.poll() is None and time.monotonic()-start<a.timeout:time.sleep(.4)
 if r['done'] and proc.poll() is None:
  r['bind_loopback']=listen()
  send('list')
  time.sleep(4);send('forge tps')
  time.sleep(4);send('time query gametime')
  time.sleep(4)
  if a.label!='baseline':
   send('datapack list enabled')
   time.sleep(4)
   send('function kordon_precision:qa/kit')
   time.sleep(4)
  stop_at=time.monotonic()+max(0,a.observe-20)
  did_steady=False
  while proc.poll() is None and time.monotonic()<stop_at:
   if not did_steady and time.monotonic()-start>r['wall_ready_s']+44:
    send('forge tps')
    send('spark tps')
    did_steady=True
   time.sleep(.5)
  if proc.poll() is None:send('time query gametime');time.sleep(3)
 if proc.poll() is None:
  r['stop_requested']=True;send('stop')
  try:proc.wait(100)
  except subprocess.TimeoutExpired:proc.terminate();proc.wait(15)
finally:
 if proc.poll() is None:proc.kill();proc.wait()
 thread.join(2)
 r['exit_code']=proc.returncode
 (base.with_suffix('.json')).write_text(json.dumps(r,indent=2,ensure_ascii=False)+'\n')
 print(json.dumps(r,ensure_ascii=False))
