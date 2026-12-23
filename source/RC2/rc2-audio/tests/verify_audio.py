from pathlib import Path
import hashlib,json,subprocess,concurrent.futures
import numpy as np
R=Path(__file__).resolve().parents[1]
m=json.loads((R/'audio_manifest.json').read_text());sources={x['key']:x for x in json.loads((R/'sources.json').read_text()) if x['status']=='PASS'}
prior=json.loads((R/'previous-ogg-sha256.json').read_text())
ogg=R/'pack/assets/kordon_precision/tacz_sounds/polaris'
assert len(m)==94 and set(prior)=={x['name'] for x in m}
assert all('publicdomain/zero/1.0' in r['license'] for r in sources.values())
ids=set()
for x in m:
 assert x['ogg_sha256']!=prior[x['name']],x['name']
 assert x['source']
 for s in x['source']:
  if 'id' in s:
   ids.add(s['id']);assert s['source'] in sources
 assert any('id' in s for s in x['source'])
def check(x):
 f=ogg/(x['name']+'.ogg')
 assert hashlib.sha256(f.read_bytes()).hexdigest()==x['ogg_sha256']
 j=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=codec_name,channels,sample_rate','-of','json',str(f)]))
 s=j['streams'][0];assert s['codec_name']=='vorbis' and s['channels']==1 and int(s['sample_rate'])==44100
 b=subprocess.check_output(['ffmpeg','-v','error','-i',str(f),'-f','f32le','-ac','1','-ar','44100','-'])
 y=np.frombuffer(b,np.float32)
 assert len(y)>0 and np.isfinite(y).all() and np.sqrt(np.mean(y*y))>1e-5
 pk=20*np.log10(np.max(np.abs(y)));assert pk<0,(x['name'],pk)
 return x['name'],round(float(pk),2)
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as p:rows=list(p.map(check,m))
print('PASS',len(rows),'OGG, all new, unique original source IDs',len(ids),'max decoded peak dBFS',max(x[1] for x in rows))
print('archive sources',[(x['source'],x['id']) for x in next(a for a in m if a['name']=='archive')['source'] if 'id' in x])
(R/'tests/verification.json').write_text(json.dumps({'files':len(rows),'all_changed':True,'sources_used':len(ids),'max_decoded_peak_dbfs':max(x[1] for x in rows),'peak_by_event':rows,'source_verified':True,'subjective_listening':'NOT TESTED (audio input unavailable)'},indent=2))
