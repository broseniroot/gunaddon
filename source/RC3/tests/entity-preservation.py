"""Read entity-region summaries; emit counts/types only, never player IDs or names."""
import json,sys,struct,zlib,gzip,io,collections
from pathlib import Path
def nbt(data):
 f=io.BytesIO(data)
 def read(n):
  b=f.read(n)
  if len(b)!=n: raise ValueError('truncated')
  return b
 def num(k):return struct.unpack('>'+k,read(struct.calcsize(k)))[0]
 def string():return read(num('H')).decode('utf8','replace')
 def item(t):
  if t in (1,2,3,4,5,6):return num({1:'b',2:'h',3:'i',4:'q',5:'f',6:'d'}[t])
  if t==7:return read(num('i'))
  if t==8:return string()
  if t==9:
   kind=num('B');return [item(kind) for _ in range(num('i'))]
  if t==10:
   d={}
   while (kind:=num('B')):
    key=string();d[key]=item(kind)
   return d
  if t in (11,12):return [item({11:3,12:4}[t]) for _ in range(num('i'))]
  raise ValueError('unknown type')
 t=num('B');string();return item(t)
def collect(root):
 out={};errors=0
 for p in root.rglob('*.mca'):
  if p.parent.name!='entities' or p.stat().st_size<8192:continue
  with p.open('rb') as f:
   loc=struct.unpack('>1024I',f.read(4096))
   for l in loc:
    if not l:continue
    try:
     f.seek((l>>8)*4096);l=struct.unpack('>I',f.read(4))[0];b=f.read(l)
     if b[0]==1:data=gzip.decompress(b[1:])
     elif b[0]==2:data=zlib.decompress(b[1:])
     elif b[0]==3:data=b[1:]
     else: errors+=1;continue
     entities=nbt(data).get('Entities',[])
     def add(e):
      u=tuple(e.get('UUID',[]));id=e.get('id','unknown')
      if u:out[u]=(id,bool(e.get('PersistenceRequired',0) or 'CustomName' in e or 'Owner' in e or 'Passengers' in e or 'vehicle' in id or 'superbwarfare:' in id or id.endswith(('boat','minecart','item_frame','armor_stand'))))
      for c in e.get('Passengers',[]):add(c)
     for e in entities:add(e)
    except (ValueError,EOFError,IndexError,struct.error,zlib.error,TypeError): errors+=1
 return out,errors
a,ea=collect(Path(sys.argv[1]));b,eb=collect(Path(sys.argv[2]))
missing=set(a)-set(b);added=set(b)-set(a)
print(json.dumps({'before_entities':len(a),'after_entities':len(b),'missing_by_type':dict(collections.Counter(a[u][0] for u in missing)),'new_by_type':dict(collections.Counter(b[u][0] for u in added)),'missing_persistent_or_transport_by_type':dict(collections.Counter(a[u][0] for u in missing if a[u][1])),'parse_errors_before':ea,'parse_errors_after':eb},indent=2))
