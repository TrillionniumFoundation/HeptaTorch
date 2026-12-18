"""Cold-build the identical combined3397 runtime with its complete original Owner."""
from pathlib import Path
import hashlib, importlib.util, json, stat, sys, traceback

ROOT = Path('/data/heptatorch-combined3397-original-owner-control-r148-v1')
CURRENT = Path('/data/heptatorch-combined-training-owner3397-r148-cold-v2/build')
BASIS = Path('/data/heptatorch-root-dense-partition-r132-v1/composed/builder')
DEPENDENCIES = Path('/data/heptatorch-combined3397-original-owner-control-r148-preparation-v1/builder-dependencies.json')
SUPERVISOR = Path('/data/heptatorch-root-unified257-inputs-r126-v1/fixtures/process.py')
TOOLS = Path('/data/heptatorch-combined-training-owner3397-r148-cold-v2/build/native-first/toolchain')
SOURCE = dict(bytes=11126583, sha256='dd5b20e3d5f43402fd264d8d754c30267640ea8448a54a83a2012e2ad5ddeb4a')
OWNER = dict(bytes=20509, sha256='7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806')
EXPECTED = {
 'tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py': dict(bytes=18770, sha256='46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71'),
 'tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta': OWNER,
 'tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py': dict(bytes=7800, sha256='b82846dd36ffb9d6891e6da69fd97288efcbe11706a5f69f86f8f381ca5b5da9'),
 'tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta': dict(bytes=23515, sha256='7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865'),
 'tools/current_runtime/linker_image16_v1/native-lock.json': dict(bytes=1029, sha256='90d5519167fe7b80102fd1cb36024d53a926f415b8b0154754f0a9014d98ec38'),
 'tools/current_runtime/linker_image16_v1/portable.py': dict(bytes=3844, sha256='26aa32b28074b19b30a89ab8e529869e9373bb97e70d55c4d1800dc27c44bd0c'),
 'tools/current_runtime/linker_input32_v1/portable.py': dict(bytes=18771, sha256='1ddca6a1447ac514babbc6c5e0b990db27ea10d246cbdd4a7df1a1d229c5e30e'),
 'tools/stack_budget/inspect_stack.py': dict(bytes=4962, sha256='71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92'),
}

def need(ok, message):
 if not ok: raise ValueError(message)
def pin(raw): return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
def read(path):
 path=Path(path);a=path.lstat()
 need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not path.is_symlink(), 'ordinary single-link input')
 raw=path.read_bytes();b=path.lstat()
 need(all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_size','st_mode','st_mtime_ns','st_ctime_ns')), 'stable entire input')
 return raw
def save(path, value):
 with path.open('x') as f: f.write(json.dumps(value,sort_keys=True,indent=2)+'\n')

need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode, 'isolated exact build')
ROOT.mkdir(exist_ok=False)
inputs={}
def bound(path,want=None):
 raw=read(path);actual=pin(raw)
 if want is not None: need(actual==want,'whole input identity '+str(path))
 inputs[str(path)]=actual
 return raw
result=dict(schema='heptatorch.owner.original-control-build.r148.v1',status='FAIL',error=None,default_runtime_promoted=False,full_pytorch_rewrite_complete=False)
phases=[]
try:
 need(json.loads(bound(DEPENDENCIES))==EXPECTED, 'complete original eight-file builder manifest')
 for rel,want in EXPECTED.items(): bound(BASIS/rel,want)
 source=bound(CURRENT/'composed/aggregate.hepta',SOURCE)
 paired=json.loads(bound(CURRENT/'report.json',dict(bytes=52375,sha256='fddf28b9954e29d36412f214f7a3ce0af6b20204d856d3cabe03995635bbffcd')))
 need(paired['status']=='PASS_COMPLETE_PAIRED_COLD_BUILD' and paired['source']==SOURCE and paired['functions']==3397 and paired['complete_products_identical'] and paired['all_inputs_unchanged'] and paired['complete_products_and_reports_reread_after_both_builds'], 'complete current3397 paired cold build')
 bound(SUPERVISOR,dict(bytes=9586,sha256='36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'))
 bound(TOOLS/'stack-module-compiler',dict(bytes=729088,sha256='b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f'))
 bound(TOOLS/'stack-linker-session',dict(bytes=450560,sha256='63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68'))
 spec=importlib.util.spec_from_file_location('unchanged_owner_control_process',SUPERVISOR)
 P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 def phase(name,script,args):
  logs=ROOT/'processes'/name;logs.mkdir(parents=True,exist_ok=False)
  argv=[sys.executable,'-I','-S','-B',str(script),*map(str,args)]
  save(logs/'request.json',dict(argv=argv,cwd=str(ROOT),timeout_seconds=2400))
  t=P.execute(argv,logs,2400,cwd=ROOT,mirror_stderr=True);save(logs/'terminal.json',t)
  phases.append(dict(name=name,terminal=t))
  for ch in ('stdout','stderr'): need(pin(read(logs/('runner.'+ch)))==dict(bytes=t[ch+'_bytes'],sha256=t[ch+'_sha256']),'complete child output')
  need(t['exit_code']==0 and t['stderr_bytes']==0 and t['stdout_EOF'] and t['stderr_EOF'] and not any(t.get(k) for k in ('timed_out','execution_error','forced_cleanup','cleanup_errors','terminated_process_groups','running_descendants_after_cleanup')), 'whole real successful terminal')
  print(json.dumps(dict(phase=name,status='PASS',seconds=t['elapsed_seconds'])),flush=True)
 part=BASIS/'tools/current_runtime/integrated_is_set_to1317_v1'
 phase('partition',part/'partition_portable.py',['--runtime',CURRENT/'composed/aggregate.hepta','--rng',part/'rng03.hepta','--owners',part/'owners.hepta','--name','owner-original-control-r148-v1','--prefix','joint3397','--output',ROOT/'partition'])
 phase('native',BASIS/'tools/current_runtime/linker_image16_v1/portable.py',['--manifest',ROOT/'partition/manifest.json','--source-root',ROOT/'partition','--compiler',TOOLS/'stack-module-compiler','--linker',TOOLS/'stack-linker-session','--output',ROOT/'native'])
 d=ROOT/'native';n=json.loads(read(d/'build.json'));old=json.loads(bound(CURRENT/'native-first/build.json',dict(bytes=45109,sha256='9259622d3e3c05d03d6caa221895903285b65a40ed25f9fe78a948caf81e7a42')))
 need(n['status']=='PASS_NATIVE_BUILD_ONLY' and n['functions']==3397 and n['source_sha256']==SOURCE['sha256'] and not n['objects_reused'] and n['all_inputs_unchanged'], 'actual complete3397-function cold build')
 need(read(d/'runtime.hepta')==source==bound(CURRENT/'native-first/runtime.hepta',SOURCE),'identical whole runtime source')
 need(n['units'][-1]['source_sha256']==OWNER['sha256'],'complete original Owner unit')
 need([u['name'] for u in n['units']]==[u['name'] for u in old['units']],'same complete unit census')
 unchanged=[]
 for unit in n['units'][:-1]:
  for suffix in ('.hepta','.o','.stderr'):
   name=unit['name']+suffix
   need(read(d/name)==bound(CURRENT/'native-first'/name),'entire unchanged non-Owner product '+name)
   unchanged.append(dict(path=name,**pin(read(d/name))))
 need(all(pin(read(p))==want for p,want in inputs.items()),'every input reread unchanged')
 result.update(status='PASS_SAME_RUNTIME_ORIGINAL_OWNER_CONTROL',source=SOURCE,native=pin(read(d/'heptatorch')),functions=3397,owner=OWNER,build_report=pin(read(d/'build.json')),same_runtime_and_rng_products=unchanged,all_inputs_unchanged=True)
except BaseException: result['error']=traceback.format_exc()
result.update(inputs=inputs,processes=phases)
save(ROOT/'report.json',result)
print(json.dumps({k:result.get(k) for k in ('status','source','native','functions','error')}),flush=True)
raise SystemExit(result['status']!='PASS_SAME_RUNTIME_ORIGINAL_OWNER_CONTROL')
