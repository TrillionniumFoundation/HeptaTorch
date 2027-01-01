import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def put(n,b):
 p=HERE/n
 with p.open("xb")as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
before=(ROOT/"integration88f4-v1/CHECK_INSTALL.py").read_text()
assert pin(before.encode())==dict(bytes=8446,sha256="78ea231f215308bf35a8dc3ebfffc17c2c68ca62876383d6818255b67b924b9f")
pairs=[("(60006, 'dde9f16f7103a26aa22ef7c7bca1f3ab04969ebb072f42647e174b7ba85e80b6')","(60245, '5b87ffd60585207a468b3d5fb22a2baf1df77e4a681a003ddba2c89fc2cecfcd')"),("(11422, '8bef7f7916edaa071053c085538937af6f4004ea9dfbb4c7c4c8466026fd9121')","(11422, 'e2c1427007c58ba71c1110e73484ccbcd717b8d17da9fa5f9ec025e719c5a289')"),("(16769024, 'f221ad192bc40b4372f731dad5306c2da67ff8ae4a36e8b14a7226d83dc87665')","(16441344, 'dce1bb7a93bbba885c22e0c4ec91c3a58c7496e74884ee5678399dd05c83e760')")]
after=before
for a,b in pairs:assert after.count(a)==1 and b not in after;after=after.replace(a,b)
reverse=after
for a,b in reversed(pairs):assert reverse.count(b)==1;reverse=reverse.replace(b,a)
assert reverse==before;ast.parse(after)
worker=put("CHECK_INSTALL.py",after.encode())
sup=(ROOT/"native88f4-post-build-v1/RUN_NATIVE_API_ONCE.py").read_bytes()
assert pin(sup)==dict(bytes=3705,sha256="8b2a92d11de429df63faf359256c0017f068dbda54d533a81af21d734bcc7f3f")
supervisor=put("RUN_NATIVE_API_ONCE.py",sup)
relation=dict(schema="heptatorch.compact-installed-smoke.complete-binding-inverse.v1",before=pin(before.encode()),after=pin(after.encode()),before_utf8=before,after_utf8=after,edits=pairs,whole_forward_reverse_inverse=True,all_computations_comparisons_two_cases_and_resource_limits_unchanged=True,supervisor_unchanged=pin(sup),new_native_executed=False)
put("COMPLETE_SMOKE_RELATION.json",(json.dumps(relation,sort_keys=True,indent=2)+"\n").encode())
request=dict(schema="heptatorch.installed88f4-mov32.smoke.request.v1",worker=worker,arguments=["--installed",str(HERE/"installed-v1"),"--entry",str(HERE/"release-v1/ENTRY.py"),"--output",str(HERE/"actual-installed-smoke-v1/result")],limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),native_executed=True,Torch_executed=False)
row=put("REQUEST_INSTALLED_SMOKE.json",(json.dumps(request,sort_keys=True,indent=2)+"\n").encode())
print(json.dumps(dict(status="PASS_BINDINGS_ONLY",worker=worker,supervisor=supervisor,request=row),sort_keys=True),flush=True)
