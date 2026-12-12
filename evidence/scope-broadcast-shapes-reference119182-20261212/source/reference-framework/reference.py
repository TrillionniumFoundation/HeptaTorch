#!/usr/bin/env python3
"""Independent official fixed-wheel observations of every frozen broadcast-shape case."""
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
def product(shape):
 value=1
 for dimension in shape:value*=dimension
 return value
def domains(spec):
 left=spec["left_shape"];right=spec["right_shape"];ar=spec["left_rank_word"];br=spec["right_rank_word"]
 return dict(declared_rank_matches_arrays=ar==len(left)and br==len(right),declared_ranks_within_hia_limit=ar<=64 and br<=64,
  dimensions_within_signed64=all(x<=(1<<63)-1 for x in left+right),
  input_dimensions_within_tensor_limit=all(x<=262144 for x in left+right),
  input_numels_within_tensor_limit=product(left)<=16777216 and product(right)<=16777216,
  exact_input_numels=[product(left),product(right)])
def observe(torch,spec):
 # Actual arguments are the complete supplied shape arrays, without a signed cast,
 # rank-word truncation, synthetic padding, Tensor allocation, or candidate math.
 left=list(spec["left_shape"]);right=list(spec["right_shape"]);before=(left.copy(),right.copy())
 row=dict(spec=spec,input_domains=domains(spec),actual_public_api="torch.broadcast_shapes",
  supplied_rank_words_are_not_a_Torch_argument=True)
 try:
  out=torch.broadcast_shapes(left,right)
 except Exception as error:
  row.update(status="REJECTED",error=dict(module=type(error).__module__,type=type(error).__qualname__,
   message=str(error),args_repr=repr(error.args)))
 else:
  shape=list(out);need(type(out)is torch.Size and all(type(x)is int for x in shape),"actual concrete torch.Size")
  row.update(status="SUCCESS",output=shape,output_type="torch.Size",output_rank=len(shape),output_numel_exact=product(shape),
   output_tensor_domain=dict(rank_within_limit=len(shape)<=64,dimensions_within_limit=all(0<=x<=262144 for x in shape),
    numel_within_limit=product(shape)<=16777216),
   no_Tensor_created_by_observer=True)
 need((left,right)==before,"public broadcast_shapes changed input arrays")
 row["input_arrays_unchanged"]=True
 return row

def bind_installed_entrypoints(torch,c):
 public=torch.broadcast_shapes;internal=torch._refs._broadcast_shapes
 need(public is torch.functional.broadcast_shapes and not torch.jit.is_tracing(),"concrete eager fixed public entry")
 for function,label in((public,"public"),(internal,"internal")):
  info=c["entrypoint_sources"][label];path=Path(function.__code__.co_filename).resolve()
  need(str(path)==info["path"]and sha(path.read_bytes())==info["sha256"],"actual fixed entrypoint whole source "+label)
 return dict(public_module=public.__module__,public_qualname=public.__qualname__,internal_module=internal.__module__,
  internal_qualname=internal.__qualname__,tracing=False,symbolic_inputs=False,Tensor_allocation_requested=False)

def main(a):
 common=load(COMMON,"broadcast_shapes_reference_common",COMMON_SHA);common.runtime_guard()
 c_raw=(HERE/"reference-contract.json").read_bytes();need(sha(c_raw)==a.expected_contract_sha256,"fixed premeasurement contract")
 c=json.loads(c_raw);need(sha(Path(__file__).read_bytes())==c["local_inputs"]["reference.py"],"whole observer")
 a.output.mkdir(parents=True,exist_ok=False);cache=a.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache);bind,sources=common.source_capture(a.output)
 cases=load(HERE/"cases.py","broadcast_shapes_fixed_cases",c["local_inputs"]["cases.py"]);rows=cases.rows();need(len(rows)==c["cases"] and cases.digest(rows)==c["cases_sha256"],"whole frozen premeasurement corpus")
 original_rows=cases.original_rows();need(cases.digest(original_rows)==c["original_tuple_cases_sha256"],"complete original build_cases order and tuples")
 need([(tuple(s["left_shape"]),tuple(s["right_shape"]),s["left_rank_word"],s["right_rank_word"])for s in rows]==original_rows,"lossless original tuple inverse")
 for name,h in c["local_inputs"].items():bind(HERE/name,h)
 for path,h in c["absolute_inputs"].items():bind(Path(path),h)
 bind(HERE/"reference-contract.json",a.expected_contract_sha256);bind(COMMON,COMMON_SHA)
 strict=load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","is_set_to_strict",common.STRICT)
 custody=load(ROOT/"tests/pinned_reference_custody.py","is_set_to_custody",common.CUSTODY)
 q=load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","is_set_to_inventory",common.HELPERS)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for path,raw in q.witness.source_inventory([common,strict,custody,q,cases,*list(sys.modules.values())]).items():need(bind(path,sha(raw))==raw,"whole actual source")
 dump(a.output/"source-input-manifest.json",sources)
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache);counts=dict(success=0,rejected=0,query_calls=0,declared_rank_mismatch=0,declared_rank_outside_limit=0,dimensions_outside_signed64=0,output_outside_tensor_domain=0);errors={};entries=None
 try:
  with a.oracle_lock.open("a+b") as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,a.output);entries=bind_installed_entrypoints(torch,c)
   with (a.output/"observations.jsonl").open("x") as f:
    for spec in rows:
     row=observe(torch,spec);f.write(json.dumps(row,sort_keys=True,allow_nan=False)+"\n")
     counts["success" if row["status"]=="SUCCESS" else "rejected"]+=1
     counts["query_calls"]+=1;d=row["input_domains"]
     counts["declared_rank_mismatch"]+=int(not d["declared_rank_matches_arrays"]);counts["declared_rank_outside_limit"]+=int(not d["declared_ranks_within_hia_limit"])
     counts["dimensions_outside_signed64"]+=int(not d["dimensions_within_signed64"])
     if row["status"]=="SUCCESS":counts["output_outside_tensor_domain"]+=int(not all(row["output_tensor_domain"].values()))
     else:
      key=row["error"]["module"]+"."+row["error"]["type"];errors[key]=errors.get(key,0)+1
     if(spec["index"]+1)%10000==0:print(json.dumps(dict(stage="fixed-Torch-broadcast-shapes",completed=spec["index"]+1,total=len(rows))),flush=True)
   receipt=strict.finish_oracle(state,a.output)
  obs=(a.output/"observations.jsonl").read_bytes()
  report=dict(schema="heptatorch.rankn-broadcast-shapes.reference.v1",status="PASS_FIXED_REFERENCE_ONLY",cases=len(rows),counts=counts,
   source_contract_sha256=a.expected_contract_sha256,cases_sha256=c["cases_sha256"],original_tuple_cases_sha256=c["original_tuple_cases_sha256"],
   original_build_cases_model_sha256=c["local_inputs"]["source_cases_model.py"],observations=dict(bytes=len(obs),sha256=sha(obs)),custody=receipt,
   observed_exception_types=errors,entrypoints=entries,all_frozen_cases_observed=True,no_domain_filter=True,
   shape_only_observations_not_Tensor_or_numel_admission=True,supplied_rank_words_not_passed_to_Torch=True,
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
