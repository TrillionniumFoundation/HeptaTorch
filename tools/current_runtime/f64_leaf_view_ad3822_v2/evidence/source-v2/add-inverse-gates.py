from pathlib import Path
import json,hashlib
P=Path('/run/heptatorch-f64-leafview-ad3822-v2/source-package')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n');p.chmod(0o644)
s=(P/'compose.py').read_text();rec=json.loads((P/'composer-inverse.json').read_bytes());before=' return lock\n'
after=''' for basis,derived,record in [(HERE/'basis-compose-v1.py',HERE/'compose.py',HERE/'composer-inverse.json')]:
  original=basis.read_bytes();actual=derived.read_bytes();change=json.loads(record.read_bytes())
  need(pin(original)==change['before'] and pin(actual)==change['after'],'whole composer inverse identities')
  forward=original
  for e in change['edits']:
   a=e['before'].encode();b=e['after'].encode();need(forward.count(a)==1,'whole composer forward count');forward=forward.replace(a,b)
  need(forward==actual,'whole composer forward')
  for e in reversed(change['edits']):
   a=e['before'].encode();b=e['after'].encode();need(forward.count(b)==1,'whole composer inverse count');forward=forward.replace(b,a)
  need(forward==original,'whole composer reverse')
 change=json.loads((HERE/'audit-inverse.json').read_bytes());original=(HERE/'originals/f64_dtype_audit.hepta').read_bytes();actual=definitions((HERE/'kernels.hepta').read_bytes())['f64_dtype_audit']
 need(pin(original)==change['before'] and pin(actual)==change['after'],'whole audit inverse identities')
 for e in change['edits']:
  a=e['before'].encode();b=e['after'].encode();need(original.count(a)==1 and actual.count(b)==1,'whole audit edit count');need(original.replace(a,b)==actual and actual.replace(b,a)==original,'whole audit forward and reverse')
 return lock
'''
assert s.count(before)==1;s=s.replace(before,after);rec['edits'].append(dict(before=before,after=after));rec['after']=pin(s.encode())
rev=s
for e in reversed(rec['edits']):assert rev.count(e['after'])==1;rev=rev.replace(e['after'],e['before'])
assert rev==(P/'basis-compose-v1.py').read_text()
(P/'compose.py').write_text(s);save(P/'composer-inverse.json',rec)
rows=[]
for p in sorted(P.rglob('*')):
 if p.is_file()and p.name!='source-lock.json':p.chmod(0o644);rows.append(dict(path=p.relative_to(P).as_posix(),**pin(p.read_bytes())))
save(P/'source-lock.json',dict(schema='closed-leafview-ad-audit-source-v2',files=rows))
print(json.dumps(dict(source_files=len(rows)+1,compose=pin(s.encode()),whole_edits=len(rec['edits']))))
