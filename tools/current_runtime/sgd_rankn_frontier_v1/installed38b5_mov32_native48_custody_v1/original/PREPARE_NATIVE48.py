import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
B=R.parent
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def fixed(p,w):
 b=p.read_bytes();assert pin(b)==w;return b
def put(n,b):
 p=R/n
 with p.open('xb')as f:assert f.write(b)==len(b)
 assert p.read_bytes()==b
 return dict(path=str(p),**pin(b))
before=fixed(B/'native88f4-post-build-v1/native48/CHECK_NATIVE_API48.py',dict(bytes=9785,sha256='20852e3cdb7e2470e659070df357b1442e570ce597e31899944286a7530ced49')).decode()
changes=[('f221ad192bc40b4372f731dad5306c2da67ff8ae4a36e8b14a7226d83dc87665','0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d'),('e46ee37ce07643ee25c7b2663d4a16a3a84821780847bd957407aa8b0418bd43','c0a8abb602d48b5a9da942a03470376df9f141f2d5022018e8311fc6b9f2fc1d'),('a.image.stat().st_size==16769024','a.image.stat().st_size==16441344'),('whole actual88f4 native image','whole actual38b5 compact native image')]
after=before
for a,z in changes:assert after.count(a)==1 and z not in after;after=after.replace(a,z)
reverse=after
for a,z in reversed(changes):assert reverse.count(z)==1;reverse=reverse.replace(z,a)
assert reverse==before;ast.parse(after)
worker=put('CHECK_NATIVE_API48.py',after.encode())
supervisor=fixed(B/'native88f4-post-build-v1/RUN_NATIVE_API_ONCE.py',dict(bytes=3705,sha256='8b2a92d11de429df63faf359256c0017f068dbda54d533a81af21d734bcc7f3f'))
put('RUN_NATIVE_API_ONCE.py',supervisor)
cases=B/'frontend-rankn-sgd-v1/CASES.json'
fixed(cases,dict(bytes=24804,sha256='a143628f3aec2cee12f979dbe22ede574ecaacec2c4345aaf7097aa638fcc6e6'))
installed=B/'integration38b5-mov32-v1/installed-v1'
image=installed/'bin/heptatorch'
fixed(image,dict(bytes=16441344,sha256='0193559b3183d252b90ccfd4dfa93fa7b52c6e612836fb5528de061833001d8d'))
manifest=json.loads(fixed(B/'precision/adam-rankn-client-v1/client-source-v1/result/CLIENT14_MANIFEST.json',dict(bytes=2683,sha256='1578c6bd60f64d9de6461779c5a9d4f1c18486755594034d5e8255010dd88cc0')))
assert len(manifest)==14
for n,w in manifest.items():fixed(installed/'client/heptatorch'/n,{k:w[k]for k in('bytes','sha256')})
relation=dict(schema='heptatorch.compact38-installed-regression48.complete-worker-inverse.v1',before_utf8=before,after_utf8=after,edits=changes,whole_inverse_equal=True,all48_cases_independent_dyadic_oracle_and_limits_unchanged=True,all14_installed_client_bytes_equal_original_Adam28_client=True,native_executed=False)
put('COMPLETE_WORKER_RELATION.json',(json.dumps(relation,sort_keys=True,indent=2)+'\n').encode())
q=dict(schema='heptatorch.current38b5-compact-installed.regression48.request.v1',worker=worker,arguments=['--client',str(installed/'client'),'--image',str(image),'--cases',str(cases),'--output',str(R/'actual-v1/result')],limits=dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),native_executed=True,Torch_executed=False)
request=put('REQUEST.json',(json.dumps(q,sort_keys=True,indent=2)+'\n').encode())
print(json.dumps(dict(status='PASS_BINDINGS_ONLY',worker=worker,request=request),sort_keys=True))
