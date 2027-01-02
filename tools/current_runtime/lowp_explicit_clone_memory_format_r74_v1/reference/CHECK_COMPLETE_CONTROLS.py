#!/usr/bin/env python3
"""Read every frozen clone44 control and verify full text inverses without executing tensors."""
import ast,hashlib,json,os,resource,signal,time
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
start=time.process_time();wall=time.monotonic()
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def fn(s,n):
 t=ast.parse(s);x=next(x for x in t.body if isinstance(x,ast.FunctionDef)and x.name==n);return ''.join(s.splitlines(keepends=True)[x.lineno-1:x.end_lineno])
D=Path(__file__).parent
PINS=json.loads("{\"CHECK_CLONE44.py\":{\"bytes\":26261,\"sha256\":\"c4307e6ccccde82abbfb15257ef4fc7cf7373fa771f4af4f27a422ea4ab6c65e\",\"git_blob_sha\":\"7d9363a4bf73b8dcf9df4ec2ac4357ddde11e2bc\"},\"RUN_CLONE44_ONCE.py\":{\"bytes\":4606,\"sha256\":\"3b72da1a8c450ea14116a4a167a90ca6026a27c433ba4ab308bdf7edd6c4310c\",\"git_blob_sha\":\"c429d9421616b2eab086bb1fc3ec759713535410\"},\"PLAN44.json\":{\"bytes\":39116,\"sha256\":\"06536407af486a59a9cd42dedc7153acd9ef967f3e4d8feaaf5e67c200aa055c\",\"git_blob_sha\":\"d656c83c3255ae5dcc91bbe0f2ba990f010f16c5\"},\"SUM_COMMON.py\":{\"bytes\":4826,\"sha256\":\"39f3d5d163822a40bbc0a2cace5e9333f8b7a2e558c30d7fb1c0a44af6f3ef30\",\"git_blob_sha\":\"d9512067820a78a4d6912281986686a679829ad5\"},\"PROC_EXIT_PIPE_SUPERVISOR.v3.py\":{\"bytes\":15445,\"sha256\":\"26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0\",\"git_blob_sha\":\"2669a64343eb0250bd0f12b32675a33fb62853d5\"},\"PROC_EXIT_NATIVE_HELPERS.v2.py\":{\"bytes\":43508,\"sha256\":\"1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13\",\"git_blob_sha\":\"3bab5a762ac47b6c0f9d614cf5bcb8d5fbed8e73\"},\"COMPLETE_WORKER_INVERSE.json\":{\"bytes\":48394,\"sha256\":\"099552c4b40ad9e185023c01d8aa901a079c55436c70570c8bcc84b5a9b86796\",\"git_blob_sha\":\"9ccd1d0b3c046ae33a81c1208a88d6f75aa66edc\"},\"COMPLETE_OUTER_INVERSE.json\":{\"bytes\":1049,\"sha256\":\"00c7bb4c679f6d8d10e01a9f97fec77689228ef5006f635e1f3f5c9012e48da7\",\"git_blob_sha\":\"e8e72247a9edf36d255713aa3c4dede8e3199638\"},\"ORIGINAL_CONTIGUOUS32_WORKER.py\":{\"bytes\":23263,\"sha256\":\"3eb8edebdeae4b58057576aad298a5044304fbefe8d4a3cf19586d821a4e5fb8\",\"git_blob_sha\":\"e216092f4be295acca0bbd9fdfea3b5f2ae32063\"},\"ORIGINAL_CONTIGUOUS32_OUTER.py\":{\"bytes\":4588,\"sha256\":\"2e6267abb8bc445b758815bf5bf56e6ce9561367deda7ed8df109776331a1a20\",\"git_blob_sha\":\"158fe519f9c4f7aabd49fec9f74e8a39bad9ae81\"},\"REFERENCE_REQUEST.v1.json\":{\"bytes\":6303,\"sha256\":\"65150112de71899c218defbd22af7cdb197419aec857986cf14212785d88de16\",\"git_blob_sha\":\"9231518e3ea461ac4e3fcd7801145be05e5decce\"}}")
data={n:(D/n).read_bytes()for n in PINS}
for n,b in data.items():
 need(pin(b)==PINS[n],'complete frozen control '+n)
 if n.endswith('.py'):ast.parse(b,filename=n)
relations={}
for kind,new,old,rn in [('worker','CHECK_CLONE44.py','ORIGINAL_CONTIGUOUS32_WORKER.py','COMPLETE_WORKER_INVERSE.json'),('outer','RUN_CLONE44_ONCE.py','ORIGINAL_CONTIGUOUS32_OUTER.py','COMPLETE_OUTER_INVERSE.json')]:
 r=json.loads(data[rn]);before=data[old].decode();after=data[new].decode();need(pin(data[old])==r['parent']and pin(data[new])==r['candidate'],'full relation endpoints')
 cur=before
 for e in r['edits']:need(cur.count(e['before'])==1,'forward unique');cur=cur.replace(e['before'],e['after'],1)
 need(cur==after,'complete forward reconstruction')
 for e in reversed(r['edits']):need(cur.count(e['after'])==1,'reverse unique');cur=cur.replace(e['after'],e['before'],1)
 need(cur==before,'complete reverse reconstruction');relations[kind]=dict(edits=len(r['edits']),whole_forward_inverse=True)
for n in ['load','site_audit','snapshot','caught']:need(fn(data['CHECK_CLONE44.py'].decode(),n)==fn(data['ORIGINAL_CONTIGUOUS32_WORKER.py'].decode(),n),'whole original observer '+n)
q=json.loads(data['REFERENCE_REQUEST.v1.json']);plan=json.loads(data['PLAN44.json'])
need(q['kind']=='reference'and q['cohort']==plan['cohort']==dict(cases=44,stages=132),'fixed reference role and case counts')
need(q['cohort_name']==plan['cohort_name'],'same frozen cohort')
need(q['limits']==dict(CPU_seconds=90,alarm_seconds=120,outer_seconds=150,AS_bytes=2147483648,nice=19,aggregate_cgroup_enforced=False),'unchanged original resources')
need(len(plan['cases'])==44 and [x['case']for x in plan['cases']]==list(range(1,45)),'whole ordered plan')
for x in plan['cases']:
 raw=bytes.fromhex(x['storage_hex']);need(pin(raw)==x['storage_pin'],'whole original input bits');count=1
 for d in x['base_shape']:count*=d
 need(len(raw)==count*{0:4,4:8,5:2,6:2}[x['dtype']],'full typed base storage')
 need(len(x['shape'])==len(x['strides'])<=4 and x['dtype']==x['target_dtype'],'declared dtype/rank')
 for name in ['None','preserve_format','contiguous_format','channels_last','channels_last_3d']:need(name in data['CHECK_CLONE44.py'].decode(),'format observable')
need("IMAGE=(0,'UNBOUND_ROOT_IMAGE')"in data['CHECK_CLONE44.py'].decode()and 'UNBOUND_ROOT_NATIVE_BINDING_SCHEMA'in data['CHECK_CLONE44.py'].decode(),'unbound native template hard rejected')
site=Path(q['site']);manifest=Path(q['site_manifest']['path']);m=manifest.read_bytes();need(pin(m)==q['site_manifest']['content']and site.is_dir(),'fixed persistent site manifest exists unchanged')
rows=json.loads(m);need(len(rows)==15400 and sum(x['bytes']for x in rows.values())==794430212,'complete fixed site census')
for n,b in data.items():need((D/n).read_bytes()==b,'all controls unchanged after validation')
report=dict(schema='heptatorch.clone44.reference-controls.actual-source-report.v1',status='PASS_COMPLETE_FROZEN_CONTROLS_AND_FULL_INVERSES',controls=PINS,relations=relations,unchanged_original_functions=['load','site_audit','snapshot','caught'],reference_cases=44,reference_stages=132,whole_site_audit_deferred_to_actual_reference=True,native_unbound=True,Torch_executed=False,HIA_VM_executed=False,native_executed=False,limits=dict(CPU_seconds=10,alarm_seconds=15,AS_bytes=268435456,nice=19),CPU_seconds=time.process_time()-start,wall_seconds=time.monotonic()-wall)
raw=(json.dumps(report,sort_keys=True,indent=2)+'\n').encode()
with (D/'STATIC_PREPARATION_REPORT.json').open('xb')as f:need(f.write(raw)==len(raw),'whole create')
need((D/'STATIC_PREPARATION_REPORT.json').read_bytes()==raw,'complete output readback')
print(json.dumps(dict(status=report['status'],CPU_seconds=report['CPU_seconds'],wall_seconds=report['wall_seconds'],report=pin(raw))))
