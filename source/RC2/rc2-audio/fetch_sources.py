#!/usr/bin/env python3
"""Download PUBLIC Freesound HQ preview URLs shown by authors' public pages.
No login, no original-file access bypass. Only CC0 (or explicit separately accepted CC-BY) sound pages."""
from pathlib import Path
import concurrent.futures,html,re,json,hashlib,subprocess,urllib.parse
R=Path(__file__).resolve().parent
sources={
 "shot_a":("LeMudCrab",163460),"shot_b":("trip2000",52284),"shot_c":("felix.blume",136399),"shot_distant":("moosegravy",431823),"shot_far":("trip2000",52357),"shot_theatre":("okieactor",415912),
 "latch_a":("xkeril",815492),"latch_b":("xkeril",815493),"latch_c":("xkeril",815491),"switch":("BlondPanda",778444),
 "metal_handle_a":("blaukreuz",459640),"metal_handle_b":("blaukreuz",459639),"metal_handle_c":("blaukreuz",459638),"metal_handle_d":("blaukreuz",459637),
 "metal_slide_a":("blaukreuz",459646),"metal_slide_b":("blaukreuz",459643),"metal_slide_c":("blaukreuz",459641),"metal_slide_d":("blaukreuz",459642),"metal_slide_e":("blaukreuz",459644),
 "camera":("khenshom",516486),"ratchet":("MrFossy",523282),"metal_clicks":("Sheyvan",475195),
 "case_a":("BlondPanda",777916),"case_b":("BlondPanda",777886),"case_c":("BlondPanda",777897),"case_d":("BlondPanda",777919),"case_soft":("BlondPanda",778026),"case_stone":("GrayJoy",210102),"case_wood":("MPTSound",552453),
 "cloth_a":("khenshom",527698),"cloth_b":("Mediasaur",789041),"cloth_c":("Mediasaur",789039),
 "breath_a":("jpjurilla",562366),"breath_b":("theshuggie",371012),"breath_c":("rrehl",717167),
 "servo_a":("JoontheFloof",740238),"servo_b":("JoontheFloof",740243),"servo_c":("JoontheFloof",740244),
 "steam_a":("jaimage",269667),"steam_b":("sniperous",365071),"steam_c":("wubitog",234782),
 "beep_a":("Braxen",345485),"beep_b":("SamuelGremaud",572435),"beep_c":("Braxen",345489),
 "glass":("BlondPanda",778608),"wood":("sadlyshoe",544266),"stone":("aerror",350749),"metal":("blaukreuz",459637),"soft_hit":("sadlyshoe",544268),"whoosh":("florianreichelt",447808),
 "radio":("Cloud-10",545961),"zero":("ReadeOnly",47636),"four":("ReadeOnly",47640),"seven":("ReadeOnly",47643)
}
def fetch(i):
 k,(user,id)=i; url='https://freesound.org/people/'+urllib.parse.quote(user,safe='')+'/sounds/'+str(id)+'/'
 page=R/'metadata'/f'{id}.html'
 try:
  p=subprocess.run(['curl','-qfLsS','--retry','1','--connect-timeout','8','--max-time','30',url,'-o',str(page)],capture_output=True,text=True)
  if p.returncode:raise ValueError('page HTTP/download: '+p.stderr.strip()[:100])
  s=page.read_text(errors='replace')
  # Require license on actual sound page, not a recommendation.
  a=re.search(r'<a[^>]*title="Go to the full license text"[^>]*href="([^"]+)"[^>]*>([^<]+)</a>',s)
  if not a or 'publicdomain/zero/1.0' not in a.group(1):raise ValueError('not CC0: '+str(a.groups() if a else None))
  loc=re.search(r'data-static-file-url="(https://cdn\.freesound\.org/previews/[^"]+)"',s)
  if not loc:raise ValueError('no public HQ preview')
  direct=html.unescape(loc.group(1))
  if not re.search(r'/'+str(id)+r'_\d+-hq\.(mp3|ogg)$',direct):raise ValueError('unexpected public url')
  dest=R/'raw'/f'{k}-{id}.{direct.rsplit(".",1)[1]}'
  p=subprocess.run(['curl','-qfLsS','--retry','1','--connect-timeout','8','--max-time','35',direct,'-o',str(dest)],capture_output=True,text=True)
  if p.returncode:raise ValueError('preview failed: '+p.stderr.strip()[:100])
  ff=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(dest)],capture_output=True,text=True,check=True)
  duration=float(ff.stdout)
  title=re.search(r'<title>(.*?)</title>',s,re.S)
  return {'key':k,'id':id,'author':user,'title':html.unescape(title.group(1).strip()) if title else k,'url':url,'license':a.group(1),'license_text':a.group(2),'public_hq_preview':direct,'file':dest.name,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'duration':duration,'status':'PASS'}
 except Exception as e:return {'key':k,'id':id,'url':url,'status':'FAIL','error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
 rs=[]
 for x in pool.map(fetch,sources.items()):
  rs.append(x);print(x['key'],x['status'],x.get('duration',x.get('error')),flush=True)
(R/'sources.json').write_text(json.dumps(rs,indent=2,ensure_ascii=False)+'\n')
print('PASS',sum(x['status']=='PASS' for x in rs),'/',len(rs))
