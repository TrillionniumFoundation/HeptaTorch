import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
a=(R/'REQUEST_INSTALLED_SMOKE.json').read_bytes()
assert hashlib.sha256(a).hexdigest()=='78405d11bf8bc3da36c661f86647bb8ee9304d3d4f887f973a67a9ba174f1c1f'
q=json.loads(a);assert q['native_execution_requested']is True and 'native_executed'not in q
q['native_executed']=True
b=(json.dumps(q,sort_keys=True,indent=2)+'\n').encode()
reverse=json.loads(b);del reverse['native_executed'];assert reverse==json.loads(a)
def pin(x):return dict(bytes=len(x),sha256=hashlib.sha256(x).hexdigest())
for n,body in [('REQUEST_INSTALLED_SMOKE.v2.json',b),('COMPLETE_SMOKE_REQUEST_ROLE_RELATION.json',(json.dumps(dict(schema='heptatorch.original-native-scope-request-binding.v1',before=pin(a),after=pin(b),before_utf8=a.decode(),after_utf8=b.decode(),original_supervisor_native_scope_key_bound=True,worker_and_case_set_and_limits_unchanged=True,native_executed_by_binder=False),sort_keys=True,indent=2)+'\n').encode())]:
 with(R/n).open('xb')as f:assert f.write(body)==len(body)
 assert(R/n).read_bytes()==body
print(json.dumps(dict(status='PASS_ORIGINAL_SUPERVISOR_REQUEST_BINDING',request=pin(b)),sort_keys=True))
