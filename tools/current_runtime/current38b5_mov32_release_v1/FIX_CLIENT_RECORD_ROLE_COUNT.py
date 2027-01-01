import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
p=R/'DERIVE_RELEASE_CONTROLS.py';a=p.read_bytes();s=a.decode()
old="assert len(q)==1 and q[0]['content']==w"
new="assert len(q)==2 and all(v['content']==w for v in q) and q[0]==q[1]"
assert s.count(old)==1 and new not in s
t=s.replace(old,new);assert t.replace(new,old)==s
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for n,b in [('DERIVE_RELEASE_CONTROLS.v2.py',t.encode()),('COMPLETE_DERIVER_ROLE_COUNT_INVERSE.json',(json.dumps(dict(schema='heptatorch.exact-two-observed-client-records.v1',before=pin(a),after=pin(t.encode()),before_utf8=s,after_utf8=t,old=old,new=new,whole_inverse_equal=True,original_failure_preserved=True,native_executed=False),sort_keys=True,indent=2)+'\n').encode())]:
 with(R/n).open('xb')as f:assert f.write(b)==len(b)
 assert(R/n).read_bytes()==b
print(json.dumps(dict(status='PASS_COMPLETE_SOURCE_INVERSE',v2=pin(t.encode())),sort_keys=True))
