#!/usr/bin/env python3
"""Read-only structural checks for anonymized test worlds. Never ship world bytes."""
from pathlib import Path
import struct,gzip,json,sys,io
def nbt(path):
 f=io.BytesIO(gzip.decompress(path.read_bytes()))
 def read(n):
  b=f.read(n)
  if len(b)!=n:raise EOFError
  return b
 def num(k):return struct.unpack('>'+k,read(struct.calcsize(k)))[0]
 def string():return read(num('H')).decode('utf-8','replace')
 def item(t):
  if t==1:return num('b')
  if t==2:return num('h')
  if t==3:return num('i')
  if t==4:return num('q')
  if t==5:return num('f')
  if t==6:return num('d')
  if t==7:return read(num('i'))
  if t==8:return string()
  if t==9:
   u=num('B');return [item(u) for _ in range(num('i'))]
  if t==10:
   d={}
   while (u:=num('B'))!=0:
    name=string();d[name]=item(u)
   return d
  if t==11:return read(num('i')*4)
  if t==12:return read(num('i')*8)
  raise ValueError('Unexpected tag '+str(t))
 t=num('B');string();return item(t)
def region_inventory(p):
 zeros=0;bad=[];valid={}
 for f in p.rglob('*.mca'):
  r=f.relative_to(p).as_posix();size=f.stat().st_size
  if not size:zeros+=1;continue
  if size<8192:bad.append(r);continue
  with f.open('rb') as h:loc=struct.unpack('>1024I',h.read(4096))
  limit=(size+4095)//4096
  if any(x and (x>>8<2 or (x>>8)+(x&255)>limit) for x in loc):bad.append(r)
  valid[r]=sum(x!=0 for x in loc)
 return zeros,bad,valid
def compare(a,b):
 x,xe,xr=region_inventory(a);y,ye,yr=region_inventory(b)
 d=nbt(a/'level.dat')['Data'];e=nbt(b/'level.dat')['Data']
 def identity(v):return {'seed':v['WorldGenSettings']['seed'],'spawn':(v['SpawnX'],v['SpawnY'],v['SpawnZ']),'dimensions':sorted(v['WorldGenSettings']['dimensions'])}
 terrain=lambda x: '/region/' in '/'+x
 return {'level_identity_equal':identity(d)==identity(e),'nonempty_mca_before':len(xr),'nonempty_mca_after':len(yr),'empty_placeholders_before':x,'empty_placeholders_after':y,'bad_headers_before':len(xe),'bad_headers_after':len(ye),'terrain_slots_before':sum(v for k,v in xr.items() if terrain(k)),'terrain_slots_after':sum(v for k,v in yr.items() if terrain(k)),'terrain_files_missing':sum(terrain(k) for k in set(xr)-set(yr)),'terrain_files_with_fewer_slots':sum(1 for k,v in xr.items() if terrain(k) and v>yr.get(k,0)),'entity_file_slot_decreases':[{'file':k,'before':v,'after':yr.get(k,0)} for k,v in xr.items() if '/entities/' in '/'+k and v>yr.get(k,0)]}
if __name__=='__main__':
 print(json.dumps(compare(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
