import hashlib,json,os,resource,signal,time,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(60,60))
resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
signal.alarm(90)
ROOT=Path('/workspace/heptatorch-source32-ci-v2/owner147-bridge')
INPUT=Path('/tmp/heptatorch-source32-ci-recovery-v2')
OUTPUT=Path('/dev/shm/heptatorch-source32-getter-v1/complete-v1')
assert not OUTPUT.exists()
OUTPUT.mkdir(parents=True)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def stamp(p):
 s=p.stat();return dict(device=s.st_dev,inode=s.st_ino,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
paths=dict(
 controller=ROOT/'CURRENT_GETTER147_CONTRACT.py',
 original_contract=ROOT/'original/CURRENT_GETTER_CONTRACT.py',
 model=ROOT/'original/GETTER_SEMANTICS.original.py',
 spec=ROOT/'original/GETTER_PATCH_SPEC.original.json',
 vm=ROOT/'original/GETTER_VM.original.py',
 baseline=INPUT/'original-owner-inputs-v2/OWNER_BASELINE.original.hepta',
 previous_physical=INPUT/'original-owner-inputs-v2/OLD_PHYSICAL_1cf8.hepta',
 previous_semantic=INPUT/'original-owner-inputs-v2/OLD_SEMANTIC_d696.hepta',
 current_physical=Path('/workspace/heptatorch-r56-baseline/runtime/current110/source/runtime.hepta'),
 current_semantic=INPUT/'semantic147-actual-v2/CURRENT_SEMANTIC_VIEW.hepta',
 source_relation=INPUT/'semantic147-actual-v2/COMPLETE_SOURCE_RELATION.json')
if not paths['current_physical'].is_file():
 a=list(Path('/workspace/heptatorch-r56-baseline/runtime/current110').rglob('runtime.hepta'));assert len(a)==1;paths['current_physical']=a[0]
raws={};before={};reads=[]
for k,p in paths.items():
 before[k]=stamp(p);raws[k]=p.read_bytes();assert stamp(p)==before[k]
 reads.append(dict(role=k,path=str(p),**pin(raws[k]),version=before[k]))
M=types.ModuleType('current147_getter');exec(compile(raws['controller'],str(paths['controller']),'exec'),M.__dict__)
old=M.ci_complete_definitions(raws['baseline']);prior=M.ci_complete_definitions(raws['previous_semantic']);current=M.ci_complete_definitions(raws['current_semantic'])
bridge=dict(previous_current_definitions=prior,previous_physical_raw=raws['previous_physical'],previous_semantic_raw=raws['previous_semantic'],current_source_relation_raw=raws['source_relation'],original_contract_raw=raws['original_contract'])
cpu=time.process_time();wall=time.monotonic()
binding=M.derive_binding_current147(old,current,raws['current_physical'],raws['current_semantic'],raws['model'],raws['spec'],raws['vm'],bridge)
Original=M.module('original_getter_model',raws['model']);original=Original.verify(raws['spec'].decode(),raws['vm'].decode())
proof=M.verify_current147(binding,raws['vm'],original)
elapsed=time.monotonic()-wall;used=time.process_time()-cpu
data=enc(proof);compressed=zlib.compress(data,9)
for name,b in [('COMPLETE_GETTER147_RELATION.json',data),('COMPLETE_GETTER147_RELATION.json.zlib',compressed)]:
 with(OUTPUT/name).open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert(OUTPUT/name).read_bytes()==b
for k,p in paths.items():
 b=p.read_bytes();assert b==raws[k]and stamp(p)==before[k]
 reads.append(dict(role=k,path=str(p),**pin(b),version=stamp(p)))
report=dict(schema='heptatorch.current110.getter147.complete-actual-local-check.v1',status='PASS_ORIGINAL_GETTER_AND_CURRENT_COPY54_BOUNDED_RELATION_ONLY',
 cpu_seconds=used,wall_seconds=elapsed,resources=dict(cpu_seconds=60,alarm_seconds=90,address_space_bytes=2147483648),
 complete_original_states=len(proof['previous_complete_relation']['original_complete_result']['states']),original_mutations=3,
 previous_states=4640,current_states=len(proof['current_complete_result']['states']),current_mutations=3,
 original_helper_rejections=len(proof['previous_complete_relation']['current_helper_contract_controls']['negative_controls']),
 original_helper_states=proof['previous_complete_relation']['current_helper_contract_controls']['normal_state_count'],
 original_helper_failure_prefixes=proof['previous_complete_relation']['current_helper_contract_controls']['failure_prefix_count'],
 complete_fallback_trace_changes=len(proof['complete_fallback_trace_relation']['complete_trace_changes']),
 copy54_states=len(proof['complete_copy54_bounded_controls']['states']),copy54_counts=proof['complete_copy54_bounded_controls']['counts'],
 copy54_rejections=len(proof['complete_copy54_bounded_controls']['negative_controls']),
 checked_intrinsic_cases=len(proof['complete_checked_intrinsic_controls']['checked_arithmetic']),
 typed_bool_cases=len(proof['complete_checked_intrinsic_controls']['typed_boolean_literals']),
 current_intrinsic_rejections=len(proof['complete_checked_intrinsic_controls']['negative_controls']),
 all_inputs=reads,stable_before_after=True,proof=dict(decoded=pin(data),compressed=pin(compressed)),
 original_matrix_and_model_comparison_predicates_preserved=True,whole_getter_readonly_claimed=False,
 explicit_descriptor_contract_cuts_not_valid_heap_qualification=True,
 full_SOURCE_admission=None,original32_admission=None,native_admission=None)
with(OUTPUT/'REPORT.json').open('xb')as f:f.write(enc(report));f.flush();os.fsync(f.fileno())
print(json.dumps({k:v for k,v in report.items()if k!='all_inputs'},sort_keys=True))
