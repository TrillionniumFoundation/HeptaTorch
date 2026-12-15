import ast,hashlib,json,pathlib,stat,sys,types
payload=json.loads(sys.stdin.read())
old=pathlib.Path('/home/qian-qi/heptatorch-1b03-generator131-current2019-src-v4')
root=pathlib.Path('/home/qian-qi/heptatorch-1b03-generator131-current2019-src-v5')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(p):
 raw=p.read_bytes();s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and len(raw)==s.st_size
 return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(s.st_mode))
lock_raw=(old/'source-lock.json').read_bytes()
assert sha(lock_raw)=='39d175c8ebd4fd50a2f730c3927c2228af475b6dc2cd066a2974296bd91cb873'
before=json.loads(lock_raw)['files']
assert len(before)==394 and {str(p.relative_to(old)):identity(p) for p in old.rglob('*') if p.is_file() and p.name!='source-lock.json'}==before
assert set(payload)=={'files','pins'} and set(payload['files'])==set(payload['pins'])=={'binding.py','derive.py','README.md'}
for name,body in payload['files'].items():
 assert len(body.encode())==payload['pins'][name]['bytes'] and sha(body.encode())==payload['pins'][name]['sha256']
 if name.endswith('.py'):ast.parse(body)
assert not root.exists()
root.mkdir()
for name,row in before.items():
 if name.startswith('qualifier2019-v1/'):continue
 source=old/name;target=root/name;target.parent.mkdir(parents=True,exist_ok=True)
 target.write_bytes(source.read_bytes());target.chmod(row['mode'])
 assert identity(target)==row
for name,body in payload['files'].items():
 target=root/'repository/tests/common2019_generator131_v1'/name
 target.write_text(body);target.chmod(0o644)
sys.path.insert(0,str(root/'repository/tests'))
from common2019_generator131_v1 import derive,binding,owners
proof=derive.restore(old/'qualifier2019-v1/parent800',root/'qualifier2019-v1')
admission_path=root/'qualifier2019-v1/admission.py'
admission=types.ModuleType('generator131_source_only_inputs');admission.__file__=str(admission_path)
exec(compile(admission_path.read_bytes(),str(admission_path),'exec'),admission.__dict__)
inputs=admission.Inputs();repository=root/'repository';candidate=root/'candidate712'
build=pathlib.Path('/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native')
current=inputs.bind(build/'runtime.hepta',binding.SOURCE)
parser,owner_proof=owners.parser(repository,candidate,build,current,inputs)
manifest_raw=inputs.bind(build/'manifest.json',binding.MANIFEST)
assert inputs.bind(build.parent/'source/manifest.json',binding.MANIFEST)==manifest_raw
runtime,units,summary=parser.check_sources(json.loads(manifest_raw),build.parent/'source',inputs.bind)
assert runtime==current and summary['functions']==2019 and len(units)==37
parent,helper=binding.source_helpers(repository,inputs)
restored,whole_inverse=helper.restore_canonical(runtime,inputs.bind)
old_runtime,old_units,_,_=parent.current_source(repository,inputs)
assert restored==old_runtime
old712,inverse712=parent.parent_source_files(repository,inputs)
for name,raw in old712.items():assert inputs.bind(candidate/name,sha(raw))==raw
roots=json.loads(inputs.bind(repository/'tests/current_runtime_generator_binding.json'))['generator_functions']
assert len(roots)==len(set(roots))==11
cur,cur_edges=binding.generator_closure(units,roots)
prev,prev_edges=binding.generator_closure(old_units,roots)
assert cur==prev and cur_edges==prev_edges
assert next(raw for e,raw,_ in units if e['name']=='rng03')==next(raw for e,raw,_ in old_units if e['name']=='rng03')
a=types.SimpleNamespace(repository=repository,stack_build=pathlib.Path('/data/heptatorch-1b03-generator131-toolchain-v1/abi32-cold-a-v1'),tool_build=root/'abi32-pair',expected_tool_build_sha256='265f528c6d3aee910817565097887aaedd036ac5a44f5add84581e47cd170d80')
path_before=list(sys.path)
pair,_=binding.bind_tools(a,inputs)
assert sys.path==path_before
pair_second,_=binding.bind_tools(a,inputs)
assert pair_second==pair and sys.path==path_before
assert all(inputs.unchanged().values())

actual={str(p.relative_to(root)):identity(p) for p in root.rglob('*') if p.is_file()}
assert set(actual)==set(before) and len(actual)==394
changed=sorted(p for p in before if actual[p]!=before[p])
assert changed==['qualifier2019-v1/admission.py','qualifier2019-v1/current2019-profile-inverse.json','qualifier2019-v1/package-manifest.json','repository/tests/common2019_generator131_v1/README.md','repository/tests/common2019_generator131_v1/binding.py','repository/tests/common2019_generator131_v1/derive.py']
for p in root.rglob('*.py'):ast.parse(p.read_bytes())
assert {str(p.relative_to(old)):identity(p) for p in old.rglob('*') if p.is_file() and p.name!='source-lock.json'}==before
manifest=dict(schema='heptatorch.common2019.generator131.executed-source-stage.v1',files=actual,parent_source_lock_sha256=sha(lock_raw),changed_files=changed,added_files=[],prior_failed_native_job='1a27a0c9c6c-10ced-1d95e',prior_job_requalified=False)
(root/'source-lock.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
report=dict(status='PASS_CURRENT2019_WHOLE_SOURCE_ORIGINAL_CG_CLOSURE_OWNER_INVERSE_AND_ABI_TOOL_PAIR',files=len(actual),added_files=[],changed_files=changed,source_lock=identity(root/'source-lock.json'),qualifier_manifest_sha256=proof['manifest_sha256'],source_summary=summary,owner_support_proof=owner_proof,generator_roots=roots,unchanged_generator_closure={n:sha(cur[n]) for n in sorted(cur)},unchanged_generator_module_resolved_edges=cur_edges,whole_source_inverse=whole_inverse,old_source_unchanged=True,native_executed=False,Torch_executed=False,all_input_files=len(inputs.rows),full_current_cold_ancestry_executed=False,complete_import_search_path_equal_after_each_of_two_actual_tool_replays=True,original_strict_worker_byte_unchanged=True)
receipt=root.parent/'heptatorch-1b03-generator131-source-v5-stage.json'
receipt.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ('status','files','changed_files','source_lock','qualifier_manifest_sha256','old_source_unchanged','native_executed','Torch_executed','all_input_files','full_current_cold_ancestry_executed','complete_import_search_path_equal_after_each_of_two_actual_tool_replays','original_strict_worker_byte_unchanged')},sort_keys=True))
