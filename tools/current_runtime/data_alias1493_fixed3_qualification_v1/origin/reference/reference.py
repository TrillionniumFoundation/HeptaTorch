#!/usr/bin/env python3
"""Independent fixed-wheel Tensor.data observations with shared Storage and separate Versions."""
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
 with warnings.catch_warnings(record=True)as seen:
  warnings.simplefilter("always")
  raw=bytearray.fromhex(spec["physical_hex"]);dt=getattr(torch,spec["dtype_name"])
  x=torch.frombuffer(raw,dtype=dt).requires_grad_(spec["requires_grad"])
  need(spec["dtype"]in(5,6,4)and spec["width"]==(8 if spec["dtype"]==4 else 2)
       and spec["shape"]==[2]and spec["strides"]==[1]and spec["offset"]==0
       and not spec["requires_grad"]and list(x.shape)==[2]and list(x.stride())==[1]
       and x.storage_offset()==0,"exact original three dense2 input recipes")
  before=dict(input=snapshot(x))
  y=x.data
  aliased=dict(input=snapshot(x),output=snapshot(y),distinct_tensor=y is not x,
   shared_storage=y.untyped_storage()._cdata==x.untyped_storage()._cdata,
   output_grad_fn_is_none=y.grad_fn is None,output_base_is_none=y._base is None,
   output_is_view=bool(y._is_view()))
  need(aliased["input"]==before["input"]and aliased["output"]==before["input"],
       "fresh data alias preserves all14 dense input observations")
  need(aliased["distinct_tensor"]and aliased["shared_storage"]and aliased["output_grad_fn_is_none"]
       and aliased["output_base_is_none"]and not aliased["output_is_view"]
       and not y.requires_grad and y.is_leaf and y.grad is None,
       "actual independent Tensor and shared Storage without AD history")
  with torch.no_grad():x.fill_(1)
  first=dict(input=snapshot(x),output=snapshot(y))
  need(x._version==1 and y._version==0,"source mutation does not bump alias Version")
  need(first["input"]["physical_hex"]==first["output"]["physical_hex"],
       "source fill is visible through shared Storage")
  with torch.no_grad():y.fill_(2)
  second=dict(input=snapshot(x),output=snapshot(y))
  need(x._version==1 and y._version==1,"alias mutation does not bump source Version")
  need(second["input"]["physical_hex"]==second["output"]["physical_hex"],
       "alias fill is visible through the source")
  z=x.data
  another=dict(input=snapshot(x),first_alias=snapshot(y),second_alias=snapshot(z),
   all_distinct=x is not y and x is not z and y is not z,
   shared_storage=x.untyped_storage()._cdata==y.untyped_storage()._cdata==z.untyped_storage()._cdata,
   second_is_leaf=z.is_leaf,second_requires_grad=bool(z.requires_grad),
   second_base_is_none=z._base is None,second_grad_fn_is_none=z.grad_fn is None,
   second_is_view=bool(z._is_view()))
  need(x._version==1 and y._version==1 and z._version==0,
       "new data alias starts its own Version even after source mutation")
  need(another["all_distinct"]and another["shared_storage"]and another["second_is_leaf"]
       and not another["second_requires_grad"]and another["second_base_is_none"]
       and another["second_grad_fn_is_none"]and not another["second_is_view"],
       "second independent data alias preserves ordinary leaf metadata")
  first_weak=weakref.ref(y);del y
  after_first=dict(input=snapshot(x),second_alias=snapshot(z),first_alias_collected=first_weak()is None)
  need(after_first["first_alias_collected"]and after_first["input"]==another["input"]
       and after_first["second_alias"]==another["second_alias"],
       "alias-first release leaves both surviving Tensor observations unchanged")
  with torch.no_grad():x.fill_(3)
  source_again=dict(input=snapshot(x),second_alias=snapshot(z))
  need(x._version==2 and z._version==0,"later source fill remains Version-independent")
  need(source_again["input"]["physical_hex"]==source_again["second_alias"]["physical_hex"],
       "surviving alias observes later shared Storage fill")
  source_weak=weakref.ref(x);del x
  after_source=dict(second_alias=snapshot(z),source_collected=source_weak()is None)
  need(after_source["source_collected"]and after_source["second_alias"]==source_again["second_alias"],
       "source-first release preserves surviving alias observations")
  with torch.no_grad():z.fill_(4)
  surviving=dict(second_alias=snapshot(z))
  need(z._version==1,"surviving alias owns its Version after source release")
  last_weak=weakref.ref(z);del z
  released=dict(first_alias_collected=first_weak()is None,source_collected=source_weak()is None,
   second_alias_collected=last_weak()is None,release_order=["first_alias","input","second_alias"])
  need(released["first_alias_collected"]and released["source_collected"]
       and released["second_alias_collected"],"all three Tensor objects released")
  messages=[dict(category=w.category.__name__,message=str(w.message))for w in seen]
 return dict(spec=spec,status="SUCCESS",before=before,aliased=aliased,input_mutation=first,
  alias_mutation=second,second_alias=another,after_first_alias_release=after_first,
  source_second_mutation=source_again,after_source_release=after_source,
  survivor_mutation=surviving,after_final_release=released,warnings=messages)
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
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache);counts=dict(success=0,rejected=0,data_alias_calls=0,mutation_calls=0,Tensor_releases=0)
 try:
  with a.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,a.output)
   with (a.output/"observations.jsonl").open("x") as f:
    for spec in rows:
     row=observe(torch,spec);f.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n")
     counts["success" if row["status"]=="SUCCESS" else "rejected"]+=1
     counts["data_alias_calls"]+=2;counts["mutation_calls"]+=4;counts["Tensor_releases"]+=3
   receipt=strict.finish_oracle(state,a.output)
  obs=(a.output/"observations.jsonl").read_bytes()
  report=dict(schema="heptatorch.public-wide-data-alias.reference.v1",status="PASS_FIXED_REFERENCE_ONLY",cases=len(rows),counts=counts,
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
