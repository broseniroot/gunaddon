#!/usr/bin/env python3
"""Reverse-map project SRG identifiers only; never rewrite runtime @Mixin string selectors. Supply local, legally obtained SRG lookup JSON."""
from pathlib import Path
import re,json,sys
root=Path(__file__).resolve().parents[1];src=root/'src/runtime/java';dest=root/'src/main/java'
names={s:n for family in json.load(open(sys.argv[1])).values() for n,_,s in family};seen={}
pat=re.compile(r'"(?:\\.|[^"\\])*"|\b[mf]_\d+_\b')
def repl(m):
 k=m[0]
 if k.startswith('"'):return k
 if k not in names:raise Exception("Unmapped native name: "+k)
 seen[k]=names[k];return names[k]
for f in sorted(src.rglob('*.java')):
 out=dest/f.relative_to(src);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(pat.sub(repl,f.read_text()))
print('Official names:',len(list(dest.rglob('*.java'))),'files;',len(seen),'referenced mappings.')
