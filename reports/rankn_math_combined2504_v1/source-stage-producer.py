import ast,hashlib,importlib.util,json,os,stat,sys
from pathlib import Path
base=Path('/data/heptatorch-26f138-rankn-math-combined2504-gates-v1');base.mkdir(exist_ok=False)
old=Path('/data/heptatorch-26f138-rankn-math-retained2479-gates-v1/repository');repo=base/'repository'
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
before={}
for path in sorted(old.rglob('*')):
 assert not path.is_symlink()
 if path.is_file() and '__pycache__' not in path.parts:
  raw=path.read_bytes();name=path.relative_to(old).as_posix();mode=stat.S_IMODE(path.stat().st_mode)
  before[name]=dict(**identity(raw),mode=mode)
  dest=repo/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw);os.chmod(dest,mode)
package=repo/'tests/rankn_math_combined2504_v1';package.mkdir(parents=True,exist_ok=False)
for row in rows:
 raw=row['content'].encode();assert identity(raw)=={k:row[k] for k in ('bytes','sha256')}
 dest=package/row['path'];assert dest.parent==package;dest.write_bytes(raw)
 if dest.suffix=='.py':ast.parse(raw)
for name,pin in before.items():
 assert identity((old/name).read_bytes())==identity((repo/name).read_bytes())=={k:pin[k] for k in ('bytes','sha256')}
 assert stat.S_IMODE((old/name).stat().st_mode)==stat.S_IMODE((repo/name).stat().st_mode)==pin['mode']
inverse=json.loads((package/'successor2504-source-inverse.json').read_bytes())
for name,row in inverse['changed_files'].items():
 original=(old/'tests/rankn_math_retained2479_v1'/name).read_bytes();derived=(package/name).read_bytes()
 assert identity(original)==row['original'] and identity(derived)==row['derived'];text=original.decode()
 for edit in row['edits']:
  assert text.count(edit['before'])==edit['count'];text=text.replace(edit['before'],edit['after'])
 assert text.encode()==derived
 for edit in reversed(row['edits']):
  assert text.count(edit['after'])==edit['count'];text=text.replace(edit['after'],edit['before'])
 assert text.encode()==original
for name,pin in inverse['unchanged_files'].items():
 assert (package/name).read_bytes()==(old/'tests/rankn_math_retained2479_v1'/name).read_bytes()
 assert identity((package/name).read_bytes())==pin
assert (package/'initial_owner.py').read_bytes()==Path('/data/heptatorch-26f138-rankn-f64math2449-replay-v3/source/initial_owner.py').read_bytes()
sys.path.insert(0,str(package));import binding,population,admission,engine
fixed=population.make();pop=population.json_bytes(fixed)
assert identity(pop)==dict(bytes=1416195,sha256='71b10b3c4dde1c54c00ba2cd5ca3e5e8e73e03d9133f8ffc4b26e59a4a3060ee')
assert len(fixed['cases'])==285 and population.summary(fixed)['actual_reference_calls']==1995
inputs=binding.Inputs();binding.bind_sources(repo,inputs)
candidate=Path('/data/heptatorch-26f138-f64-autograd-retained2504-candidate01')
build,proof=binding.admit(repo,candidate/'paired-v1/report.json',candidate/'source/tools/current_runtime/f64_autograd_retained_v1',inputs)
assert proof['status']=='PASS_COMPLETE_F64_AUTOGRAD_RETAINED2504_BUILD_RECORD_RECHECK'
assert proof['counts']==dict(native_products=290,native_processes=94,coordinator_processes=4)
binding.save(base/'complete-build-preflight.json',proof);inputs.recheck()
stage=dict(status='PASS_COMPLETE2504_BUILD_AND_FULL285_SOURCE_INVERSES',original_sources=before,
 new_sources={r['path']:{k:r[k] for k in ('bytes','sha256')} for r in rows},source_inverse=inverse,
 population=population.summary(fixed),build=identity((base/'complete-build-preflight.json').read_bytes()),
 source_sha256=binding.SOURCE,native_sha256=binding.IMAGE,original_engine_comparator_and_population_unchanged=True,
 exact_initialization_owner_source_unchanged=True,native_executed=False,Torch_executed=False,
 numerical_qualification=False,full_pytorch_rewrite_complete=False,inputs=inputs.records)
binding.save(base/'source-stage.json',stage)
print(json.dumps({k:stage[k] for k in ('status','source_sha256','native_sha256','population','build')}),flush=True)
