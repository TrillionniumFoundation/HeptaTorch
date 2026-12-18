import ast,gzip,hashlib,importlib.util,json,pathlib,sys
root=pathlib.Path(__file__).resolve().parent
repo=root/'repository';pkg=repo/'tools/current_runtime/f64_factory3485_original35_materializer_v1'
reports=repo/'reports/f64_factory3485_original35_materializer_v1';reports.mkdir(parents=True,exist_ok=False)
actual=pathlib.Path('/dev/shm/heptatorch-original35-materializer-source-controls-c10d-v2/execution')
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,raw):
 q=reports/name;q.parent.mkdir(parents=True,exist_ok=True)
 with q.open('xb')as f:f.write(raw)
 assert q.read_bytes()==raw
 return {'path':str(q.relative_to(repo)),'bytes':len(raw),'sha256':sha(raw)}
streams=[]
def copy_tree(src,dest):
 for p in sorted(src.rglob('*')):
  if p.is_file():
   rel=p.relative_to(src)
   if p.suffix=='.gz':
    data=p.read_bytes();pieces=[]
    for i,at in enumerate(range(0,len(data),196608)):
     pieces.append(put(str(pathlib.Path(dest)/(str(rel)+f'.part{i:03d}')),data[at:at+196608]))
    error=None;digest=hashlib.sha256();count=0
    try:
     with gzip.open(p,'rb')as f:
      while block:=f.read(1024*1024):digest.update(block);count+=len(block)
    except (EOFError,OSError)as exc:error={'class':type(exc).__name__,'message':str(exc)}
    row={'original_relative':str(rel),'original_bytes':len(data),'original_sha256':sha(data),'parts':pieces,
     'gzip_complete_crc_and_eof':error is None,'expanded_bytes_read':count,'expanded_sha256_read':digest.hexdigest(),
     'gzip_error':error,'original_error_status_modified':False}
    put(str(pathlib.Path(dest)/(str(rel)+'.join.json')),enc(row));streams.append(row)
   else:put(str(pathlib.Path(dest)/rel),p.read_bytes())
copy_tree(actual,'actual-v2')
copy_tree(root/'control-run-v1','failed-monolithic-v1')
copy_tree(root/'source-entry-v1','early-source-only-v1')
copy_tree(root/'source-entry-v2','early-source-only-v2')
put('producers/run-controls-separated.py',(root/'run-controls-separated.py').read_bytes())
put('producers/pack-evidence.py',pathlib.Path(__file__).read_bytes())
put('fixed-original-source-custody.json',(root/'basis-custody.json').read_bytes())
put('additional-fixed-source-custody.json',(root/'additional-custody.json').read_bytes())
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
derive=load(pkg/'derive.py','_materializer_publication_deriver')
old=(root/'control-run-v1/executed-sources/repository/tests/f64_factory3485_original35_materializer_v1/controls.py').read_bytes()
new=(repo/'tests/f64_factory3485_original35_materializer_v1/controls.py').read_bytes()
emitted,inverse=derive.adapt(old,[('the same generated route check runs in a separate sequential Python process',derive.function(old,'main'),derive.function(new,'main'))])
assert emitted==new
replay=(repo/'tests/f64_factory3485_original35_materializer_v1/replay_generated.py').read_bytes()
start=b'    route = generated.prove_routes(source, canonical, "asstrided16")\n';end=b'    route_file = '
i=old.index(start);j=old.index(end,i);statement=old[i:j];assert statement in replay
for name in ('need','sha','load','snapshot','encoded','write_gzip'):assert derive.function(old,name)==derive.function(new,name)
put('phase-separation-whole-inverse.json',enc(dict(inverse,
 original_monolithic_terminal_returncode=-9,original_failure_preserved=True,
 unchanged_complete_relocated_generated_route_statement={'bytes':len(statement),'sha256':sha(statement),'text':statement.decode()},
 unchanged_complete_common_helpers=['need','sha','load','snapshot','encoded','write_gzip'],
 combined_timeout_seconds_before=300,combined_timeout_seconds_after=300,
 predicates_removed=False,source_runs_moved_to_sequential_processes=True)))
generated,proof=derive.derive_prepare_execution((pkg/'basis/prepare_execution.py').read_bytes())
assert generated==(pkg/'prepare_execution.py').read_bytes()==(actual/'phase-one/prepare_execution.py').read_bytes()
assert proof==json.loads((actual/'phase-one/prepare-whole-inverse.json').read_bytes())
final=json.loads((actual/'report.json').read_bytes());assert final['status']=='PASS_MATERIALIZER_SOURCE_BRIDGE_AND_REFUSAL_CONTROLS_ONLY'
sources={}
for base in [pkg,repo/'tests/f64_factory3485_original35_materializer_v1']:
 for p in sorted(base.rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts:
   b=p.read_bytes();sources[str(p.relative_to(repo))]={'bytes':len(b),'sha256':sha(b),'git_blob':hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest()}
qualification=dict(schema='heptatorch.final3485.original35-materializer-source-qualification.v1',
 status=final['status'],source_sha256='8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f',
 canonical_source_sha256='aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c',
 original_reference='0eed51343a919fdf15775ef25a3b4135dfda0519',complete_command_domain_reference='baf5db5236ec0e9ab310a4973192bed6819ee522',
 source_files=sources,actual_twelve_domain_runs=2,rejected_controls=23,
 prepare_whole_inverse_edits=12,command_whole_inverse_edits=5,total_seconds=final['total_seconds'],combined_timeout_seconds=300,
 native_executed=False,Torch_executed=False,compiler_executed=False,actual_cold_profile_admitted=False,
 original206_materialized=False,original221_inputs_materialized=False,original33_source_gates_passed=False,
 original35_groups=35,original35_cases=16365,f64_cases=1124,f64_sessions=1175,full_original35_qualified=False,
 synthetic_profile_used_as_admission=False,original_numeric_Owner_timeout_and_reference_predicates_modified=False,
 historical_failure_returncode=-9,historical_failure_reclassified=False,complete_gzip_streams=streams,
 dependencies=['tools/current_runtime/f64_factory3485_final_command_domain_v1/command_domain.py',
 'tools/current_runtime/f64_factory3485_final_profile_v1/profile.py (real implementation not yet qualified)',
 'tools/current_runtime/f64_factory3485_parameter_policy_v1/source_policy.py (separate125/127 task; not substituted)'],
 pending=['real cold profile and its whole backend qualification recipe','complete206/221 materializer execution',
 'separate constructor/FE/audit/37-obligation gates and all33 original source gates','full35/16365 and F64 1124/1175 native/reference prerequisites'])
put('qualification.json',enc(qualification))
rows=[]
for base in [pkg,repo/'tests/f64_factory3485_original35_materializer_v1',reports]:
 for p in sorted(base.rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts:
   b=p.read_bytes();rows.append({'path':str(p.relative_to(repo)),'physical_path':str(p),'bytes':len(b),'sha256':sha(b),'git_sha':hashlib.sha1(b'blob '+str(len(b)).encode()+bytes([0])+b).hexdigest(),'mode':'100644'})
(root/'publication-manifest.json').write_bytes(enc({'repository':'TrillionniumFoundation/HeptaTorch','scope':'new materializer namespace only','files':rows}))
print(json.dumps({'files':len(rows),'bytes':sum(x['bytes']for x in rows),'qualification_sha256':sha((reports/'qualification.json').read_bytes())},sort_keys=True))
