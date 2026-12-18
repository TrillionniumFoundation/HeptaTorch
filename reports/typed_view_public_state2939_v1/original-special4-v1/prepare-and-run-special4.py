#!/usr/bin/env python3
"""Execute the complete original special4 observer on the fixed new2939 image."""
import ast,hashlib,importlib.util,json,shutil,sys
from pathlib import Path
BASE=Path('/tmp/heptatorch-typed-view-public2939-cold-c10d-v3')
ROOT=Path('/tmp/heptatorch-public2939-special4-c10d-v1')
BUILD=BASE/'cold-v1';TESTS=ROOT/'source'
BINDING=BASE/'repository/tests/typed_view_public_state2939_v1/binding.py'
BUILDER=BASE/'repository/tools/current_runtime/typed_view_public_state2937_v1/build.py'
FIXTURE=Path('/tmp/heptatorch-readonly2929-special4-c10d-v1/repository/tests/typed_leaf_general_rank_special4_v1/fixture/special4.py')
REFERENCE=Path('/tmp/heptatorch-readonly2929-special4-c10d-v1/actual-reference-v1/actual/report.json')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(p):
 p=Path(p)
 with p.open('rb')as f:return dict(bytes=p.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def save(p,v):
 with p.open('x')as f:json.dump(v,f,indent=2,sort_keys=True,allow_nan=False);f.write('\n')
def load(p,name,digest):
 need(pin(p)['sha256']==digest,'whole fixed module '+name);spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 need(pin(p)['sha256']==digest,'entire imported module unchanged');return m
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'-I -S -B')
need(shutil.disk_usage(ROOT.parent).free>=20*(1<<30),'original20GiB desktop floor')
raw=sys.stdin.buffer.read();need(hashlib.sha256(raw).hexdigest()=='aea57c20b09f748891adf20d19c47356ffa349def8f7907b4ecc0cd1ac0f9996','whole exact three-source launch payload')
files=json.loads(raw);need(set(files)=={'run-special4.py','basis-run-special4-2937.py','special4-source-inverse.json'},'only explicit isolated three test files')
ROOT.mkdir(exist_ok=False);TESTS.mkdir()
for name,row in files.items():
 b=row['text'].encode('ascii');need(dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())=={k:row[k]for k in ['bytes','sha256']},'entire exact source')
 if name.endswith('.py'):ast.parse(b,filename=name)
 (TESTS/name).write_bytes(b)
proof=json.loads((TESTS/'special4-source-inverse.json').read_bytes());source=(TESTS/'run-special4.py').read_bytes();inverse=source
for edit in reversed(proof['edits']):
 before,after=edit['before'].encode(),edit['after'].encode();need(inverse.count(after)==edit['count'],'exact inverse selector count');inverse=inverse.replace(after,before)
need(inverse==(TESTS/'basis-run-special4-2937.py').read_bytes()and hashlib.sha256(inverse).hexdigest()=='70240513c5b275e22eaef7efa4807fb1af2af6b7337be1f14d5deaf08ae335f2','entire original2937 supervisor retained')
need(pin(FIXTURE)==dict(bytes=25949,sha256='b4fade1b61e3ac8b90686880fcaf28d05978ee1a4259a1fc3b02e34c9d999562'),'complete original four-case fixture')
need(pin(REFERENCE)==dict(bytes=119419,sha256='5f7e07c1bb9aeba9f47f224b43ad94eb7761aa1d5d603a5cb5476afb91489dfa'),'exact original fixed Torch reference')
binder=load(BINDING,'actual2939_complete_original_binder','5c6726acf0d4be472c86ac06f08357dad34b26dfd6a6984908cf4a9b0e688b90')
builder=load(BUILDER,'actual2939_original_process_capture','f2ca4dfdae58c87e384a79589c6cf888231915ed275687b965938fa90e670b65')
before=binder.bind(BUILD/'build.json',BUILD/'native/heptatorch');save(ROOT/'initial-complete-binding.json',before)
need(before['functions']==2939 and before['objects']==55 and before['native_processes']==56 and before['complete_outer_build']==dict(inputs=21,processes=3,all_three_outer_processes_read_completely=True),'all55 objects and all21 actual outer inputs')
need(before['source_sha256']=='74764611917fe95fc1edb7b30a5724e7689686449aca4e52507b36e97b421f44'and before['native_sha256']=='736f11b233c93b9f93bb69a897945661a581bc5fbda7a3fa5e91ced80b3c4b2b','actual fixed2939 image')
paths=[Path(__file__).resolve(),BINDING,BUILDER,FIXTURE,REFERENCE,*sorted(TESTS.iterdir())];inputs={str(p):pin(p)for p in paths};save(ROOT/'inputs-before.json',inputs)
print(json.dumps(dict(stage='initial-full-binding',status=before['status'],functions=before['functions'],objects=before['objects'],source_sha256=before['source_sha256'],native_sha256=before['native_sha256'])),flush=True)
terminal=None
try:
 terminal=builder.run([sys.executable,'-I','-S','-B',str(TESTS/'run-special4.py'),'--build',str(BUILD),'--fixture',str(FIXTURE),'--reference',str(REFERENCE),'--binding',str(BINDING),'--output',str(ROOT/'actual-native-v1')],ROOT/'special4-supervisor-process',1200)
finally:
 after=binder.bind(BUILD/'build.json',BUILD/'native/heptatorch');save(ROOT/'final-complete-binding.json',after);need(after==before,'entire unchanged original cold before and after')
 observed={str(p):pin(p)for p in paths};save(ROOT/'inputs-after.json',observed);need(observed==inputs,'whole exact sources and original reference unchanged')
q=json.loads((ROOT/'actual-native-v1/qualification.json').read_bytes())
need(q['status']=='PASS_ACTUAL2939_GENERAL_RANK_SPECIAL4_COMPLETE_NATIVE_PREDICATES'and q['cases']==4 and q['backward_calls']==12 and q['frames']==168 and q['owner_observations']==636 and q['complete_build_binding_before_after_identical'],'all four original complete native sessions')
report=dict(status='PASS_ACTUAL2939_ORIGINAL_SPECIAL4_COMPLETE_NATIVE_GATE',qualification=q,complete_supervisor_terminal=terminal,original_fixture=pin(FIXTURE),original_reference=pin(REFERENCE),source=before['source_sha256'],native=before['native_sha256'],whole_original2937_supervisor_inverse=True,original2934_and2929_failures_retained=True,prior_numeric_qualification_transferred=False,new_Torch_reference_executed=False)
save(ROOT/'complete-result.json',report);print(json.dumps({k:q[k]for k in ['status','cases','backward_calls','frames','owner_observations','unique_owner_files']}),flush=True)
