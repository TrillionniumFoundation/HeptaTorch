from pathlib import Path
import hashlib,json,types
ROOT=Path(__file__).resolve().parent
PREVIOUS=Path('/tmp/heptatorch-noalias-resource37-c10d-v1')
REL='tools/current_runtime/f64_factory3485_noalias_resource37_v1'
HERE=ROOT/'repository'/REL
CALLBACK_REPO=Path('/tmp/heptatorch-noalias-original35-c10d-v1/repository')
CALLBACKS=[
 ('tools/current_runtime/f64_factory3485_noalias_original35_v1/source_inverse.py',3374,'46d85c1b34908fc605998a3497589a67016aabb1bcb43de8504a1e77326f6ed9'),
 ('tests/common2019_sum_f32_v1/source_binding.py',15008,'744ce8479fd598af7f81dc44509799806afb1722d89123a6b3b69bf4960d491a'),
 ('tests/common2019_sum_f32_v1/source-delta.json',139545,'7d16640389e47e70908e4e4a48d05a46b6191ba984211d85d10263071f17b1f1'),
 ('tools/current_runtime/source/runtime.hepta',2664217,'aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c')]
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def git(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(v):return (json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b and p.stat().st_nlink==1,'whole independent input')
def load(p):
 m=types.ModuleType('_prepare_runtime_'+p.stem);m.__file__=str(p)
 exec(compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
need(not HERE.exists(),'fresh runtime interface basis')
prior=load(PREVIOUS/'repository'/REL/'resource_noalias.py')
need(pin((PREVIOUS/'repository'/REL/'resource_noalias.py').read_bytes())==dict(bytes=22983,sha256='de747b7cfe342cde8d54f90a3124e70a44f621202152a6246c7af81101608b5b'),'fixed completed v1 producer')
prior.dependencies();bf=prior.module(prior.OLD_BRIDGE,None,'_runtime_prepare_BF')
paths=prior.source_paths()+[bf.OLD_ROOT/'source-inputs/actual3485.hepta',bf.OLD_ROOT/'source-inputs/canonical800.hepta',PREVIOUS/'source-inputs/actual-bf3485.hepta',PREVIOUS/'source-inputs/actual-e48.hepta']
need(len(paths)==194,'all190 prior fixed inputs and four whole aggregates')
for p in paths:write(ROOT/p.relative_to(PREVIOUS),prior.read(p))
lock=json.loads((HERE/'inputs.json').read_bytes())
for name in ['resource_noalias.py','inputs.json']:
 p=HERE/'basis/consumer-v1'/name;b=(PREVIOUS/'repository'/REL/name).read_bytes();write(p,b)
 lock['files'].append(dict(path=p.relative_to(HERE).as_posix(),**pin(b),git_blob_sha1=git(b),mode=420,role='unchanged_E48_consumer_basis'))
for rel,size,sha in CALLBACKS:
 p=HERE/'basis/actual-canonical/repository'/rel;b=prior.read(CALLBACK_REPO/rel)
 need(pin(b)==dict(bytes=size,sha256=sha),'fixed published whole callback source')
 write(p,b);lock['files'].append(dict(path=p.relative_to(HERE).as_posix(),**pin(b),git_blob_sha1=git(b),mode=420,role='fixed_actual_runtime_callback'))
lock.update(fixed_input_count=194,actual_runtime_callback_files=4,previous_E48_consumer_basis_files=2,previous_E48_consumer_commit='62661e0485bd1b5a3c6ceaaf1b5487e5dcaa8a1b',runtime_callback_commit='5ec79cdc2fcce42a62415a00554dc4e62ba20ff4')
lock['files'].sort(key=lambda r:r['path']);raw=enc(lock);(HERE/'inputs.json').write_bytes(raw)
for name in ['derive_tests.py','new_main.txt','new_controls.txt','basis-run_desktop_resource.py']:
 write(ROOT/name,(PREVIOUS/name).read_bytes())
write(ROOT/'basis-preparation.json',enc(dict(status='PASS_EXPLICIT_RUNTIME_CALLBACK_BASIS_ONLY',old_fixed_files=190,new_fixed_files=196,new_gate_input_plan=204,input_lock=pin(raw),callback_commit=lock['runtime_callback_commit'],previous_consumer_commit=lock['previous_E48_consumer_commit'],compiler_executed=False,native_executed=False,Torch_executed=False)))
print(json.dumps(dict(status='PASS_RUNTIME_CALLBACK_BASIS',lock=pin(raw),fixed_inputs=196),sort_keys=True))
