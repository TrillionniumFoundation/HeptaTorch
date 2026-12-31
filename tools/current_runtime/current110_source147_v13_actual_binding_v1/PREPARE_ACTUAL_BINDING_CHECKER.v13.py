"""Preserve the full v12 binding reviewer; substitute only v13 identities and observed report pins."""
from pathlib import Path
import ast,hashlib,json
w=Path(__file__).resolve().parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def lit(r):return"dict(bytes=%d,sha256='%s')"%(r['bytes'],r['sha256'])
def save(p,b):
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
old=(w/'VERIFY_ACTUAL_BINDING.v12.py').read_bytes()
assert hashlib.sha1(b'blob '+str(len(old)).encode()+b'\0'+old).hexdigest()=='98320cffdf43e7989df25c32b5287f1d4e14d6e4'
actual=json.loads(json.loads((w/'actual-binding/H_STREAMS_01.raw.json').read_bytes())['stdout']['text'])
assert actual['report']['bytes']==1347657
changes=[
('heptatorch-source147-parent-lifetime-v12','heptatorch-source147-v13-install-transfer'),
("dict(bytes=1347657,sha256='ce740b063a5acb0f6f7fa8e757253dbcb8394ec7cda3384a96d8e40abfdd2ddf')",lit(actual['report'])),
("dict(bytes=124574,sha256='2ed59950792178d01ff9f3b64658044e6dc150fb0bc8ced7b632880fd821ff29')",lit(actual['compressed'])),
('complete-original-source-prelaunch-binding.v12','complete-original-source-prelaunch-binding.v13'),
('1a2cc163a65-13a23-4695','1a2cc7f9f23-13a23-4da7'),
('complete-actual-original-binding-review.v12','complete-actual-original-binding-review.v13')]
raw=old;edits=[]
for a,b in changes:
 a,b=a.encode(),b.encode();assert raw.count(a)==1,(a,raw.count(a));i=raw.index(a);new=raw[:i]+b+raw[i+len(a):];edits.append(dict(offset=i,before=a.decode(),after=b.decode(),whole_before=pin(raw),whole_after=pin(new)));raw=new
back=raw
for e in reversed(edits):
 a,b=e['before'].encode(),e['after'].encode();i=e['offset'];assert pin(back)==e['whole_after']and back[i:i+len(b)]==b;back=back[:i]+a+back[i+len(b):];assert pin(back)==e['whole_before']
assert back==old;ast.parse(raw)
save(w/'VERIFY_ACTUAL_BINDING.v13.py',raw)
save(w/'BINDING_CHECKER_WHOLE_INVERSE.v13.json',enc(dict(before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(raw),whole_utf8=raw.decode()),edits=edits,complete_forward_reverse=True,all_original_predicates_and_identical_full_decode_bound_retained=True)))
print(json.dumps(dict(checker=pin(raw),edits=len(edits),unchanged_decode_bound=1347658)))
