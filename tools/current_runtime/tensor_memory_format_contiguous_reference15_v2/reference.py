#!/usr/bin/env python3
"""Independent fixed-wheel contiguous observations; no HIA execution or candidate-derived expectations."""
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
  requires_grad=int(x.requires_grad),is_leaf=x.is_leaf,is_view=bool(x._is_view()),base_is_none=x._base is None,grad_fn=None if x.grad_fn is None else type(x.grad_fn).__name__,
  physical_hex=raw.hex(),logical_hex=logical.hex(),contiguous=x.is_contiguous(),channels_last=x.is_contiguous(memory_format=__import__("torch").channels_last))
def observe(torch,spec):
 raw=bytearray.fromhex(spec["physical_hex"]);dt=getattr(torch,spec["dtype_name"]);root=torch.frombuffer(raw,dtype=dt)
 x=torch.as_strided(root,spec["shape"],spec["strides"],spec["offset"]).detach().requires_grad_(spec["requires_grad"])
 before=snapshot(x);fmt=spec["memory_format"];formats=[torch.contiguous_format,torch.preserve_format,torch.channels_last,torch.channels_last_3d]
 row=dict(spec=spec,before=before)
 try:
  if fmt=="omitted":y=x.contiguous()
  elif fmt=="none":y=x.contiguous(memory_format=None)
  else:y=x.contiguous(memory_format=formats[fmt])
 except (RuntimeError,TypeError) as e:
  row.update(status="REJECTED",error_type=type(e).__name__,message=str(e))
  need(snapshot(x)==before,"rejected contiguous leaves every input field unchanged");return row
 row.update(status="SUCCESS",output=snapshot(y),same_tensor=y is x,same_storage=y.untyped_storage()._cdata==x.untyped_storage()._cdata)
 need(row["same_tensor"]==row["same_storage"],"contiguous identity or independently owned copy")
 if row["same_tensor"]:need(row["output"]==before,"identity path preserves complete Tensor/Storage/Version/offset metadata")
 if spec["requires_grad"]:
  count=max(1,x.numel());seed_raw=b"".join(v.to_bytes(4,"little") for v in ([0x3f800000,0xc0000000,0,0x80000000,0x3f000000]*((count+4)//5))[:count])
  gr=torch.frombuffer(bytearray(seed_raw),dtype=torch.float32);g=gr[:x.numel()].reshape(spec["shape"])
  row["seed"]=snapshot(g);y.backward(g,retain_graph=True);first=x.grad;row["gradient_first"]=snapshot(first)
  y.backward(g);row["gradient_second"]=snapshot(x.grad);row["same_gradient_tensor"]=x.grad is first
 need(snapshot(x)==before,"contiguous and backward leave input physical value/metadata unchanged")
 row["input_after"]=snapshot(x)
 with torch.no_grad():y.fill_(2)
 row["output_after_mutation"]=snapshot(y);row["input_after_output_mutation"]=snapshot(x)
 if row["same_tensor"]:need(row["output_after_mutation"]==row["input_after_output_mutation"],"identity output has identical mutated Tensor state")
 else:need(snapshot(x)==before,"copy output mutation leaves input Storage and Version unchanged")
 return row
def main(a):
 common=load(COMMON,"memory_format_reference_common",COMMON_SHA);common.runtime_guard()
 c_raw=(HERE/"reference-contract.json").read_bytes();need(sha(c_raw)==a.expected_contract_sha256,"fixed premeasurement contract")
 c=json.loads(c_raw);need(sha(Path(__file__).read_bytes())==c["local_inputs"]["reference.py"],"whole observer")
 a.output.mkdir(parents=True,exist_ok=False);cache=a.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache);bind,sources=common.source_capture(a.output)
 cases=load(HERE/"cases.py","memory_format_fixed_cases",c["local_inputs"]["cases.py"]);rows=cases.rows();need(len(rows)==c["cases"] and cases.digest(rows)==c["cases_sha256"],"whole frozen premeasurement corpus")
 for name,h in c["local_inputs"].items():bind(HERE/name,h)
 bind(HERE/"reference-contract.json",a.expected_contract_sha256);bind(COMMON,COMMON_SHA)
 strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","memory_format_strict",common.STRICT)
 custody=load(ROOT/"tests/pinned_reference_custody.py","memory_format_custody",common.CUSTODY)
 q=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","memory_format_inventory",common.HELPERS)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for path,raw in q.witness.source_inventory([common,strict,custody,q,cases,*list(sys.modules.values())]).items():need(bind(path,sha(raw))==raw,"whole actual source")
 original_observations=bind(Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-contiguous-memory-format-draft-v1/reference-v1/observations.jsonl"),"b6d5175f55e7e4fe6defa08e468d41a062a811aec647900e0b578526a39e2604")
 dump(a.output/"source-input-manifest.json",sources)
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache);counts=dict(success=0,rejected=0,backward=0)
 try:
  with a.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,a.output)
   with (a.output/"observations.jsonl").open("x") as f:
    for spec in rows:
     row=observe(torch,spec);f.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n")
     counts["success" if row["status"]=="SUCCESS" else "rejected"]+=1
     counts["backward"]+=2*int("gradient_second" in row)
   receipt=strict.finish_oracle(state,a.output)
  obs=(a.output/"observations.jsonl").read_bytes()
  old_rows=[json.loads(line) for line in original_observations.decode().splitlines()]
  new_rows=[json.loads(line) for line in obs.decode().splitlines()]
  metadata_snapshots=[0]
  def remove_only_two_new_fields(value):
   if isinstance(value,list):return [remove_only_two_new_fields(x) for x in value]
   if not isinstance(value,dict):return value
   if "is_view" in value or "base_is_none" in value:
    need(set(value)=={"shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf","grad_fn","physical_hex","logical_hex","contiguous","channels_last","is_view","base_is_none"},"exact original thirteen plus two actually observed metadata fields")
    need(type(value["is_view"]) is bool and type(value["base_is_none"]) is bool,"two observations are actual boolean values")
    metadata_snapshots[0]+=1
    return {k:v for k,v in value.items() if k not in ("is_view","base_is_none")}
   return {k:remove_only_two_new_fields(v) for k,v in value.items()}
  need(len(old_rows)==len(new_rows)==1428 and remove_only_two_new_fields(new_rows)==old_rows,"all original thirteen fields and complete original case dictionaries exactly unchanged")
  comparison=dict(schema="heptatorch.contiguous145.reference15.original13-comparison.v2",status="PASS_ALL_ORIGINAL_CASES_AND_FIELDS_UNCHANGED",cases=1428,
   original_observations_sha256=sha(original_observations),new_observations_sha256=sha(obs),actual_metadata_snapshots=metadata_snapshots[0],
   only_added_metadata_fields=["is_view","base_is_none"],candidate_or_inferred_values_used=False)
  dump(a.output/"original13-complete-comparison.json",comparison)
  report=dict(schema="heptatorch.tensor-contiguous-memory-format.reference15.v2",status="PASS_FIXED_REFERENCE_ONLY",cases=len(rows),counts=counts,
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
