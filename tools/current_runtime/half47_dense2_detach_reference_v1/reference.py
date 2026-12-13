#!/usr/bin/env python3
"""Independent fixed-wheel typed-detach identity and shared Storage/Version observations."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,itertools,json,sys,traceback
ROOT=Path(__file__).resolve().parents[3];HERE=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def need(v,m):
 if not v:raise AssertionError(m)
def dump(p,x):
 with p.open("x") as f:json.dump(x,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def load(p,n,h):
 b=p.read_bytes();need(sha(b)==h,"whole pinned source "+str(p))
 spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);sys.modules[n]=m;exec(compile(b,str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
COMMON=ROOT/"tools/current_runtime/nan_to_num_f32_qualification/common.py"
COMMON_SHA="5ede70f5fc6c7afa92d096b701c5cea2da498e3105035a3f178667ed144da0da"
def snapshot(x):
 raw=bytes(x.untyped_storage());w=x.element_size();shape=list(x.shape);strides=list(x.stride());offset=x.storage_offset()
 logical=b"".join(raw[(offset+sum(i*s for i,s in zip(ix,strides)))*w:(offset+sum(i*s for i,s in zip(ix,strides)))*w+w] for ix in itertools.product(*(range(n) for n in shape)))
 return dict(shape=shape,strides=strides,numel=x.numel(),storage_offset=offset*w,storage_bytes=len(raw),version=x._version,
  dtype=str(x.dtype),requires_grad=int(x.requires_grad),is_leaf=x.is_leaf,
  is_view=bool(x._is_view()),base_is_none=x._base is None,
  physical_hex=raw.hex(),logical_hex=logical.hex(),gradient_is_none=x.grad is None)
def observe(torch,spec):
 import weakref,warnings
 messages=[]
 with warnings.catch_warnings(record=True)as seen:
  warnings.simplefilter("always")
  raw=bytearray.fromhex(spec["physical_hex"]);dt=getattr(torch,spec["dtype_name"])
  root=torch.frombuffer(raw,dtype=dt).requires_grad_(spec["requires_grad"])
  need(spec["dtype"]in(5,6)and spec["width"]==2 and spec["shape"]==[2]
       and spec["strides"]==[1]and spec["offset"]==0 and not spec["requires_grad"]
       and list(root.shape)==[2]and list(root.stride())==[1]and root.storage_offset()==0,
       "exact original Half47 dense2 root input, without an added view")
  x=root
  before=dict(root=snapshot(root),input=snapshot(x))
  y=x.detach()
  detached=dict(root=snapshot(root),input=snapshot(x),output=snapshot(y),
   distinct_tensor=y is not x,shared_storage=y.untyped_storage()._cdata==x.untyped_storage()._cdata==root.untyped_storage()._cdata,
   output_grad_fn_is_none=y.grad_fn is None,output_base_is_none=y._base is None,output_is_view=bool(y._is_view()))
  need(detached["root"]==before["root"]and detached["input"]==before["input"],"out-of-place detach leaves original tensors unchanged")
  need(detached["distinct_tensor"]and detached["shared_storage"]and detached["output_grad_fn_is_none"]and detached["output_base_is_none"]and not detached["output_is_view"],"actual detached object identity and shared Storage")
  need(not y.requires_grad and y.is_leaf and y.grad is None,"real disconnected detached leaf")
  with torch.no_grad():x.fill_(1)
  first=dict(root=snapshot(root),input=snapshot(x),output=snapshot(y))
  need(root._version==x._version==y._version==1,"first shared Version bump")
  with torch.no_grad():y.fill_(2)
  second=dict(root=snapshot(root),input=snapshot(x),output=snapshot(y))
  need(root._version==x._version==y._version==2,"reverse shared Version bump")
  old_input=weakref.ref(x);old_root=weakref.ref(root);del x,root
  after_release=dict(output=snapshot(y),input_collected=old_input()is None,root_collected=old_root()is None)
  need(after_release["input_collected"]and after_release["root_collected"],"detached Storage does not keep parent Tensor objects")
  need(after_release["output"]==second["output"],"detached tensor survives parent Tensor release")
  messages=[dict(category=w.category.__name__,message=str(w.message))for w in seen]
 return dict(spec=spec,status="SUCCESS",before=before,detached=detached,input_mutation=first,detached_mutation=second,after_source_release=after_release,warnings=messages)
def main(a):
 common=load(COMMON,"is_contiguous_reference_common",COMMON_SHA);common.runtime_guard()
 c_raw=(HERE/"reference-contract.json").read_bytes();need(sha(c_raw)==a.expected_contract_sha256,"fixed premeasurement contract")
 c=json.loads(c_raw);need(sha(Path(__file__).read_bytes())==c["local_inputs"]["reference.py"],"whole observer")
 a.output.mkdir(parents=True,exist_ok=False);cache=a.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache);bind,sources=common.source_capture(a.output)
 cases=load(HERE/"cases.py","is_contiguous_fixed_cases",c["local_inputs"]["cases.py"]);rows=cases.rows();need(len(rows)==c["cases"] and cases.digest(rows)==c["cases_sha256"],"whole frozen premeasurement corpus")
 for name,h in c["local_inputs"].items():bind(HERE/name,h)
 bind(HERE/"reference-contract.json",a.expected_contract_sha256);bind(COMMON,COMMON_SHA)
 strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","is_contiguous_strict",common.STRICT)
 custody=load(ROOT/"tests/pinned_reference_custody.py","is_contiguous_custody",common.CUSTODY)
 q=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","is_contiguous_inventory",common.HELPERS)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for path,raw in q.witness.source_inventory([common,strict,custody,q,cases,*list(sys.modules.values())]).items():need(bind(path,sha(raw))==raw,"whole actual source")
 dump(a.output/"source-input-manifest.json",sources)
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache);counts=dict(success=0,rejected=0,detach_calls=0,mutation_calls=0)
 try:
  with a.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,a.output)
   with (a.output/"observations.jsonl").open("x") as f:
    for spec in rows:
     row=observe(torch,spec);f.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n")
     counts["success" if row["status"]=="SUCCESS" else "rejected"]+=1
     counts["detach_calls"]+=1;counts["mutation_calls"]+=2
   receipt=strict.finish_oracle(state,a.output)
  obs=(a.output/"observations.jsonl").read_bytes()
  report=dict(schema="heptatorch.public-typed-detach.reference.v1",status="PASS_FIXED_REFERENCE_ONLY",cases=len(rows),counts=counts,
   source_contract_sha256=a.expected_contract_sha256,cases_sha256=c["cases_sha256"],observations=dict(bytes=len(obs),sha256=sha(obs)),custody=receipt,
   candidate_executed=False,native_executed=False,full_upstream_contract_qualified=False)
  dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  cleanup=None
  if "wheel" in state:
   try:cleanup=strict.finish_oracle(state,a.output)
   except BaseException:cleanup=traceback.format_exc()
  dump(a.output/"failure.json",dict(status="FAIL_FIXED_REFERENCE",traceback=traceback.format_exc(),custody=cleanup));raise
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--output",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--oracle-lock",type=lambda x:Path(x).resolve(),required=True);p.add_argument("--expected-contract-sha256",required=True);main(p.parse_args())
