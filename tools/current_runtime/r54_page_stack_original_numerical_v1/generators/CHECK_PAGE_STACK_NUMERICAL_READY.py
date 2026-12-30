"""Independent local full-file/inverse/entry/resource checks for the real endpoint."""
import ast,hashlib,json
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8/numeric-recovery-v2')
P=Path('/tmp/heptatorch-page-stack-original-numerical-prepared-v1')
B=Path('/tmp/heptatorch-copy-phase64-original-numerical-prepared-v2')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def need(v,m):
 if not v:raise AssertionError(m)
def replay(raw):
 v=json.loads(raw);old=v['before']['whole_utf8'].encode();new=v['after']['whole_utf8'].encode();work=old
 assert pin(old)=={k:v['before'][k]for k in('bytes','sha256')}and pin(new)=={k:v['after'][k]for k in('bytes','sha256')}
 for row in v['steps']:
  a,b=row['removed'].encode(),row['inserted'].encode();at=row['offset'];assert pin(work)==row['before']and work[at:at+len(a)]==a;work=work[:at]+b+work[at+len(a):];assert pin(work)==row['after']
 assert work==new
 for row in reversed(v['steps']):
  a,b=row['removed'].encode(),row['inserted'].encode();at=row['offset'];assert pin(work)==row['after']and work[at:at+len(b)]==b;work=work[:at]+a+work[at+len(b):];assert pin(work)==row['before']
 assert work==old
 return dict(before=pin(old),after=pin(new),steps=len(v['steps']),whole_forward=True,whole_inverse=True)
qraw=(P/'REQUEST.json').read_bytes();q=json.loads(qraw);old=json.loads((B/'REQUEST.json').read_bytes());launch=json.loads((P/'INSTALL_LAUNCH.json').read_bytes());native=json.loads((P/'NATIVE_LAUNCH.ready.json').read_bytes());request=json.loads((P/'NATIVE_REQUEST.ready.json').read_bytes());controller=(P/'MATERIALIZE_NUMERICAL_RERUN.py').read_bytes()
assert launch['stdin'].encode()==qraw and launch['args']==['-I','-S','-B','-c',controller.decode()]
assert launch['timeout_seconds']==35 and launch['memory_max_bytes']==256<<20 and launch['nice']==19 and 'cpu_quota_percent'not in launch
assert native['timeout_seconds']==1200 and native['memory_max_bytes']==4<<30 and native['nice']==19 and native['env']=={} and native['stdin']==''and 'cpu_quota_percent'not in native
assert native==q['new_launch']and request==q['new_request']and request['cold']==q['cold']
assert request['legacy_reference']==old['new_request']['legacy_reference']and request['added_reference']==old['new_request']['added_reference']
assert q['metadata']['repository/tests/r54_smallint_classify_v1/native_compare.py']==old['metadata']['repository/tests/r54_smallint_classify_v1/native_compare.py']
assert q['extra_files']['repository/tests/r54_smallint_classify_v1/REFERENCE_PROVENANCE.py']==old['extra_files']['repository/tests/r54_smallint_classify_v1/REFERENCE_PROVENANCE.py']
assert(q['cold']['native']['bytes'],q['cold']['native']['sha256'])==(16773120,'da4398c12638f56a623281585abf013936be246b71ede9f756c9043ccace264d')
machine=json.loads((P/'ACTUAL_MACHINE_REPORT.json').read_bytes());assert pin((P/'ACTUAL_MACHINE_REPORT.json').read_bytes())=={k:q['machine']['report'][k]for k in('bytes','sha256')}
assert machine['status']=='PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY'and machine['units_decoded']==64 and machine['source_index']==q['source_index']and machine['native']==q['cold']['native']and machine['original65']==q['cold']['build_report']
assert machine['complete_machine_proof']==q['machine']['proof']and machine['whole_stack_longest_path_recomputed']is True
mapping=json.loads((P/'LOCAL_MAPPING_CHECKS.json').read_bytes());assert len(mapping['negative_controls'])==14 and mapping['all70_actual_metadata_positive']is True
manifest=json.loads((P/'COMPLETE_SOURCE_INPUTS.json').read_bytes());local=json.loads((W/'native-original/ORIGINAL_LOCAL_MAP.json').read_bytes());before={n:Path(p).read_bytes()for n,p in local.items()};assert len(before)==92
for n,b in before.items():assert pin(b)=={k:q['original_files'][n][k]for k in('bytes','sha256')}
after=dict(before)
for name,row in {**q['metadata'],**q['extra_files']}.items():
 b=row['whole_utf8'].encode();assert pin(b)=={k:row[k]for k in('bytes','sha256')};after[name]=b
assert len(after)==94 and len(q['metadata'])==4 and len(q['extra_files'])==2
assert{n for n in before if before[n]!=after[n]}==set(q['metadata'])
assert manifest['files']=={n.removeprefix('repository/'):pin(b)for n,b in after.items()if n.startswith('repository/')and not n.endswith('/COMPLETE_SOURCE_INPUTS.json')}
original66=json.loads(after['repository/tests/r54_smallint_classify_v1/ORIGINAL_INPUTS.json']);assert len(original66)==66
for name,wanted in original66.items():assert pin(after['repository/'+name])==wanted
ast_rows={}
for name,b in after.items():
 if name.endswith('.py'):ast.parse(b,filename=name);compile(b,name,'exec');ast_rows[name]=pin(b)
assert len(ast_rows)==75
names=['MATERIALIZER_BODY_WHOLE_INVERSE.json','MATERIALIZER_WHOLE_INVERSE.json','REQUEST_WHOLE_INVERSE.json','INSTALL_LAUNCH_WHOLE_INVERSE.json','PREVIOUS_NATIVE_REQUEST_WHOLE_INVERSE.json','PREVIOUS_NATIVE_LAUNCH_WHOLE_INVERSE.json','CURRENT_BUILD_WHOLE_INVERSE.json']
inverses={n:replay((P/n).read_bytes())for n in names}
for name,path in sorted((p.name,p)for p in(P/'inverses').iterdir()):inverses['inverses/'+name]=replay(path.read_bytes())
assert len(inverses)==15
old_controller=(B/'MATERIALIZE_NUMERICAL_RERUN.py').read_bytes()
def funcs(raw):
 text=raw.decode();return{n.name:ast.get_source_segment(text,n).encode()for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
assert funcs(controller)==funcs(old_controller)
assert b'resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20))'in controller
assert b'signal.signal(signal.SIGALRM,alarm);signal.alarm(30)'in controller
report=dict(schema='r54.page-stack.numerical-ready.local-independent-checks.v1',status='PASS_EXACT_READY_DATA_AND_COMPLETE_ORIGINAL_POPULATIONS_ONLY',original_inputs=92,current_inputs=94,all94_source_pins_verified=True,all66_original_inputs_unchanged=True,original_numerical_main_full_file_unchanged=True,reference_provenance_full_file_unchanged=True,reference_actual_endpoints_identical=True,complete_AST_and_compile=ast_rows,all_original_preparation_helpers_unchanged={n:pin(b)for n,b in funcs(controller).items()},whole_inverses=inverses,actual_machine_report=pin((P/'ACTUAL_MACHINE_REPORT.json').read_bytes()),actual_machine_full64=True,new_native=q['cold']['native'],source_index=q['source_index'],original_cases=731,original_calls=2193,additional_cases=1068,additional_calls=3204,original24MiB_and120second_per_frame_predicates_unchanged=True,local_full_remote_build_not_executed=True,whole_remote53_pending_actual_preparation=True,H_execution=None,native_execution=None,numerical_qualification=None)
raw=enc(report);(P/'LOCAL_READY_CHECKS.json').write_bytes(raw);print(json.dumps(dict(status=report['status'],files=94,original_inputs=66,complete_AST=75,whole_inverse_chains=len(inverses),report=pin(raw)),sort_keys=True))
