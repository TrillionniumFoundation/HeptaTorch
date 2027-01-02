#!/usr/bin/env python3
"""Read-only full-source/AST comparison of lowp14 and b7 client16 optimizer objects."""
import ast, hashlib, json, resource, signal, time
from pathlib import Path
B=Path('/workspace/library-files/heptatorch-execution-cp175')
A=B/'owner/adam-lowprecision-rankn-v1/client-v1/client/heptatorch/optim.py'
Z=B/'owner/optimizer-scheduler-v1/constant-lr-v1/d5-composition-v1/client16-v1/client/heptatorch/optim/__init__.py'
O=Path(__file__).parent/'peer-client16-optimizer-scope-v1'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def read(p,w):
 s=p.stat();b=p.read_bytes();t=p.stat();assert (s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns);assert (len(b),pin(b)['sha256'])==w;return b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(256<<20,256<<20));signal.alarm(15);start,cpu=time.monotonic(),time.process_time()
 assert not O.exists();O.mkdir()
 a=read(A,(77590,'3c6160b4ce81bbd239bdba1d2f5045676085cd5b494e42f46d39d70f3ed02102'));b=read(Z,(78633,'5d622a7f0642e394a645cf4feb2ae2317dec0ae0d7652fa7fc303182a06bf7a8'));sa,sb=a.decode(),b.decode()
 old={n.name:n for n in ast.parse(sa).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))};new={n.name:n for n in ast.parse(sb).body if isinstance(n,(ast.ClassDef,ast.FunctionDef))}
 shared={'_real','_rate_bits','_rate64_bits','_options','_learning_rate'};classes=[]
 for name in ('Adam','AdamW','RMSprop','Adagrad'):
  x,y=old[name],new[name];xa,ya=ast.get_source_segment(sa,x),ast.get_source_segment(sb,y)
  assert xa==ya and ast.dump(x,include_attributes=False)==ast.dump(y,include_attributes=False)
  expected=['Adam']if name=='AdamW'else[];assert [ast.unparse(v)for v in x.bases]==expected
  names=sorted({n.id for n in ast.walk(x)if isinstance(n,ast.Name)and isinstance(n.ctx,ast.Load)}&shared);assert names==[]
  classes.append(dict(name=name,content=pin(xa.encode()),whole_source_equal=True,AST_equal=True,bases=expected,shared_scheduler_helper_names_referenced=names))
 helpers={name:dict(before=None if name not in old else ast.get_source_segment(sa,old[name]),after=ast.get_source_segment(sb,new[name]))for name in sorted(shared)}
 assert helpers['_real']['before'].replace('    return result','    return value if type(value) in (int, float) else result')==helpers['_real']['after']
 assert helpers['_rate_bits']['before'].replace('_real(value, "lr")','_learning_rate(value, allow_signed=True)')==helpers['_rate_bits']['after']
 assert helpers['_rate64_bits']['before'].replace('_real(value, "lr")','_learning_rate(value, allow_signed=True)')==helpers['_rate64_bits']['after']
 assert read(A,(len(a),pin(a)['sha256']))==a and read(Z,(len(b),pin(b)['sha256']))==b
 elapsed,used=time.monotonic()-start,time.process_time()-cpu;assert elapsed<=15 and used<=10
 report=dict(schema='heptatorch.b7.client16.exact-optimizer-scope-peer-review.v1',status='PASS_COMPLETE_SOURCE_AST_SCOPE',before=dict(path=str(A),content=pin(a),source=sa),after=dict(path=str(Z),content=pin(b),source=sb),classes=classes,complete_shared_helpers=helpers,
 conclusion='Four optimizer class bodies are byte-identical. Adam/RMSprop/Adagrad have no optimizer base class; AdamW inherits unchanged Adam. None references the changed module-global scheduler/SGD helper names. For ordinary built-in finite nonnegative float inputs the changed helper branches preserve value/type and binary32/binary64 packing; this is source analysis, not a new numerical execution.',
 explicit_boundaries=['Built-in integer/bool LR representation and signed-LR admission differ intentionally; no all-domain equivalence asserted.','Other Tensor/client/HIA/provider changes need their own actual new-image tests.','No new optimizer, native, source VM, Torch, or protocol input executed.'],CPU_seconds=used,wall_seconds=elapsed,limits=dict(CPU=10,wall=15,AS=256<<20),native_Torch_VM_executed=False)
 raw=(json.dumps(report,indent=2,sort_keys=True)+'\n').encode()
 with (O/'REPORT.json').open('xb')as f:assert f.write(raw)==len(raw)
 assert (O/'REPORT.json').read_bytes()==raw;signal.alarm(0);print(json.dumps(dict(status=report['status'],report=pin(raw),CPU_seconds=used,wall_seconds=elapsed),sort_keys=True))
if __name__=='__main__':main()
