from pathlib import Path
import ast,hashlib,json
w=Path(__file__).resolve().parent;oldroot=Path('/tmp/heptatorch-source147-core-lifetime-v11/working')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2)+'\n').encode()
def lit(r):return"dict(bytes=%d,sha256='%s')"%(r['bytes'],r['sha256'])
def save(p,b):
 if p.exists():assert p.read_bytes()==b,str(p)
 else:p.write_bytes(b)
old=(oldroot/'VERIFY_ACTUAL_BINDING_V11.py').read_bytes();before=json.loads((oldroot/'actual-binding/COMPLETE_BINDING_TERMINAL_REVIEW.json').read_bytes());actual=json.loads(json.loads((w/'actual-binding/H_STREAMS_01.raw.json').read_bytes())['stdout']['text'])
changes=[('heptatorch-source147-core-lifetime-v11','heptatorch-source147-parent-lifetime-v12'),(lit(before['report']),lit(actual['report'])),(lit(before['compressed']),lit(actual['compressed'])),('complete-original-source-prelaunch-binding.v11','complete-original-source-prelaunch-binding.v12'),('1a2cbfafbfb-13a23-4363','1a2cc163a65-13a23-4695'),('complete-actual-original-binding-review.v11','complete-actual-original-binding-review.v12')]
raw=old;edits=[]
for a,b in changes:
 a,b=a.encode(),b.encode();assert raw.count(a)==1,(a,raw.count(a));i=raw.index(a);new=raw[:i]+b+raw[i+len(a):];edits.append(dict(offset=i,before=a.decode(),after=b.decode(),whole_before=pin(raw),whole_after=pin(new)));raw=new
back=raw
for e in reversed(edits):
 a,b=e['before'].encode(),e['after'].encode();i=e['offset'];assert pin(back)==e['whole_after']and back[i:i+len(b)]==b;back=back[:i]+a+back[i+len(b):];assert pin(back)==e['whole_before']
assert back==old;ast.parse(raw)
save(w/'VERIFY_ACTUAL_BINDING_V12.py',raw);save(w/'BINDING_CHECKER_WHOLE_INVERSE.json',enc(dict(before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(raw),whole_utf8=raw.decode()),edits=edits,complete_forward_reverse=True,all_original_predicates_and_identical_full_decode_bound_retained=True)))
print(json.dumps(pin(raw)))
