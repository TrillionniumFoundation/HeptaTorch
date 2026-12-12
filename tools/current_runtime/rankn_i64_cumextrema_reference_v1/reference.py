#!/usr/bin/env python3
"""Independent fixed-wheel CPU I64 cummax/cummin pairs; no HIA or native expectations."""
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
  requires_grad=int(x.requires_grad),is_leaf=x.is_leaf,grad_fn=None if x.grad_fn is None else type(x.grad_fn).__name__,
  physical_hex=raw.hex(),logical_hex=logical.hex(),contiguous=x.is_contiguous(),channels_last=x.is_contiguous(memory_format=__import__("torch").channels_last),
  dtype=str(x.dtype),element_width=w,is_view=x._is_view(),base_is_none=x._base is None)
def observe(torch,spec):
 geometry=spec["geometry"]
 raw=bytearray.fromhex(geometry["physical_hex"])
 root=torch.frombuffer(raw,dtype=torch.int64)
 x=torch.as_strided(root,geometry["shape"],geometry["strides"],geometry["offset"]).detach()
 before=snapshot(x);dimension=spec["dim"]
 need(dimension["kind"]=="int","frozen required signed dimension representation")
 dim=dimension["value"]
 need(type(dim)is int and -(1<<63)<=dim<(1<<63),"complete signedI64 required axis domain")
 need(spec["operation"]in("cummax","cummin") and "keepdim"not in spec,"frozen required-axis cumulative extrema")
 row=dict(spec=spec,before=before)
 try:values,indices=getattr(torch,spec["operation"])(x,dim=dim)
 except (RuntimeError,IndexError,TypeError)as error:
  after=snapshot(x);need(after==before,"actual cumulative extrema rejection leaves the full input unchanged")
  row.update(status="REJECTED",error_type=type(error).__name__,message=str(error),input_after=after)
  return row
 after=snapshot(x);need(after==before,"actual cumulative extrema leaves the full input unchanged")
 values_before=snapshot(values);indices_before=snapshot(indices)
 def nonversion(s):return {k:v for k,v in s.items()if k!="version"}
 before_versions=dict(input=before["version"],values=values_before["version"],indices=indices_before["version"])
 values.add_(0)
 x_after_values=snapshot(x);values_after_values=snapshot(values);indices_after_values=snapshot(indices)
 need(nonversion(x_after_values)==nonversion(before)
  and nonversion(values_after_values)==nonversion(values_before)
  and nonversion(indices_after_values)==nonversion(indices_before),"actual zero-add preserves all non-version fields")
 after_values_versions=dict(input=x_after_values["version"],values=values_after_values["version"],indices=indices_after_values["version"])
 indices.add_(0)
 x_after_indices=snapshot(x);values_after_indices=snapshot(values);indices_after_indices=snapshot(indices)
 need(nonversion(x_after_indices)==nonversion(before)
  and nonversion(values_after_indices)==nonversion(values_before)
  and nonversion(indices_after_indices)==nonversion(indices_before),"actual second zero-add preserves all non-version fields")
 after_indices_versions=dict(input=x_after_indices["version"],values=values_after_indices["version"],indices=indices_after_indices["version"])
 row.update(status="SUCCESS",values=values_before,indices=indices_before,input_after=after,
  same_tensor=dict(values_input=values is x,indices_input=indices is x,values_indices=values is indices),
  same_storage=dict(values_input=values.untyped_storage()._cdata==x.untyped_storage()._cdata,
   indices_input=indices.untyped_storage()._cdata==x.untyped_storage()._cdata,
   values_indices=values.untyped_storage()._cdata==indices.untyped_storage()._cdata),
  version_independence=dict(before=before_versions,after_values_add_zero=after_values_versions,
   after_indices_add_zero=after_indices_versions,all_three_complete_non_version_snapshots_unchanged=True,
   input_after_both=snapshot(x),values_version_delta=after_values_versions["values"]-before_versions["values"],
   indices_version_delta=after_indices_versions["indices"]-after_values_versions["indices"],
   values_mutation_changes_only_values=(after_values_versions["input"]==before_versions["input"] and after_values_versions["indices"]==before_versions["indices"] and after_values_versions["values"]!=before_versions["values"]),
   indices_mutation_changes_only_indices=(after_indices_versions["input"]==after_values_versions["input"] and after_indices_versions["values"]==after_values_versions["values"] and after_indices_versions["indices"]!=after_values_versions["indices"])))
 return row
def main(a):
 common=load(COMMON,"memory_format_reference_common",COMMON_SHA);common.runtime_guard()
 c_raw=(HERE/"reference-contract.json").read_bytes();need(sha(c_raw)==a.expected_contract_sha256,"fixed premeasurement contract")
 c=json.loads(c_raw);need(sha(Path(__file__).read_bytes())==c["local_inputs"]["reference.py"],"whole observer")
 a.output.mkdir(parents=True,exist_ok=False);cache=a.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache);bind,sources=common.source_capture(a.output)
 cases=load(HERE/"cases.py","memory_format_fixed_cases",c["local_inputs"]["cases.py"]);rows=cases.rows();need(len(rows)==c["cases"] and cases.digest(rows)==c["cases_sha256"],"whole frozen premeasurement corpus")
 for name,h in c["local_inputs"].items():bind(HERE/name,h)
 bind(HERE/"reference-contract.json",a.expected_contract_sha256);bind(COMMON,COMMON_SHA)
 derivation=json.loads(bind(HERE/"observer-derivation.json",c["observer_derivation_sha256"]))
 original=bind(Path(c["template"]["path"]),c["template"]["sha256"]);restored=Path(__file__).read_bytes()
 for edit in reversed(derivation["edits"]):
  before=edit["before"].encode();after=edit["after"].encode()
  need(edit["count"]==1 and restored.count(after)==1,"complete observer inverse occurrence")
  restored=restored.replace(after,before,1)
 need(restored==original and len(original)==c["template"]["bytes"],"complete original custody wrapper inverse")
 need(c["target_upstream_commit"]=="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","fixed inventory target")
 need(sha(bind(ROOT/"compatibility/pytorch-oracle-lock.json",c["oracle_lock_sha256"]))==c["oracle_lock_sha256"],"full fixed wheel/inventory lock")
 need(cases.census(rows)==c["matrix"],"all premeasurement finite matrix denominators")
 strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","memory_format_strict",common.STRICT)
 custody=load(ROOT/"tests/pinned_reference_custody.py","memory_format_custody",common.CUSTODY)
 q=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","memory_format_inventory",common.HELPERS)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for path,raw in q.witness.source_inventory([common,strict,custody,q,cases,*list(sys.modules.values())]).items():need(bind(path,sha(raw))==raw,"whole actual source")
 dump(a.output/"source-input-manifest.json",sources)
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache);counts=dict(success=0,rejected=0,observed=0,by_operation={name:dict(success=0,rejected=0) for name in cases.OPERATIONS})
 try:
  with a.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,a.output)
   with (a.output/"observations.jsonl").open("x") as f:
    for spec in rows:
     row=observe(torch,spec);f.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n")
     counts["success" if row["status"]=="SUCCESS" else "rejected"]+=1
     counts["observed"]+=1
     counts["by_operation"][spec["operation"]]["success" if row["status"]=="SUCCESS" else "rejected"]+=1
     if counts["observed"]%2048==0:print(json.dumps(dict(observed=counts["observed"],total=len(rows),success=counts["success"],rejected=counts["rejected"])),flush=True)
   receipt=strict.finish_oracle(state,a.output)
  need(counts["observed"]==counts["success"]+counts["rejected"]==len(rows),"whole frozen input matrix observed")
  obs=(a.output/"observations.jsonl").read_bytes()
  report=dict(schema="heptatorch.rankn-i64-cumextrema.fixed-reference.v1",status="PASS_FIXED_REFERENCE_ONLY",cases=len(rows),counts=counts,
   source_contract_sha256=a.expected_contract_sha256,cases_sha256=c["cases_sha256"],matrix=c["matrix"],observations=dict(bytes=len(obs),sha256=sha(obs)),custody=receipt,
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
