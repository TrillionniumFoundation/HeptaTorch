#!/usr/bin/env python3
"""Freeze only the explicit whole-source and original projection policy successors."""
from pathlib import Path
import hashlib, importlib.util, json, stat
W = Path(__file__).resolve().parent
OLD = Path('/run/heptatorch-root-float-cumprod3844-v1/projection-package')
BASIS = Path('/run/heptatorch-contract-f32-saved3840-v1/compact-basis')
OUT = W / 'projection-package-v1'
def pin(b): return dict(bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def encode(v): return (json.dumps(v, indent=2, sort_keys=True, allow_nan=False)+'\n').encode()
def mod(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 p.chmod(0o644)
 assert p.read_bytes()==b
def main():
 assert not OUT.exists()
 source=(W/'derived-v1/aggregate.hepta').read_bytes()
 assert pin(source)==dict(bytes=12613081,sha256='096c0d2d0247ab85fbf26cbad40cb2cacf0320acede7d15dc7ea8207b6d188c6')
 builder=BASIS/'package/capacity/frozen-builder/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py'
 B=mod(builder,'growth3845_original_builder');P=mod(OLD/'basis-project.py','growth3845_original_project')
 oldlock=(OLD/'source-lock.json').read_bytes();assert pin(oldlock)==dict(bytes=2889,sha256='f90344839957ea35e7a81bc6b07ae9f77b27617ce4b8aa27cf2223f0a28d640d')
 lock=json.loads(oldlock)
 oldfiles={r['path']:(OLD/r['path']).read_bytes() for r in lock['files']}
 assert len(oldfiles)==13 and all(pin(oldfiles[r['path']])=={k:r[k]for k in('bytes','sha256')} for r in lock['files'])
 assert {p.relative_to(OLD).as_posix() for p in OLD.rglob('*') if p.is_file()}==set(oldfiles)|{'source-lock.json'}
 owners=(builder.parent/'owners.hepta').read_bytes();rng=(builder.parent/'rng03.hepta').read_bytes()
 for k,b in [('builder',builder.read_bytes()),('owners',owners),('rng03',rng)]:P.check_pin(k,b)
 modules,definitions,edges,roots,reached=P.graph(B,source,owners,rng)
 core=modules['core']['definitions'];removed={n:b for n,b in core.items()if('core',n)not in reached}
 original=source[:source.index(b'fn ')]+b''.join(b for n,b in core.items()if n not in removed)
 proof=P.verify(B,source,original,owners,rng,removed)
 assert len(core)==3845 and proof['functions']==3639
 policy=json.loads(oldfiles['policy.json']);before=json.loads(oldfiles['policy.json']);policy['source']={**pin(source),'functions':3845};policy['original_projection']={**pin(original),'functions':3639}
 reverse=json.loads(encode(policy));reverse['source']=before['source'];reverse['original_projection']=before['original_projection'];assert reverse==before
 changed=encode(policy);forward=dict(oldfiles);forward['policy.json']=changed
 for row in lock['files']:
  if row['path']=='policy.json':
   row.update(pin(changed),git_blob=hashlib.sha1(b'blob '+str(len(changed)).encode()+b'\0'+changed).hexdigest())
 newlock=encode(lock)
 inverse=json.loads(newlock);oldrow=next(r for r in json.loads(oldlock)['files']if r['path']=='policy.json')
 for i,r in enumerate(inverse['files']):
  if r['path']=='policy.json':inverse['files'][i]=oldrow
 assert inverse==json.loads(oldlock)
 for name,b in forward.items():save(OUT/name,b)
 save(OUT/'source-lock.json',newlock)
 for name,b in oldfiles.items():assert (OLD/name).read_bytes()==b
 save(W/'projection-preparation-v1/original-policy.json',oldfiles['policy.json'])
 save(W/'projection-preparation-v1/original-source-lock.json',oldlock)
 report=dict(status='PASS_ONLY_TWO_POLICY_FIELDS_CHANGED',source=pin(source),original_projection=pin(original),original_source_lock=pin(oldlock),source_lock=pin(newlock),fields=['source','original_projection'],unchanged_source_members=12,all_budget_fields_unchanged=True,whole_dictionary_inverse=True,source_lock_inverse=True,original_graph_proof=proof,compiler_executed=False,native_executed=False)
 save(W/'projection-preparation-v1/report.json',encode(report));print(json.dumps(report,sort_keys=True))
if __name__=='__main__':main()
