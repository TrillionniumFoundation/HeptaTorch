#!/usr/bin/env python3
"""Strict actual reference hooks diagnose incoming layout without changing any gate."""
import fcntl,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;OWN=HERE.parent;ROOT=OWN.parents[2]
BASE=ROOT.parent/'mixed1052';OUT=BASE/'reference-layout-v1'
LOCK=ROOT.parent/'oracle-replicas/parallel-v2/strict-oracle.lock'
SELECTED=(0,12,18,666,702,714)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
 assert sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize
 assert sys.implementation.name=='cpython' and sys.version_info[:2]==(3,12) and 'torch' not in sys.modules
 assert Path.cwd()==ROOT
 OUT.mkdir(exist_ok=False);snapshots=OUT/'source-inputs';snapshots.mkdir();sources={}
 sys.pycache_prefix=str(OUT/'NO_BYTECODE_CACHE')
 def bind(path,expected=None):
  path=path.resolve(strict=True);raw=path.read_bytes();digest=sha(raw)
  assert expected is None or digest==expected
  row=dict(bytes=len(raw),sha256=digest,mode=path.stat().st_mode&0o777,snapshot='source-inputs/'+digest+'.bin')
  assert str(path) not in sources or sources[str(path)]==row;sources[str(path)]=row
  target=OUT/row['snapshot']
  if target.exists():assert target.read_bytes()==raw
  else:target.write_bytes(raw)
  return raw
 def load(path,name,expected):
  raw=bind(path,expected);spec=importlib.util.spec_from_file_location(name,path)
  m=importlib.util.module_from_spec(spec);sys.modules[name]=m
  exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),m.__dict__);return m
 strict=load(ROOT/'tools/current_runtime/parameterized_elu_layout_f32/qualify.py','mixed_layout_original_strict','83758dc6f15982d5004419ef7d60ef0c455b703fc1c05a809dbf3d3771fd3539')
 custody=load(ROOT/'tests/pinned_reference_custody.py','mixed_layout_original_custody','fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e')
 gate=load(OWN/'gate.py','mixed_layout_frozen_gate','d8a790c9acc21f54a9eb2a9cd77e6e51357a838047b348b5d19284277fed4d7e')
 bind(ROOT/'tests/pytorch_oracle.py','ef8fe89aa7dbff4ee03f9d5762d2736a3648d9e48e97ad5df7bec615676f04ae')
 bind(ROOT/'compatibility/pytorch-oracle-lock.json',strict.LOCK);bind(Path(__file__).resolve())
 raw=bind(BASE/'diagnostic-scan-v1/reference.jsonl','260805a0fe5436e4c85a59e0f5962417ccef2643fac26baea9dcce11d9cc3bdb')
 reference={x['spec']['index']:x for x in map(json.loads,raw.splitlines())}
 rows=[reference[index] for index in SELECTED]
 strict.dump(OUT/'source-input-manifest.json',sources)
 state=dict(strict=strict,project=strict,custody=custody,cache=Path(sys.pycache_prefix),sources=sources)
 completed=[]
 with LOCK.open('a+b') as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
  try:
   torch=strict.start_oracle(state,OUT)
   for item in rows:
    spec=item['spec'];expected=item['expected'];nodes=gate._torch_build(torch,state,spec)
    watch=gate.labels(spec);hooks=[];captured=[];ordinal=[0]
    def capture(name):
     def hook(grad):
      captured.append(dict(round=ordinal[0],name=name,incoming=strict.snapshot(grad),contiguous=grad.is_contiguous()))
      return None
     return hook
    for name in watch:
     if not nodes[name].is_leaf:hooks.append(nodes[name].register_hook(capture(name)))
    first_aliases={};actual_rounds=[]
    for number in (1,2):
     ordinal[0]=number;nodes[spec['graph']['output']].backward(nodes['seed'],retain_graph=True)
     gradients={};aliases={}
     for name in watch:
      grad=nodes[name].grad;gradients[name]=strict.snapshot(grad)
      if name not in first_aliases:first_aliases[name]=grad
      first=first_aliases[name]
      aliases[name]=dict(snapshot=strict.snapshot(first),first_object_is_current=first is grad,
       shares_storage=int(first.untyped_storage()._cdata)==int(grad.untyped_storage()._cdata))
     actual=dict(round=number,gradients=gradients,first_aliases=aliases)
     assert actual==expected['rounds'][number-1],('hook must preserve entire original reference round',spec['index'],number)
     actual_rounds.append(actual)
    for hook in hooks:hook.remove()
    additions=[]
    def rebuild(snapshot):
     flat=strict.tensor(torch,bytes.fromhex(snapshot['physical_hex']))
     return torch.as_strided(flat,snapshot['shape'],snapshot['strides'],snapshot['storage_offset']//4)
    for row in captured:
     if row['round']!=2:continue
     old=expected['rounds'][0]['gradients'][row['name']]
     incoming=row['incoming'];new=strict.snapshot(rebuild(old)+rebuild(incoming))
     assert new==expected['rounds'][1]['gradients'][row['name']],('literal old+incoming matches retained reference',spec['index'],row['name'])
     additions.append(dict(name=row['name'],old_strides=old['strides'],incoming_strides=incoming['strides'],
      sum_strides=new['strides'],old_version=old['version'],incoming_version=incoming['version'],sum_version=new['version']))
    completed.append(dict(index=spec['index'],graph=spec['graph']['name'],all_original_rounds_and_first_alias_relations_exactly_unchanged=True,
     captures=captured,literal_retained_additions=additions))
    print(json.dumps({'index':spec['index'],'graph':spec['graph']['name'],'additions':additions},sort_keys=True),flush=True)
   custody_result=strict.finish_oracle(state,OUT)
   assert len(completed)==6
   report=dict(status='PASS_REFERENCE_LAYOUT_DIAGNOSIS_ONLY',selected_original_indices=list(SELECTED),
    original_gate_sha256='d8a790c9acc21f54a9eb2a9cd77e6e51357a838047b348b5d19284277fed4d7e',
    rows=completed,reference_custody=custody_result,source_input_manifest_sha256=sha((OUT/'source-input-manifest.json').read_bytes()),
    native_executed=False,Torch_executed=True,numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
   strict.dump(OUT/'report.json',report)
   print(json.dumps({'status':report['status'],'report_sha256':sha((OUT/'report.json').read_bytes()),'reference_custody':custody_result},sort_keys=True),flush=True)
  except BaseException:
   original=traceback.format_exc();error=None
   if 'wheel' in state:
    try:strict.finish_oracle(state,OUT)
    except BaseException:error=traceback.format_exc()
   strict.dump(OUT/'failure.json',dict(status='FAIL_REFERENCE_DIAGNOSIS',traceback=original,completed=completed,cleanup_error=error,native_executed=False))
   raise
if __name__=='__main__':main()
