import ast
import base64
import copy
import hashlib
import json
from pathlib import Path
import zlib

W=Path(__file__).resolve().parent
O=Path('/tmp/heptatorch-page-stack-probe-chain-prepared-v1')
D=Path('/tmp/heptatorch-copy-phase64-probes-prepared-v1')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
C=H+'/r54-page-stack-probe-controls-v1'
P=C+'/payload'

def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def row(path,b):return dict(path=path,**pin(b))
def put(n,b):
 if not isinstance(b,bytes):b=enc(b)
 p=O/n;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
 return dict(local=str(p),name=n,**pin(b))
def funcs(b):
 text=b.decode();lines=text.splitlines(keepends=True)
 return {n.name:''.join(lines[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(b).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
def inverse(before,after,label):
 return dict(schema='r54.copy-phase64.probe-whole-inverse.v1',label=label,
  before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),
  steps=[dict(offset=0,before=pin(before),after=pin(after),removed=before.decode(),inserted=after.decode())])
def edits_inverse(before,edits,label):
 work=before;steps=[]
 for old,new,title in edits:
  assert work.count(old)==1,title
  at=work.index(old);next_=work[:at]+new+work[at+len(old):]
  steps.append(dict(offset=at,before=pin(work),after=pin(next_),removed=old.decode(),inserted=new.decode(),label=title));work=next_
 result=inverse(before,work,label);result['steps']=steps;return work,result

O.mkdir(parents=True,exist_ok=False)
assets={}
def asset(name,b):
 assert name not in assets
 if not isinstance(b,bytes):b=enc(b)
 assets[name]=b;put('payload/'+name,b)
 return pin(b)

current_expected=Path('/tmp/heptatorch-page-stack-original-numerical-prepared-v1/EXPECTED_SOURCE.json').read_bytes()
current_cold=json.loads(Path('/tmp/heptatorch-page-stack-original-numerical-prepared-v1/NATIVE_REQUEST.ready.json').read_bytes())['cold']
old_cold=json.loads((W/'native-original/NATIVE_REQUEST.unbound.original.json').read_bytes())['cold']
old_expected=(W/'native-original/EXPECTED_SOURCE.original.json').read_bytes()
source_index=(W/'materialization-v2-actual/SOURCE_INDEX.json').read_bytes()
old_runner=(W/'hardswish-original/runner.py').read_bytes()
original_helpers=funcs(old_runner)
helper_names=('pin','enc','read','put','tree','finish_watch')

for name in ('COPY112_WORKER.py','COPY112_COMPARE.py','COPY112_COMPARE_WHOLE_INVERSE.json','COPY112_REUSED_COMPLETE_FUNCTIONS.json',
             'FIXED208_WORKER.py','FIXED208_WORKER.original.py','FIXED208_WORKER_WHOLE_INVERSE.json','FIXED208_COMPARE.py',
             'helpers/owner_observer.py','helpers/owner_client.py','installation.py'):
 asset(name,(D/name).read_bytes())
assert pin(assets['installation.py'])==dict(bytes=9408,sha256='cb82f282286595f14235cc27ac2e1dbb08b888f2dd8800ddf401b6c90691a865')
fixed_original=(D/'FIXED208_PLAN.original.json').read_bytes();fixed_plan=json.loads(fixed_original)
fixed_plan['owner_path']=P+'/helpers/owner_observer.py';assert len(fixed_plan['cases'])==208
asset('FIXED208_PLAN.json',fixed_plan)
asset('FIXED208_PLAN_WHOLE_INVERSE.json',inverse(fixed_original,assets['FIXED208_PLAN.json'],'original208 complete cases and comparisons; only owner helper locator'))
copy_original=(D/'COPY112_PLAN.json').read_bytes();copy_plan=json.loads(copy_original)
copy_plan['owner_path']=P+'/helpers/owner_observer.py';assert len(copy_plan['cases'])==112
asset('COPY112_PLAN.json',copy_plan)
asset('COPY112_PLAN_LOCATION_WHOLE_INVERSE.json',inverse(copy_original,assets['COPY112_PLAN.json'],'new112 planned population unchanged; exact installed owner helper locator'))
asset('endpoints/current/EXPECTED_SOURCE.json',current_expected)
asset('endpoints/legacy/EXPECTED_SOURCE.json',old_expected)
asset('helpers/current_build.py',(W/'native-original/current_build.original.py').read_bytes())
asset('helpers/page_stack_current_build.py',Path('/tmp/heptatorch-page-stack-original-numerical-prepared-v1/current_build.py').read_bytes())
asset('endpoints/current/PAGE_STACK_BUILD_BINDING.py',Path('/tmp/heptatorch-page-stack-original-numerical-prepared-v1/PAGE_STACK_BUILD_BINDING.py').read_bytes())
asset('environment/BIND_GENUINE_REFERENCE_ENVIRONMENT.py',(W/'reference-base/BIND_GENUINE_REFERENCE_ENVIRONMENT.py').read_bytes())
asset('environment/BINDING_REQUEST.ready.json',(W/'reference-base/BINDING_REQUEST.ready.json').read_bytes())
roles={}
for family in ('copy112','fixed208'):
 key=family+'-torch';roles[key]=dict(family=family,backend='torch',entry_policy='reference',endpoint='current',client='source',
  reference_role=None,output=H+'/r54-page-stack-'+key+'-v1')
 for endpoint in ('legacy','current'):
  key=family+'-'+endpoint;roles[key]=dict(family=family,backend='native',entry_policy='legacy'if endpoint=='legacy'else'current',
   endpoint=endpoint,client='source',reference_role=family+'-torch',output=H+'/r54-page-stack-'+key+'-v1')
roles['copy112-matching']=dict(family='copy112',backend='native',entry_policy='current',endpoint='current',client='matching-copy',
 reference_role='copy112-torch',output=H+'/r54-page-stack-copy112-matching-v1')

S=json.loads(source_index);ordinary={n:{k:r[k]for k in ('bytes','sha256')}for n,r in S['client14'].items()}
assert len(ordinary)==14
client=Path('/tmp/heptatorch-numeric-copy-phase64-v1/candidate/client14')
matching={}
for name,wanted in ordinary.items():
 raw=(W/'matching-copy-tensor.py').read_bytes()if name=='heptatorch/_tensor.py'else(client/name).read_bytes()
 if name!='heptatorch/_tensor.py':assert pin(raw)==wanted
 matching[name]=pin(raw);asset('matching-client14/'+name,raw)
assert matching['heptatorch/_tensor.py']==dict(bytes=199374,sha256='05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd')
composition=(W/'MATCHING_CLIENT_COMPOSITION.original.json').read_bytes();assert len(composition)==24132
asset('MATCHING_CLIENT_COMPOSITION.original.json',composition)
merge=json.loads(composition)
assert merge['merged']==matching['heptatorch/_tensor.py']and merge['copy']==ordinary['heptatorch/_tensor.py']
assert {n:{k:r[k]for k in('bytes','sha256')}for n,r in merge['outputs'].items()}=={Path(n).name:r for n,r in matching.items()}
asset('MATCHING_CLIENT_RELATION.json',dict(schema='r54.copy-phase64.matching-client14-relation.v1',ordinary_client14=ordinary,
 matching_client14=matching,original_full_composition=pin(composition),qualification=None))

ref=json.loads((W/'reference-base/REFERENCE_REQUESTS.ready.json').read_bytes())['roles'][0]
reader_path=H+'/r54-smallint-classify-comparison-controls-v1/repository/tests/r54_smallint_classify_v1/installation_readback.py'
reader_raw=(W.parent/'r54-smallint-classify-v1/comparison/routes/installation_readback.py').read_bytes()
machine_raw=(W/'page-stack-machine-actual-v1/REPORT.json').read_bytes()
K=dict(root=C,roles=roles,populations=dict(copy112=112,fixed208=208),python=ref['python'],wheel=ref['wheel'],pip_install=ref['pip_install'],
 original_repository=H+'/r54-smallint-classify-comparison-controls-v1/repository',original_fixed208_plan=pin(fixed_original),
 installation_reader=row(reader_path,reader_raw),matching_client14=matching,endpoints={
  'legacy':dict(cold=old_cold),
  'current':dict(cold=current_cold,source_index=row(H+'/r54-smallint-copy-phase64-source-v2/SOURCE_INDEX.json',source_index),
   machine=row(H+'/r54-page-stack-machine-readback-actual-v1/REPORT.json',machine_raw))})
put('FIXED_BINDINGS.json',K)
old_main=old_runner[old_runner.index(b'q=json.load(sys.stdin);'):]
new_main=("K=json.loads("+repr(enc(K).decode())+")\n").encode()+(W/'PAGE_STACK_PROBE_RUNNER_BODY.py').read_bytes()
runner,runner_inverse=edits_inverse(old_runner,[
 (b'from pathlib import Path\n',b'from pathlib import Path\nimport zlib\n','strict full-stream readback dependency'),
 (old_main,new_main,'replace historical source52/cold53 locators with original current65 verifier and explicit seven roles')],
 'complete original fixed208 runner inverse; all six physical helpers and 330/30/10 budgets retained')
assert all(funcs(runner)[n]==original_helpers[n]for n in helper_names)
ast.parse(runner);compile(runner,'RUN_PROBE.py','exec')
asset('RUN_PROBE.py',runner)
put('RUNNER_WHOLE_INVERSE.json',runner_inverse)
put('RUNNER.original.py',old_runner)
put('PROBE_RUNNER_BODY.py',(W/'PAGE_STACK_PROBE_RUNNER_BODY.py').read_bytes())
put('FIXED208_PLAN.original.json',fixed_original)
put('COMPLETE_ORIGINAL_INSTALLATION_READER.py',reader_raw)
put('COMPLETE_ORIGINAL_ENVIRONMENT_BINDING.py',assets['environment/BIND_GENUINE_REFERENCE_ENVIRONMENT.py'])

manifest=dict(schema='r54.copy-phase64.explicit-probe-controls.v1',root=P,
 files={n:pin(raw)for n,raw in sorted(assets.items())},families=K['populations'],
 original_fixed208_plan=K['original_fixed208_plan'],qualified=False)
manifest_raw=enc(manifest);put('CONTROLS.json',manifest_raw)
manifest_row=row(C+'/CONTROLS.json',manifest_raw)
requests={};launches={}
for key,role in roles.items():
 q=dict(schema='r54.copy-phase64.explicit-probe-request.v1',role=key,ready=role['backend']=='torch',controls=manifest_row,reference=None)
 qr=enc(q);requests[key]=q
 launch=dict(host='ai395',executable=ref['python']['path'],args=['-I','-S','-B',P+'/RUN_PROBE.py'],cwd=H,env={},stdin=qr.decode(),
  timeout_seconds=420,memory_max_bytes=4<<30,nice=19,idempotency_key='r54-page-stack-probe-'+key+'-1')
 launches[key]=launch
 put('requests/'+key+('.ready.json'if role['backend']=='torch'else'.unbound.json'),qr)
 put('launches/'+key+('.ready.json'if role['backend']=='torch'else'.unbound.json'),launch)

install_files={'payload/'+n:b for n,b in assets.items()}
install_files['CONTROLS.json']=manifest_raw
install_files['evidence/RUNNER_WHOLE_INVERSE.json']=enc(runner_inverse)
for key,role in roles.items():
 suffix='.ready.json'if role['backend']=='torch'else'.unbound.json'
 install_files['requests/'+key+suffix]=enc(requests[key])
 install_files['launches/'+key+suffix]=enc(launches[key])
note='''# Copy entry and phase64 exact probes

Two fresh reference roles execute the fixed Torch 2.15.0+cpu installation.
The entire original environment binder and all eight actual byte products are
recomputed and compared, then each actual Torch worker performs all 12567
immutable-file, RECORD, mapped-library and before/after installation checks.
Both references retain the original AVX512, one-thread profile. The earlier
classifier references used AVX2 and are separate inputs, never substituted here.

The fixed208 worker preserves every original function and all original cases,
integer-word comparisons, non-finite cases, errors, identity and Owner rules.
Only explicit same-process installation collection is added. The new copy112
plan covers seven geometries, two source and two destination types, requires_grad
and no_grad. Each current endpoint additionally proves all 448 raw wrong-version
refusals preserve every Owner byte and pointer. Legacy raw refusal counts remain
zero by explicit scope; its whole public112 observation is recorded separately.

Five native requests remain unbound until the corresponding actual new reference
has been read completely: current and legacy copy112; the separately merged
matching+copy client on the same actual da4398 image; current and legacy fixed208.
Every native probe rereads the actual reference source, argv, interpreter,
installation, reports and full output inventory. The original complete64+1
build verifier is invoked for each selected native endpoint, preserving14 limits
and the16MiB image bound. Current machine/stack evidence is explicitly bound. The full current page-stack
toolchain helper verifies the original53 four-tool build files, both complete
images and the four startup immediates, then derives only the two physical path
classifiers in the full original generic build function. All other build globals
and predicates remain exact; the legacy endpoint still uses its original helper.

The original worker timeout330s, comparator30s and native/replay10s are unchanged.
The420s/4GiB/Nice19 host wrapper is explicitly new and is not presented as an
old recorded launch. Pure installation remains15CPU/30alarm/35outer/256MiB.
No actual Torch/native or qualification is supplied by this preparation.
'''
put('README.md',note.encode())
install_files['README.md']=note.encode()
whole=dict(schema='r54.copy-phase64.complete-probe-install-payload.v1',
 files={n:dict(**pin(b),whole_utf8=b.decode())for n,b in sorted(install_files.items())},
 manifest=manifest,runner_inverse=runner_inverse,readme='README.md')
decoded=enc(whole);compressed=zlib.compress(decoded,9)
assert len(decoded)<16<<20 and zlib.decompress(compressed)==decoded and len(compressed)<=1048576
envelope=dict(compressed=pin(compressed),decoded=pin(decoded),data_base64=base64.b64encode(compressed).decode())
put('COMPLETE_PAYLOAD.zlib-envelope.json',envelope)
put('EXACT_INSTALL_FILES.json',{n:dict(path=C+'/'+n,**pin(b))for n,b in sorted(install_files.items())})
q=dict(schema='r54.copy-phase64.probe-installation.v1',root=C,package=envelope,
 external=dict(source_index=K['endpoints']['current']['source_index'],machine_report=K['endpoints']['current']['machine'],
 cold_report=current_cold['supervised_report']),
 controller_resources=dict(cpu_seconds=15,alarm_seconds=30,memory_bytes=256<<20,outer_seconds=35,nice=19))
qr=enc(q);put('INSTALL_REQUEST.json',qr)
old_binding=(W/'native-original/native_binding_runner.txt').read_bytes();audit_helpers=funcs(old_binding)
prefix=('import ast,base64,hashlib,json,os,pathlib,resource,signal,stat,sys,zlib\nfrom pathlib import Path\n'
 "F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns');watch={}\n"
 f'REQUEST_PIN={pin(qr)!r}\nOUTPUT_ROOT={C!r}\n'
 'resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))\n'
 "def alarm(signum,frame):raise TimeoutError('bounded exact probe input installation')\n"
 'signal.signal(signal.SIGALRM,alarm);signal.alarm(30)\n'
 'def need(ok,message):\n if not ok:raise ValueError(message)\n').encode()
installer=prefix+b'\n\n'.join(original_helpers[n]for n in helper_names)+b'\n'+b'\n\n'.join(audit_helpers[n]for n in('allowed_path','audit'))+b'\n'+(W/'COPY_PHASE64_PROBE_INSTALL_BODY.py').read_bytes()
ast.parse(installer);compile(installer,'INSTALL_PROBES.py','exec')
assert all(funcs(installer)[n]==original_helpers[n]for n in helper_names)
assert all(funcs(installer)[n]==audit_helpers[n]for n in('allowed_path','audit'))
put('INSTALL_PROBES.py',installer)
put('INSTALLER_WHOLE_INVERSE.json',inverse(old_runner,installer,'six original physical helpers and original pure publish-only audit; no worker execution'))
put('ORIGINAL_PURE_BINDING_RUNNER.py',old_binding)
put('PROBE_INSTALL_BODY.py',(W/'COPY_PHASE64_PROBE_INSTALL_BODY.py').read_bytes())
il=dict(host='ai395',executable='/home/qq/.local/share/uv/python/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12',
 args=['-I','-S','-B','-c',installer.decode()],cwd=H,env={},stdin=qr.decode(),timeout_seconds=35,memory_max_bytes=256<<20,nice=19,
 idempotency_key='r54-page-stack-probe-controls-install-1')
put('INSTALL_LAUNCH.json',il)
put('PREPARE_COPY_PHASE64_PROBE_CHAIN.py',Path(__file__).read_bytes())
static=dict(schema='r54.copy-phase64.probe-static-preparation.v1',installed_files=len(install_files),
 payload_files=len(assets),payload_bytes=sum(len(b)for b in assets.values()),full_payload=pin(decoded),compressed=pin(compressed),
 fixed208_complete_population_unchanged=True,copy112_complete_population=112,current_raw_refusals_each=448,
 native_roles=5,reference_roles=2,all_native_requests_unbound=True,all_six_original_io_helpers_unchanged=True,
 original_environment_factory_complete_bytes_retained=True,complete_original_208_comparator_unchanged=True,
 original_worker_seconds=330,original_comparator_seconds=30,original_session_replay_seconds=10,
 new_outer_resources=dict(wall_seconds=420,memory_bytes=4<<30,nice=19),
 pure_install_resources=q['controller_resources'],new_reference_execution=None,new_native_execution=None)
put('STATIC_REPORT.json',static)
rows=[]
for p in sorted(O.rglob('*')):
 if p.is_file():
  raw=p.read_bytes();rows.append(dict(name=p.relative_to(O).as_posix(),local=str(p),**pin(raw),
   git_sha1=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()))
put('FILE_INDEX.json',rows)
print(json.dumps(dict(directory=str(O),files=len(rows),install_launch=pin(enc(il)),static=static),sort_keys=True))
