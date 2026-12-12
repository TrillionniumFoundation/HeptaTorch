#!/usr/bin/env python3
"""Independent fixed-wheel clone observations; no HIA execution or candidate-derived expectations."""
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
  physical_hex=raw.hex(),logical_hex=logical.hex(),contiguous=x.is_contiguous(),channels_last=x.is_contiguous(memory_format=__import__("torch").channels_last),\
  is_view=x._is_view(),base_is_none=x._base is None)
def observe(torch,spec):
 raw=bytearray.fromhex(spec["physical_hex"]);dt=getattr(torch,spec["dtype_name"]);root=torch.frombuffer(raw,dtype=dt)
 x=torch.as_strided(root,spec["shape"],spec["strides"],spec["offset"]).detach().requires_grad_(spec["requires_grad"])
 before=snapshot(x);fmt=spec["memory_format"];formats=[torch.contiguous_format,torch.preserve_format,torch.channels_last,torch.channels_last_3d]
 row=dict(spec=spec,before=before)
 try:y=x.clone() if fmt=="none" else x.clone(memory_format=formats[fmt])
 except RuntimeError as e:
  row.update(status="REJECTED",error_type=type(e).__name__,message=str(e));need(snapshot(x)==before,"rejected clone leaves input unchanged");return row
 row.update(status="SUCCESS",output=snapshot(y),same_tensor=y is x,same_storage=y.untyped_storage()._cdata==x.untyped_storage()._cdata)
 need(not row["same_tensor"] and not row["same_storage"],"clone has distinct Tensor and Storage")
 if spec["requires_grad"]:
  count=max(1,x.numel());seed_raw=b"".join(v.to_bytes(4,"little") for v in ([0x3f800000,0xc0000000,0,0x80000000,0x3f000000]*((count+4)//5))[:count])
  gr=torch.frombuffer(bytearray(seed_raw),dtype=torch.float32);g=gr[:x.numel()].reshape(spec["shape"])
  row["seed"]=snapshot(g);y.backward(g,retain_graph=True);first=x.grad;row["gradient_first"]=snapshot(first)
  y.backward(g);row["gradient_second"]=snapshot(x.grad);row["same_gradient_tensor"]=x.grad is first
 need(snapshot(x)==before,"copy and backward leave input physical value/metadata unchanged")
 row["input_after"]=snapshot(x)
 with torch.no_grad():y.fill_(2)
 row["output_after_mutation"]=snapshot(y);row["input_after_output_mutation"]=snapshot(x)
 need(snapshot(x)==before,"output mutation independent Storage and Version")
 return row
ORIGINAL_OBSERVATIONS=Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-memory-format-clone1305-reference-v1/observations.jsonl")
ORIGINAL_OBSERVATIONS_SHA="954e995b1f16ad32873a6ba7da3245f7005eb03cafd1154b0071b9240b596a3b"
ORIGINAL_REPORT=Path("/home/qq/heptatorch-work/20261210-96be4b2d/tensor-memory-format-clone1305-reference-v1/report.json")
ORIGINAL_REPORT_SHA="d5c62f5f49730aaf6246fc491c02d1788eb5254480c03d921640809e5abbb01e"
OLD_FIELDS=frozenset(("shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf","grad_fn","physical_hex","logical_hex","contiguous","channels_last"))
APPENDED_FIELDS=frozenset(("is_view","base_is_none"))
SNAPSHOTS=("before","output","seed","gradient_first","gradient_second","input_after","output_after_mutation","input_after_output_mutation")
def original_row_check(row,old):
 projected=dict(row);checked=0
 for key in SNAPSHOTS:
  if key in row:
   value=row[key];need(type(value) is dict and set(value)==OLD_FIELDS|APPENDED_FIELDS,"all original thirteen plus two actual fields "+key)
   need(all(type(value[n]) is bool for n in APPENDED_FIELDS),"actual boolean observations "+key)
   projected[key]={n:v for n,v in value.items() if n not in APPENDED_FIELDS};checked+=1
 need(projected==old,"complete original row unchanged at "+str(row["spec"]["index"]))
 return checked
def original_module_inverse():
 d=json.loads((HERE/"derivation.json").read_bytes());actual=Path(__file__).read_bytes()
 need(sha(actual)==d["derived_sha256"],"derived complete observer identity")
 restored=actual
 for change in reversed(d["edits"]):
  before=change["before"].encode();after=change["after"].encode()
  need(restored.count(after)==1,"unique complete inverse anchor")
  restored=restored.replace(after,before,1)
 original=(HERE/"origin/reference.py").read_bytes()
 need(restored==original and sha(original)=="944d656be831888b8039d2a600a7c605af654f0890002f9a9781c8081e6a2050","whole original observer byte inverse")
 need((HERE/"cases.py").read_bytes()==(HERE/"origin/cases.py").read_bytes(),"whole original cases identical")
 need(sha((HERE/"origin/reference-contract.json").read_bytes())=="e1b487e04a065d0d704dc42e56cd08ff29e8283a4a67a8a530600995ad970a3a","whole original premeasurement contract")
 return d
def main(a):
 common=load(COMMON,"memory_format_reference_common",COMMON_SHA);common.runtime_guard()
 c_raw=(HERE/"reference-contract.json").read_bytes();need(sha(c_raw)==a.expected_contract_sha256,"fixed premeasurement contract")
 c=json.loads(c_raw);need(sha(Path(__file__).read_bytes())==c["local_inputs"]["reference.py"],"whole observer")
 a.output.mkdir(parents=True,exist_ok=False);cache=a.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache);bind,sources=common.source_capture(a.output)
 cases=load(HERE/"cases.py","memory_format_fixed_cases",c["local_inputs"]["cases.py"]);rows=cases.rows();need(len(rows)==c["cases"] and cases.digest(rows)==c["cases_sha256"],"whole frozen premeasurement corpus")
 for name,h in c["local_inputs"].items():bind(HERE/name,h)
 bind(HERE/"reference-contract.json",a.expected_contract_sha256);bind(COMMON,COMMON_SHA)
 original_module_inverse();old_raw=bind(ORIGINAL_OBSERVATIONS,ORIGINAL_OBSERVATIONS_SHA);old_rows=[json.loads(x) for x in old_raw.splitlines()]
 old_report=json.loads(bind(ORIGINAL_REPORT,ORIGINAL_REPORT_SHA));need(len(old_rows)==len(rows) and all(x["spec"]==s for x,s in zip(old_rows,rows)),"exact original1190 row order and corpus")
 strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","memory_format_strict",common.STRICT)
 custody=load(ROOT/"tests/pinned_reference_custody.py","memory_format_custody",common.CUSTODY)
 q=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","memory_format_inventory",common.HELPERS)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for path,raw in q.witness.source_inventory([common,strict,custody,q,cases,*list(sys.modules.values())]).items():need(bind(path,sha(raw))==raw,"whole actual source")
 dump(a.output/"source-input-manifest.json",sources)
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache);counts=dict(success=0,rejected=0,backward=0);appended_snapshots=0
 try:
  with a.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,a.output)
   with (a.output/"observations.jsonl").open("x") as f:
    for spec in rows:
     row=observe(torch,spec);appended_snapshots+=original_row_check(row,old_rows[spec["index"]]);f.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n")
     counts["success" if row["status"]=="SUCCESS" else "rejected"]+=1
     counts["backward"]+=2*int("gradient_second" in row)
   receipt=strict.finish_oracle(state,a.output)
  obs=(a.output/"observations.jsonl").read_bytes()
  need(counts==old_report["counts"]==dict(success=840,rejected=350,backward=240) and appended_snapshots==4910,"all original outcomes plus exact snapshot census")
  report=dict(schema="heptatorch.tensor-clone-memory-format.view-fields-reference.v1",status="PASS_FIXED_REFERENCE_AND_TWO_ACTUAL_VIEW_FIELDS_ONLY",cases=len(rows),counts=counts,
   original_observations_sha256=ORIGINAL_OBSERVATIONS_SHA,original_report_sha256=ORIGINAL_REPORT_SHA,original_thirteen_fields_equal=True,appended_fields=sorted(APPENDED_FIELDS),appended_snapshots=appended_snapshots,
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
