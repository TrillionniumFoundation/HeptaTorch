import ast
import copy
import hashlib
import json
from pathlib import Path

W=Path(__file__).resolve().parent
O=Path('/tmp/heptatorch-copy-phase64-original-numerical-prepared-v1')
H='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
N=H+'/r54-smallint-copy-phase64-comparison-controls-v1'
A=H+'/r54-smallint-copy-phase64-comparison-actual-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def row(path,b):return dict(path=path,**pin(b))
def put(name,b):
 if not isinstance(b,bytes):b=enc(b)
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 assert p.read_bytes()==b
 return pin(b)
def whole_inverse(before,after,label):
 return dict(schema='r54.copy-phase64.original-numerical.whole-inverse.v1',label=label,
  before=dict(**pin(before),whole_utf8=before.decode()),after=dict(**pin(after),whole_utf8=after.decode()),
  steps=[dict(offset=0,before=pin(before),after=pin(after),removed=before.decode(),inserted=after.decode())])
def leaves(a,b,path=''):
 if type(a)is not type(b):return[dict(path=path,before=a,after=b)]
 if isinstance(a,dict):
  assert a.keys()==b.keys();return [z for k in sorted(a)for z in leaves(a[k],b[k],path+'/'+k)]
 if isinstance(a,list):
  assert len(a)==len(b);return[z for i,(x,y)in enumerate(zip(a,b))for z in leaves(x,y,path+'/'+str(i))]
 return []if a==b else[dict(path=path,before=a,after=b)]
def functions(raw):
 lines=raw.decode().splitlines(keepends=True)
 return {n.name:''.join(lines[n.lineno-1:n.end_lineno]).encode()for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}

O.mkdir(parents=True,exist_ok=False)
D=W/'native-original'
original_report=(D/'COMPARISON_INSTALL_REPORT.original.json').read_bytes();R=json.loads(original_report)
old_expected=(D/'EXPECTED_SOURCE.original.json').read_bytes();old_manifest=(D/'COMPLETE_SOURCE_INPUTS.original.json').read_bytes()
S_raw=(W/'materialization-v2-actual/SOURCE_INDEX.json').read_bytes();S=json.loads(S_raw)
SP_raw=(W/'materialization-v2-actual/REPORT.json').read_bytes();SP=json.loads(SP_raw)
CR_raw=(W/'supervised65-actual-v1/REPORT.json').read_bytes();CR=json.loads(CR_raw)
M_raw=(W/'machine-actual-v1/REPORT.json').read_bytes();M=json.loads(M_raw)
assert M['native']==CR['native']and M['units_decoded']==64 and M['source_index']==SP['source_index']
flat={}
for group,prefix in(('source82','source82/'),('client14','client14/'),('canonical_client14','canonical-client14/')):
 for n,r in S[group].items():flat[prefix+n]={k:r[k]for k in('bytes','sha256')}
assert len(flat)==110
expected=json.loads(old_expected)
expected['files']=flat;expected['runtime']=flat['source82/tools/current_runtime/source/runtime.hepta']
expected['actual_supervised_report']=row(H+'/r54-smallint-copy-phase64-supervised65-actual-v1/REPORT.json',CR_raw)
assert expected['limits']==S['limits']and expected['source_qualification']is expected['native_qualification']is None
new_expected=enc(expected)
manifest=json.loads(old_manifest);name='tests/r54_smallint_classify_v1/EXPECTED_SOURCE.json'
assert manifest['files'][name]==pin(old_expected)
manifest['files'][name]=pin(new_expected);new_manifest=enc(manifest)

old_unbound=(D/'NATIVE_REQUEST.unbound.original.json').read_bytes();old_ready=json.loads(old_unbound)
given=json.loads((D/'BINDING_REQUEST.original.json').read_bytes())['request']['references']
for role,key in(('original731','legacy_reference'),('additional1068','added_reference')):
 rr=given[role]['reference_report'];old_ready[key]=dict(directory=str(Path(rr['path']).parent),report=rr)
old_ready['ready']=True;old_ready_raw=enc(old_ready)
assert pin(old_ready_raw)==dict(bytes=2762,sha256='f4f3fdf85d3c5b6f2468ef4663a383668ac3408bec6b931e29e34428acb98d5e')
current=copy.deepcopy(old_ready)
current['cold']=dict(candidate=H+'/r54-smallint-copy-phase64-source-v2/candidate',source_index=SP['composition_index'],build_report=CR['build'],native=CR['native'],supervised_report=expected['actual_supervised_report'])
current['source_manifest']=row(N+'/repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json',new_manifest)
current['output']=A
new_request=enc(current)
old_launch=(D/'native_args.txt').read_bytes();launch=json.loads(old_launch)
launch['args']=['-I','-S','-B',N+'/repository/tests/r54_smallint_classify_v1/native_compare.py','--request',N+'/NATIVE_REQUEST.ready.json']
launch['idempotency_key']='r54-copy-phase64-native-original731-additional1068-1'
new_launch=enc(launch)
inverses={
 'repository/tests/r54_smallint_classify_v1/EXPECTED_SOURCE.json':whole_inverse(old_expected,new_expected,'six exact source members plus actual65 metadata'),
 'repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json':whole_inverse(old_manifest,new_manifest,'one complete expected-source member pin'),
 'native_request':whole_inverse(old_ready_raw,new_request,'actual current cold/source/output; both complete actual references retained'),
 'native_launch':whole_inverse(old_launch,new_launch,'same original native entry and all budgets; exact new control/output and unique key')}
for n,inv in inverses.items():
 inv['complete_leaf_differences']=leaves(json.loads(inv['before']['whole_utf8']),json.loads(inv['after']['whole_utf8']))
for n,b in [('EXPECTED_SOURCE.json',new_expected),('COMPLETE_SOURCE_INPUTS.json',new_manifest),('NATIVE_REQUEST.ready.json',new_request),('NATIVE_LAUNCH.ready.json',new_launch),('NATIVE_REQUEST.previous-actual.json',old_ready_raw)]:put(n,b)
for n,inv in inverses.items():put('inverses/'+n.replace('/','__')+'.json',inv)
q=dict(schema='r54.copy-phase64.original-numerical-rerun.preparation.v1',output=N,
 original_installation=row(H+'/r54-smallint-classify-comparison-controls-v1/MATERIALIZATION_REPORT.json',original_report),original_files=R['files'],
 source_index=SP['source_index'],source_preparation=row(H+'/r54-smallint-copy-phase64-source-v2/REPORT.json',SP_raw),cold=current['cold'],
 machine=dict(report=row(H+'/r54-smallint-copy-phase64-machine-readback-actual-v1/REPORT.json',M_raw),proof=M['complete_machine_proof']),
 old_ready=dict(path=H+'/r54-smallint-classify-native-binding-actual-v1/NATIVE_REQUEST.ready.json',**pin(old_ready_raw)),
 old_binding_report=dict(path=H+'/r54-smallint-classify-native-binding-actual-v1/REPORT.json',bytes=42112,sha256='1c2ec6bfaf7d3204fe7ebee064dcb12cfa54b4b8c9e0c666322ded7a8f52d25e'),
 metadata={n:dict(**pin(b),whole_utf8=b.decode())for n,b in[(
  'repository/tests/r54_smallint_classify_v1/EXPECTED_SOURCE.json',new_expected),('repository/tests/r54_smallint_classify_v1/COMPLETE_SOURCE_INPUTS.json',new_manifest)]},
 new_request=current,new_launch=launch,whole_inverses=inverses)
qr=enc(q);assert len(qr)<=1048576
put('REQUEST.json',qr)
old_runner=(W/'hardswish-original/runner.py').read_bytes();funcs=functions(old_runner)
helper_names=('pin','enc','read','put','tree','finish_watch')
reused=b'\n\n'.join(funcs[n]for n in helper_names)+b'\n'
old_binding=(D/'native_binding_runner.txt').read_bytes();bf=functions(old_binding)
audit=b'\n\n'.join(bf[n]for n in('allowed_path','audit'))+b'\n'
header=('import ast,hashlib,json,os,pathlib,resource,signal,stat,sys,time,zlib\nfrom pathlib import Path\n'
 "F=('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns');watch={}\n"
 f'REQUEST_PIN={pin(qr)!r}\nOUTPUT_ROOT={N!r}\nOUTPUT_ACTUAL={A!r}\n'
 'resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))\n'
 "def alarm(signum,frame):raise TimeoutError('complete bounded numerical source materialization')\n"
 'signal.signal(signal.SIGALRM,alarm);signal.alarm(30)\n'
 "def need(v,m):\n if not v:raise ValueError(m)\n").encode()
body=(W/'MATERIALIZE_NUMERICAL_RERUN_BODY.py').read_bytes()
controller=header+reused+audit+body
ast.parse(controller);compile(controller,'MATERIALIZE_NUMERICAL_RERUN.py','exec')
put('MATERIALIZE_NUMERICAL_RERUN.py',controller)
inverse=whole_inverse(old_runner,controller,'complete old runner inverse; old read/write/closed-tree/final-read helpers preserved, numerical execution separated from pure preparation')
inverse['reused_functions']={n:dict(**pin(funcs[n]),whole_utf8=funcs[n].decode())for n in helper_names}
put('MATERIALIZER_WHOLE_INVERSE.json',inverse)
il=dict(host='ai395',executable='/home/qq/.local/share/uv/python/cpython-3.12.16-linux-x86_64-gnu/bin/python3.12',
 args=['-I','-S','-B','-c',controller.decode()],cwd=H,env={},stdin=qr.decode(),timeout_seconds=35,memory_max_bytes=256<<20,nice=19,
 idempotency_key='r54-copy-phase64-original731-additional1068-controls-v1')
put('INSTALL_LAUNCH.json',il)
put('EXACT_92_ORIGINAL_INPUTS.json',R['files'])
put('ORIGINAL_HARDSWISH_RUNNER.py',old_runner);put('ORIGINAL_PURE_BINDING_RUNNER.py',old_binding)
proof=dict(schema='r54.copy-phase64.original-numerical-rerun.static.v1',original_input_files=92,changed_data_files=2,
 unchanged_input_files=90,original_case_population=731,original_calls=2193,added_case_population=1068,added_calls=3204,
 original_all_numerical_Python_unchanged=True,original_build_verifier_and14limits_unchanged=True,
 original_reference_endpoints_unchanged=True,original_per_frame_timeout_seconds=120,native_outer= {k:launch[k]for k in('timeout_seconds','memory_max_bytes','nice')},
 pure_materialization_resources={k:il[k]for k in('timeout_seconds','memory_max_bytes','nice')},
 source_index=SP['source_index'],machine=q['machine'],actual_native=CR['native'],prepared_request=pin(qr),controller=pin(controller),
 numerical_qualification=None,materialization_executed=False,local_full_original_native_gate_executed=False,
 whole_inverse_steps={n:len(v['steps'])for n,v in inverses.items()},whole_leaf_counts={n:len(v['complete_leaf_differences'])for n,v in inverses.items()})
put('STATIC_PREPARATION.json',proof)
print(json.dumps(dict(output=str(O),controller=pin(controller),request=pin(qr),install_launch=pin(enc(il)),native_launch=pin(new_launch),qualification=None),sort_keys=True))
