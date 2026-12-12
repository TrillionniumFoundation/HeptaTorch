#!/usr/bin/env python3
"""Independent fixed-wheel detached shared-Storage/Version aliases and release ordering."""
from pathlib import Path
import argparse,fcntl,gc,hashlib,importlib.util,itertools,json,sys,traceback,warnings,weakref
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
 raw=bytearray.fromhex(spec["physical_hex"]);dtype=getattr(torch,spec["dtype_name"])
 root=torch.frombuffer(raw,dtype=dtype)if raw else torch.empty((0,),dtype=dtype)
 tensors={"source":torch.as_strided(root,spec["shape"],spec["strides"],spec["offset"]).detach().requires_grad_(False)}
 del root
 tensors["first"]=torch.as_strided(tensors["source"],spec["alias_shape"],spec["alias_strides"],spec["alias_offset"]).detach()
 tensors["second"]=tensors["first"].detach()
 tensors["mutator"]=torch.as_strided(tensors["source"],[spec["storage_elements"]],[1],0).detach()
 refs={name:weakref.ref(value)for name,value in tensors.items()}
 def group():
  state={name:snapshot(value)for name,value in tensors.items()}
  pairs=[]
  for left,right in itertools.combinations(tensors,2):
   pairs.append(dict(left=left,right=right,same_tensor=tensors[left]is tensors[right],
    same_storage=tensors[left].untyped_storage()._cdata==tensors[right].untyped_storage()._cdata,
    same_version_value=tensors[left]._version==tensors[right]._version))
  return dict(tensors=state,relations=pairs)
 before=group()
 need(all(not p["same_tensor"]and p["same_storage"]and p["same_version_value"]for p in before["relations"]),"independent Tensor/shared Storage before mutation")
 need(all(not x["requires_grad"]and x["is_leaf"]and not x["is_view"]and x["base_is_none"]and x["gradient_is_none"]for x in before["tensors"].values()),"real detached leaves")
 observations=[]
 for repetition in range(3):
  for name in tensors:
   query=dict(rank=tensors[name].dim(),sizes=list(tensors[name].shape),strides=list(tensors[name].stride()),
    offset=tensors[name].storage_offset(),numel=tensors[name].numel(),contiguous=tensors[name].is_contiguous())
   need(group()==before,"alias query changed state")
   observations.append(dict(repetition=repetition,tensor=name,query=query,after=snapshot(tensors[name])))
 tensors["mutator"].fill_(2)
 mutated=group()
 need(all(mutated["tensors"][n]["version"]==before["tensors"][n]["version"]+1 for n in tensors),"actual single shared Version increment")
 need(all(p["same_storage"]and p["same_version_value"]for p in mutated["relations"]),"actual shared Storage/Version after fill")
 copies=[]
 if spec["storage_elements"]==0:
  empty_copy=tensors["source"].clone(memory_format=torch.contiguous_format);cref=weakref.ref(empty_copy)
  copy_state=snapshot(empty_copy)
  need(empty_copy.is_contiguous()and empty_copy.untyped_storage()._cdata!=tensors["source"].untyped_storage()._cdata,"fresh zero Storage copy")
  copies.append(dict(output=copy_state,same_tensor=False,same_storage=False))
  del empty_copy
  need(cref()is None and group()==mutated,"empty copy/release changed aliases")
  copies[-1]["released_python_tensor"]=True
 releases=[]
 for name in ["mutator"]+spec["release_order"]:
  del tensors[name]
  need(refs[name]()is None,"Tensor wrapper still live after explicit release")
  actual=group()
  need(all(x==mutated["tensors"][n]for n,x in actual["tensors"].items()),"release changed remaining alias state")
  releases.append(dict(released=name,released_python_tensor=True,remaining=actual))
 need(not tensors and all(r()is None for r in refs.values()),"all actual Tensor wrappers released")
 return dict(spec=spec,before=before,status="SUCCESS",observations=observations,copies=copies,
  aliases=[dict(name=n,metadata=before["tensors"][n])for n in("first","second","mutator")],
  mutation=dict(operation="fill_",value=2,through="mutator",after=mutated,shared_version_effect=True),
  releases=releases)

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
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache);counts=dict(success=0,rejected=0,query_calls=0,copy_calls=0,alias_calls=0,version_mutations=0,release_events=0)
 try:
  with a.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,a.output)
   with (a.output/"observations.jsonl").open("x") as f:
    for spec in rows:
     row=observe(torch,spec);f.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n")
     counts["success" if row["status"]=="SUCCESS" else "rejected"]+=1
     counts["query_calls"]+=len(row["observations"]);counts["copy_calls"]+=len(row["copies"])
     counts["alias_calls"]+=len(row["aliases"]);counts["version_mutations"]+=1;counts["release_events"]+=len(row["releases"])
   receipt=strict.finish_oracle(state,a.output)
  need(counts==c["expected_counts"],"all frozen action totals")
  obs=(a.output/"observations.jsonl").read_bytes()
  report=dict(schema="heptatorch.tensor-rankn-geometry.alias-reference.v1",status="PASS_FIXED_REFERENCE_ONLY",cases=len(rows),counts=counts,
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
