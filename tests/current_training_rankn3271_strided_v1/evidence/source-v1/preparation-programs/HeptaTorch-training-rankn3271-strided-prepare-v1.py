from pathlib import Path
import hashlib,json,os,stat

OLD=Path('/tmp/HeptaTorch-current-training-union-gate-source-v1/repository')
SHARED=Path('/tmp/HeptaTorch-training-rankn3271-shared-source-v1/repository')
ROOT=Path('/tmp/HeptaTorch-current-training-rankn3271-strided-source-v1')
REPO=ROOT/'repository'
PREVIOUS='tests/current_training_union_strided_v1'
NAMESPACE='tests/current_training_rankn3271_strided_v1'
CURRENT='tests/training_rankn3271_shared_v1'

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 p=Path(path);a=p.lstat();assert stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1
 raw=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_size','st_mtime_ns','st_ctime_ns','st_mode'))
 return raw
def put(path,raw):
 p=REPO/path;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(raw)
 p.chmod(0o644);assert read(p)==raw
def j(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

ROOT.mkdir(exist_ok=False);REPO.mkdir()
old_lock=json.loads(read(OLD/PREVIOUS/'source-lock.json'))
shared_lock=json.loads(read(SHARED/CURRENT/'source-lock.json'))
source_rows={}
def old_source(name,want,root):
 raw=read(root/name);assert pin(raw)==want,(name,pin(raw),want)
 if name in source_rows:assert source_rows[name]['identity']==want
 else:source_rows[name]=dict(origin=str(root/name),identity=want);put(name,raw)
for name,want in old_lock['frozen_sources'].items():old_source(name,want,OLD)
for name in old_lock['own_sources']:old_source(PREVIOUS+'/'+name,pin(read(OLD/PREVIOUS/name)),OLD)
for name,want in shared_lock['original_sources'].items():old_source(name,want,SHARED)
for name,want in shared_lock['admission_sources'].items():old_source(name,want,SHARED)
for name,want in shared_lock['own_sources'].items():old_source(CURRENT+'/'+name,want,SHARED)
old_source(CURRENT+'/source-lock.json',pin(read(SHARED/CURRENT/'source-lock.json')),SHARED)

raw=read(OLD/PREVIOUS/'binding.py')
assert pin(raw)==dict(bytes=2113,sha256='0185c7b0fb5f9d824e9573f940e60b918fe7d53149dd303f55c3b419d6e87341')
edits=[
 ('entire3168 paired admission','entire3271 paired admission',1),
 ('tests/current3168_native_v1','tests/training_rankn3271_shared_v1',1),
 ('strided56_unchanged_complete3168_binding','strided56_unchanged_complete3271_binding',1),
 ('_pair=_load("paired_readback",_SHARED_HERE/"paired_readback.py")\n','# The complete root3271 cold admission is delegated through _shared.\n',1),
 ('heptatorch.current3168.strided56.native-source-lock.v1','heptatorch.training-rankn3271.strided56.native-source-lock.v1',1),
 ('bytes=10356583','bytes=10787059',1),
 ('same exact3168 combined candidate','same exact3271 combined candidate',1),
]
text=raw.decode()
for before,after,n in edits:
 assert text.count(before)==n and after not in text,(before,after)
 text=text.replace(before,after)
inverse=text
for before,after,n in reversed(edits):
 assert inverse.count(after)==n
 inverse=inverse.replace(after,before)
assert inverse.encode()==raw
put(NAMESPACE+'/binding.py',text.encode())
unchanged={}
for name in ('adapter.py','reader.py','run.py','gate_stage.py','read_reference.py','check.py','derivations.json'):
 b=read(OLD/PREVIOUS/name);put(NAMESPACE+'/'+name,b);unchanged[name]=pin(b)
proof=dict(schema='heptatorch.training-rankn3271.strided56.whole-consumer-binding-inverse.v1',
 original=dict(path=PREVIOUS+'/binding.py',**pin(raw)),successor=dict(path=NAMESPACE+'/binding.py',**pin(text.encode())),
 edits=[dict(before=a,after=b,count=n) for a,b,n in edits],whole_source_inverse=True,numerical_modules_unchanged=unchanged,
 original_namespace=PREVIOUS,shared_admission=CURRENT,shared_source_reference='f9a618844d7d18ad715d2a762a47c34dd155e62d',
 reference_root='/tmp/HeptaTorch-current3151-strided56-warning-source-v2/repository',
 reference_path='/tmp/HeptaTorch-current3151-strided56-reference-v2/reference',
 population_sha256='40fe5cb8ae483ddcfdc67790fdaaedaf8b4ecfe2efc01677daf5d39f9dcfdaed',
 current_complete_shared_input_lock=dict(path=CURRENT+'/source-lock.json',**pin(read(SHARED/CURRENT/'source-lock.json'))),
 no_pseudo_intermediate_paired_reader=True,new_actual_candidate_gate_required=True)
put(NAMESPACE+'/binding-derivation.json',j(proof))
readme='''# Original strided56 on the combined training/rank-n3271 image

This independent consumer delegates candidate admission to the complete frozen
`tests/training_rankn3271_shared_v1` module. That module calls the unmodified root
3271 cold reader and retains its complete original observer proof, both actual
cold product trees, original source regenerations and absolute physical inputs.
The complete 3168 consumer binding is retained through seven explicit reversible
edits; there is no invented intermediate paired build.

The seven numerical, model, reference, resource and replay entry files are
byte-identical to the original strided56 consumer. All 56 cases, 392 events,
168 backward attempts, 32 genuine Saved errors, 168 SGD calls and 56 zero-to-None
calls remain. This population has no in-place zero calls. The original 84-word
Model, eight Owner tables, lifetime generations, physical Oracle records, full
actual singleton-layout warning and all raw transport predicates remain intact.

The reference is the existing complete physical capture at
`/tmp/HeptaTorch-current3151-strided56-reference-v2/reference`; its actual source
root is `/tmp/HeptaTorch-current3151-strided56-warning-source-v2/repository`.
It is not recollected or relocated. New files are installed additively under that
actual root, and every inherited file must already have or receive the same full
frozen bytes. Current shared producer captures keep their real absolute paths.

The candidate source is 10,787,059 bytes with SHA256
`88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55`.
The separately observed original paired profile is supplied explicitly using the
six shared path arguments and `--execution-lock-sha256`. No old numerical result
qualifies this candidate. Native and independent full raw replay must each run
the entire population and original complete cold/reference checks before and
after, under the unchanged 3 GiB startup, 2 GiB reserve, 1.5 GiB output cap and
3600-second original inner resource profile.
'''
put(NAMESPACE+'/README.md',readme.encode())
own=list(old_lock['own_sources'])
frozen=dict(old_lock['frozen_sources'])
for name,row in source_rows.items():frozen[name]=row['identity']
for name in own:
 if name!='source-lock.json':frozen[NAMESPACE+'/'+name]=pin(read(REPO/NAMESPACE/name))
lock=dict(schema='heptatorch.training-rankn3271.strided56.native-source-lock.v1',
 candidate=dict(bytes=10787059,sha256='88fe1ff0c9802552246e77efceb946c99c66486b39b829450f8b9ba097500a55'),
 shared_admission=CURRENT,reference_producer=old_lock['reference_producer'],reference_cases_sha256=old_lock['reference_cases_sha256'],
 frozen_sources=dict(sorted(frozen.items())),own_sources=own,
 source_scope='Complete original strided56 numerical consumer over the actual3271 root cold reader. No older image numerical qualification is transferred.')
put(NAMESPACE+'/source-lock.json',j(lock))
files={NAMESPACE+'/'+name:pin(read(REPO/NAMESPACE/name)) for name in own}
for name,expected in frozen.items():assert pin(read(REPO/name))==expected
for path in (REPO/NAMESPACE).glob('*.py'):compile(read(path),str(path),'exec',dont_inherit=True,optimize=0)
result=dict(schema='heptatorch.training-rankn3271.strided56.source-preparation.v1',files=files,
 complete_inherited_source_paths=source_rows,complete_consumer_binding_inverse=proof,
 all_inherited_sources_unchanged=True,native_executed=False,Torch_executed=False)
(ROOT/'preparation.json').write_bytes(j(result))
print(json.dumps(dict(status='PASS_COMPLETE_BINDING_SOURCE_PREPARATION',files=len(files),inherited_sources=len(source_rows),repository=str(REPO))),flush=True)
