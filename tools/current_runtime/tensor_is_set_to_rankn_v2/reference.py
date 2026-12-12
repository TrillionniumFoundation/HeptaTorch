#!/usr/bin/env python3
"""Independent fixed-wheel dual-Tensor is_set_to observations; no candidate-derived expectations."""
from pathlib import Path
import argparse,fcntl,hashlib,importlib.util,itertools,json,sys,traceback,warnings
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
def gradvalue(x):
 # Reading .grad on a non-leaf is an observation, not a request to retain it.
 # Suppress that observation-only warning without changing the Tensor or query.
 with warnings.catch_warnings():
  warnings.simplefilter("ignore",UserWarning)
  return x.grad
def snapshot(x):
 raw=bytes(x.untyped_storage());w=x.element_size();shape=list(x.shape);strides=list(x.stride());offset=x.storage_offset()
 logical=b"".join(raw[(offset+sum(i*s for i,s in zip(ix,strides)))*w:(offset+sum(i*s for i,s in zip(ix,strides)))*w+w]for ix in itertools.product(*(range(n)for n in shape)))
 return dict(shape=shape,strides=strides,numel=x.numel(),storage_offset=offset,storage_byte_offset=offset*w,storage_bytes=len(raw),version=x._version,
  dtype=str(x.dtype),requires_grad=int(x.requires_grad),is_leaf=x.is_leaf,is_view=bool(x._is_view()),base_is_none=x._base is None,
  physical_hex=raw.hex(),logical_hex=logical.hex(),gradient_is_none=gradvalue(x)is None)
def pair_snapshot(x,y):
 return dict(left=snapshot(x),right=snapshot(y),same_tensor=x is y,same_storage=x.untyped_storage()._cdata==y.untyped_storage()._cdata,
  same_gradient_tensor=gradvalue(x)is gradvalue(y))
def observe(torch,spec):
 raw=bytearray.fromhex(spec["physical_hex"]);root=torch.frombuffer(raw,dtype=getattr(torch,spec["dtype_name"]))
 x=torch.as_strided(root,spec["shape"],spec["strides"],spec["offset"])
 if not spec["base_as_view"]:x=x.detach().requires_grad_(spec["requires_grad"])
 role=spec["role"];other_root=None
 if role=="self":y=x
 elif role=="detach":y=x.detach()
 elif role=="view_same":y=torch.as_strided(root if spec["base_as_view"]else x,spec["shape"],spec["strides"],spec["offset"])
 elif role in ("independent_equal","independent_other_dtype"):
  other_root=torch.frombuffer(bytearray.fromhex(spec["other_physical_hex"]),dtype=getattr(torch,spec["other_dtype_name"]))
  y=torch.as_strided(other_root,spec["other_shape"],spec["other_strides"],spec["other_offset"])
  if not spec["base_as_view"]:y=y.detach().requires_grad_(spec["requires_grad"]and spec["other_dtype"]==0)
 elif role=="clone_preserve":y=x.clone(memory_format=torch.preserve_format)
 elif role=="contiguous_C":y=x.contiguous(memory_format=torch.contiguous_format)
 elif role=="contiguous_CL":y=x.contiguous(memory_format=torch.channels_last)
 elif role in ("offset_other","geometry_other"):y=torch.as_strided(root if spec["base_as_view"]else x,spec["other_shape"],spec["other_strides"],spec["other_offset"])
 elif role=="data_alias_fill":
  y=x.data
  with torch.no_grad():y.fill_(2)
 else:raise AssertionError("unknown fixed pair role")
 before=pair_snapshot(x,y);objects=(x,y,gradvalue(x),gradvalue(y));storages=(x.untyped_storage()._cdata,y.untyped_storage()._cdata);results=[]
 for repetition in range(4):
  left,right=(x,y)if repetition%2==0 else(y,x)
  value=left.is_set_to(right);need(type(value)is bool,"real Python bool query")
  after=pair_snapshot(x,y)
  need(after==before and gradvalue(x)is objects[2]and gradvalue(y)is objects[3]and(x.untyped_storage()._cdata,y.untyped_storage()._cdata)==storages,"query has zero Tensor/Storage/Version/grad effect")
  results.append(dict(status="SUCCESS",direction="left-right"if repetition%2==0 else"right-left",value=value,after=after))
 need(all(r["value"]==results[0]["value"]for r in results),"real symmetric and repeat query result")
 return dict(spec=spec,before=before,status="SUCCESS",observations=results)
def main(a):
 common=load(COMMON,"is_set_to_reference_common",COMMON_SHA);common.runtime_guard()
 c_raw=(HERE/"reference-contract.json").read_bytes();need(sha(c_raw)==a.expected_contract_sha256,"fixed premeasurement contract")
 c=json.loads(c_raw);need(sha(Path(__file__).read_bytes())==c["local_inputs"]["reference.py"],"whole observer")
 a.output.mkdir(parents=True,exist_ok=False);cache=a.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache);bind,sources=common.source_capture(a.output)
 cases=load(HERE/"cases.py","is_set_to_fixed_cases",c["local_inputs"]["cases.py"]);rows=cases.rows();need(len(rows)==c["cases"] and cases.digest(rows)==c["cases_sha256"],"whole frozen premeasurement corpus")
 for name,h in c["local_inputs"].items():bind(HERE/name,h)
 bind(HERE/"reference-contract.json",a.expected_contract_sha256);bind(COMMON,COMMON_SHA)
 strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","is_set_to_strict",common.STRICT)
 custody=load(ROOT/"tests/pinned_reference_custody.py","is_set_to_custody",common.CUSTODY)
 q=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","is_set_to_inventory",common.HELPERS)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for path,raw in q.witness.source_inventory([common,strict,custody,q,cases,*list(sys.modules.values())]).items():need(bind(path,sha(raw))==raw,"whole actual source")
 dump(a.output/"source-input-manifest.json",sources)
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache);counts=dict(success=0,rejected=0,query_calls=0)
 try:
  with a.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,a.output)
   with (a.output/"observations.jsonl").open("x") as f:
    for spec in rows:
     row=observe(torch,spec);f.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n")
     counts["success" if row["status"]=="SUCCESS" else "rejected"]+=1
     counts["query_calls"]+=len(row["observations"])
   receipt=strict.finish_oracle(state,a.output)
  obs=(a.output/"observations.jsonl").read_bytes()
  report=dict(schema="heptatorch.tensor-is-set-to.reference.v1",status="PASS_FIXED_REFERENCE_ONLY",cases=len(rows),counts=counts,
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
