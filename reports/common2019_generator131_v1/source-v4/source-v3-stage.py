import ast,hashlib,json,pathlib,stat,sys,types
payload=json.loads(sys.stdin.read())
old=pathlib.Path('/home/qian-qi/heptatorch-1b03-generator131-current2019-src-v2')
root=pathlib.Path('/home/qian-qi/heptatorch-1b03-generator131-current2019-src-v3')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(p):
 raw=p.read_bytes();s=p.lstat()
 assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and len(raw)==s.st_size
 return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(s.st_mode))
lock_raw=(old/'source-lock.json').read_bytes()
assert sha(lock_raw)=='d4843517903e7958d2497359c17c0066f934c467bc929fe186fc334af05030b2'
before=json.loads(lock_raw)['files']
assert len(before)==390 and {str(p.relative_to(old)):identity(p) for p in old.rglob('*') if p.is_file() and p.name!='source-lock.json'}==before
assert sha(payload['original_owner_scope.py'].encode())=='0b3ebc02c724d14ba4cb1876e050617c5d16b030111e4eb544a71bb0afa7048d'
assert sha(payload['command_routes.py'].encode())=='75cffaf9d44a16b22e582a5141d74d86f995f5c4dd3d48cc77d3298bb5d834f9'
owner_pin=sha(payload['owners.py'].encode())
assert payload['binding.py'].count('__FROZEN_OWNER_READER_SHA256__')==1
payload['binding.py']=payload['binding.py'].replace('__FROZEN_OWNER_READER_SHA256__',owner_pin)
binding_pin=sha(payload['binding.py'].encode())
assert payload['derive.py'].count('f4dd11f7f63284aaa60745781182c91a25a43dc18589df6df5caa6cd1c77a227')==1
payload['derive.py']=payload['derive.py'].replace('f4dd11f7f63284aaa60745781182c91a25a43dc18589df6df5caa6cd1c77a227',binding_pin)
assert not root.exists()
root.mkdir()
for name,row in before.items():
 if name.startswith('qualifier2019-v1/'):continue
 source=old/name;target=root/name;target.parent.mkdir(parents=True,exist_ok=True)
 target.write_bytes(source.read_bytes());target.chmod(row['mode'])
 assert identity(target)==row
for name,text in payload.items():
 relative='repository/tests/common2019_generator131_v1/'+name
 if name=='command_routes.py':relative='repository/tools/current_runtime/canonical933_admission/command_routes.py'
 target=root/relative;target.parent.mkdir(parents=True,exist_ok=True)
 if name.endswith('.py'):ast.parse(text)
 target.write_text(text);target.chmod(0o644)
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
cur,prev=binding.merged_units(units),binding.merged_units(old_units)
roots=json.loads(inputs.bind(repository/'tests/current_runtime_generator_binding.json'))['generator_functions']
assert len(roots)==len(set(roots))==11
closure=set();old_closure=set()
for name in roots:
 closure |= helper.closure(cur,name)
 old_closure |= helper.closure(prev,name)
assert closure==old_closure and all(cur[n]==prev[n] for n in closure)
assert next(raw for e,raw,_ in units if e['name']=='rng03')==next(raw for e,raw,_ in old_units if e['name']=='rng03')
a=types.SimpleNamespace(repository=repository,stack_build=pathlib.Path('/data/heptatorch-1b03-generator131-toolchain-v1/abi32-cold-a-v1'),tool_build=root/'abi32-pair',expected_tool_build_sha256='265f528c6d3aee910817565097887aaedd036ac5a44f5add84581e47cd170d80')
pair,_=binding.bind_tools(a,inputs)
assert all(inputs.unchanged().values())
actual={str(p.relative_to(root)):identity(p) for p in root.rglob('*') if p.is_file()}
added=sorted(set(actual)-set(before))
changed=sorted(p for p in before if actual[p]!=before[p])
assert added==['repository/tests/common2019_generator131_v1/original_owner_scope.py','repository/tests/common2019_generator131_v1/owners.py','repository/tools/current_runtime/canonical933_admission/command_routes.py']
assert changed==['qualifier2019-v1/admission.py','qualifier2019-v1/current2019-profile-inverse.json','qualifier2019-v1/package-manifest.json','repository/tests/common2019_generator131_v1/README.md','repository/tests/common2019_generator131_v1/binding.py','repository/tests/common2019_generator131_v1/derive.py']
assert len(actual)==393
for p in root.rglob('*.py'):ast.parse(p.read_bytes())
assert {str(p.relative_to(old)):identity(p) for p in old.rglob('*') if p.is_file() and p.name!='source-lock.json'}==before
manifest=dict(schema='heptatorch.common2019.generator131.executed-source-stage.v1',files=actual,parent_source_lock_sha256=sha(lock_raw),changed_files=changed,added_files=added)
(root/'source-lock.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
report=dict(status='PASS_CURRENT2019_WHOLE_SOURCE_ORIGINAL_CG_CLOSURE_OWNER_INVERSE_AND_ABI_TOOL_PAIR',files=len(actual),added_files=added,changed_files=changed,source_lock=identity(root/'source-lock.json'),qualifier_manifest_sha256=proof['manifest_sha256'],source_summary=summary,owner_support_proof=owner_proof,generator_roots=roots,unchanged_generator_closure={n:sha(cur[n]) for n in sorted(closure)},whole_source_inverse=whole_inverse,old_source_unchanged=True,native_executed=False,Torch_executed=False,all_input_files=len(inputs.rows),full_current_cold_ancestry_executed=False)
receipt=root.parent/'heptatorch-1b03-generator131-source-v3-stage.json'
receipt.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:report[k] for k in ('status','files','added_files','changed_files','source_lock','qualifier_manifest_sha256','old_source_unchanged','native_executed','Torch_executed','all_input_files','full_current_cold_ancestry_executed')},sort_keys=True))
