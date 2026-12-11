#!/usr/bin/env python3
"""Additive return-reference observations preserving all forty fixed Saved-alias cases."""
import argparse,fcntl,hashlib,importlib.util,json,os,sys,traceback,warnings
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");ROOT=B/"HeptaTorch";SOURCE=ROOT/"tools/current_runtime/softmin_f32";HERE=Path(__file__).resolve().parent
OLD_OBSERVATIONS=B/"softmin-native-draft-v1/saved-alias-reference-execution-v1/observations.json"
OLD_OBSERVATIONS_SHA="027de67d8448031ab95d0009ef362959706ddaff3b64f5c5f3eef113f298230d"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
 if not x:raise AssertionError(m)
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def main(a):
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize and Path.cwd()==ROOT,"fixed isolated unoptimized runtime")
 raw=(HERE/"source-contract.json").read_bytes();need(sha(raw)==a.expected_contract_sha256,"frozen entire source contract");contract=json.loads(raw)
 for n,p in contract["inputs"].items():need(sha((HERE/n).read_bytes())==p,"entire premeasurement source "+n)
 need(sha((SOURCE/"reference-input-contract.json").read_bytes())==contract["original_reference_contract_sha256"],"fixed original full reference contract")
 old=json.loads((SOURCE/"reference-input-contract.json").read_bytes())
 for n,p in old["local_inputs"].items():need(sha((SOURCE/n).read_bytes())==p,"complete frozen softmin reference source "+n)
 sp=importlib.util.spec_from_file_location("softmin_alias_common",SOURCE/"common.py");common=importlib.util.module_from_spec(sp)
 exec(compile((SOURCE/"common.py").read_bytes(),str(SOURCE/"common.py"),"exec",dont_inherit=True,optimize=0),common.__dict__);common.runtime_guard()
 observer=common.load(SOURCE/"observe_reference.py","softmin_alias_fixed_observer",old["local_inputs"]["observe_reference.py"])
 helper=common.load(SOURCE/"tensor_reference_helpers.py","softmin_alias_fixed_helper",old["local_inputs"]["tensor_reference_helpers.py"])
 strict=common.load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","softmin_alias_strict",common.STRICT)
 custody=common.load(ROOT/"tests/pinned_reference_custody.py","softmin_alias_custody",common.CUSTODY)
 q=common.load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","softmin_alias_capture",common.HELPERS)
 cases=json.loads((HERE/"cases.json").read_bytes());need(len(cases)==40,"all premeasurement five geometries and eight roles")
 a.output.mkdir(parents=True,exist_ok=False);cache=a.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache)
 bind,sources=common.source_capture(a.output)
 for n,p in contract["inputs"].items():bind(HERE/n,p)
 bind(HERE/"source-contract.json",a.expected_contract_sha256)
 original_observations=bind(OLD_OBSERVATIONS,OLD_OBSERVATIONS_SHA)
 bind(SOURCE/"reference-input-contract.json",contract["original_reference_contract_sha256"])
 for n,p in old["local_inputs"].items():bind(SOURCE/n,p)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for p,body in q.witness.source_inventory([common,observer,helper,strict,custody,q,*list(sys.modules.values())]).items():need(bind(p,sha(body))==body,"complete executed source")
 common.dump(a.output/"source-input-manifest.json",sources);state=dict(strict=strict,custody=custody,sources=sources,cache=cache);results=[]
 try:
  with a.oracle_lock.open("a+b")as lock:
   fcntl.flock(lock,fcntl.LOCK_EX);torch=strict.start_oracle(state,a.output)
   capture=lambda t:None if t is None else observer.capture(torch,t)
   for spec in cases:
    x=helper.make(torch,spec["shape"],spec["strides"],spec["offset"],[0xc0000000,0xbf800000,0x80000000,0,0x3f800000,0x40000000],True)
    y=torch.nn.functional.softmin(x,dim=-1);alias=y.grad_fn._saved_result;other=y.grad_fn._saved_result
    seed=torch.ones_like(y)
    row=dict(specification=spec,initial=dict(x=capture(x),y=capture(y),alias=capture(alias),other=capture(other),
     alias_is_y=alias is y,aliases_same_tensor_object=alias is other,alias_same_grad_fn=alias.grad_fn is y.grad_fn,
     other_same_grad_fn=other.grad_fn is y.grad_fn,alias_graph=observer.graph(alias),y_graph=observer.graph(y)),
     events=[])
    def event(label,fn):
     try:
      value=fn()
      if label.startswith("gradient-") and isinstance(value,tuple):
       row.setdefault("return_reference_observations",{})[label]=dict(
        count=len(value),same_tensor_object_as_seed=[v is seed for v in value],
        same_storage_as_seed=[v.untyped_storage().data_ptr()==seed.untyped_storage().data_ptr() for v in value],
        same_version_as_seed=[v._version==seed._version for v in value],
        pairwise_same_tensor_object=[[u is v for v in value]for u in value],
        seed=capture(seed),requires_grad=[v.requires_grad for v in value])
      if isinstance(value,tuple):value=[capture(t)for t in value]
      elif isinstance(value,torch.Tensor):value=capture(value)
      row["events"].append(dict(label=label,status="success",value=value))
     except Exception as e:row["events"].append(dict(label=label,status="refusal",error=dict(type=type(e).__name__,message=str(e))))
    def gradients():
     with warnings.catch_warnings():
      warnings.simplefilter("ignore")
      return dict(root=capture(x.grad),y=capture(y.grad)if y is not None else None,alias=capture(alias.grad),other=capture(other.grad))
    role=spec["role"]
    if role=="shared-retain-hooks":
     y.retain_grad();alias.retain_grad();other.retain_grad()
     event("backward-original",lambda:y.backward(seed,retain_graph=True));row["after_original"]=gradients()
     event("backward-alias",lambda:alias.backward(seed));row["after_alias"]=gradients()
    elif role=="detach-only-alias":
     event("detach-alias-in-place",lambda:alias.detach_());row["after_detach"]=dict(y=capture(y),alias=capture(alias),other=capture(other),alias_graph=observer.graph(alias),y_graph=observer.graph(y))
     event("backward-detached-alias",lambda:alias.backward(seed));event("backward-original",lambda:y.backward(seed));row["after_original"]=gradients()
    elif role=="partial-target-alias":
     event("gradient-original-wrt-alias",lambda:torch.autograd.grad(y,alias,seed,retain_graph=True,allow_unused=True))
     event("gradient-alias-wrt-original",lambda:torch.autograd.grad(alias,y,seed,retain_graph=True,allow_unused=True))
     event("gradient-original-wrt-both-aliases",lambda:torch.autograd.grad(y,(alias,other),seed,retain_graph=True,allow_unused=True))
    elif role=="release-original":
     y=None
     event("surviving-alias-first",lambda:alias.backward(seed,retain_graph=True));row["after_first"]=gradients()
     event("other-alias-final",lambda:other.backward(seed));row["after_final"]=gradients()
     event("first-alias-after-shared-consumption",lambda:alias.backward(seed))
    elif role=="all-three-join":
     y.retain_grad();alias.retain_grad();other.retain_grad()
     joined=y+alias+other;row["joined"]=capture(joined)
     event("joined-backward",lambda:joined.backward(seed));row["after_join"]=gradients()
    elif role=="saved-getter-after-consumption":
     event("final-original",lambda:y.backward(seed))
     event("saved-getter-after-consumption",lambda:y.grad_fn._saved_result)
     event("held-alias-after-consumption",lambda:alias.backward(seed))
    elif role=="independent-requires-leaf-refusal":
     event("disable-nonleaf-alias",lambda:alias.requires_grad_(False))
     row["after_refusal"]=dict(y=capture(y),alias=capture(alias),other=capture(other))
     event("original-backward",lambda:y.backward(seed));row["after_original"]=gradients()
    elif role=="alias-no-grad-mutation":
     with torch.no_grad():alias.add_(1)
     row["after_mutation"]=dict(y=capture(y),alias=capture(alias),other=capture(other))
     event("original-version-refusal",lambda:y.backward(seed))
     event("other-version-refusal",lambda:other.backward(seed));row["after_refusals"]=gradients()
    else:raise AssertionError("undeclared role")
    if role=="partial-target-alias":
     out0,out1=torch.autograd.grad(y,(alias,other),seed,retain_graph=False,allow_unused=True)
     extra=dict(count=2,retain_graph=False,same_tensor_object_as_seed=[out0 is seed,out1 is seed],
      pairwise_same_tensor_object=out0 is out1,
      same_storage_as_seed=[out0.untyped_storage().data_ptr()==seed.untyped_storage().data_ptr(),
       out1.untyped_storage().data_ptr()==seed.untyped_storage().data_ptr()],
      leaf_grad_unchanged=x.grad is None,
      saved_after_identity_without_retain=capture(y.grad_fn._saved_result))
     out0=None;seed=None
     extra["surviving_result_after_first_result_and_seed_released"]=capture(out1)
     y.backward(out1)
     extra["leaf_gradient_after_actual_backward"]=capture(x.grad)
     try:y.grad_fn._saved_result;extra["saved_after_actual_backward"]="accessible"
     except Exception as error:extra["saved_after_actual_backward"]=dict(type=type(error).__name__,message=str(error))
     try:
      after=torch.autograd.grad(y,alias,out1,retain_graph=False,allow_unused=True)[0]
      extra["identity_after_actual_graph_consumption"]=dict(status="success",same_tensor_object_as_seed=after is out1,
       same_storage_as_seed=after.untyped_storage().data_ptr()==out1.untyped_storage().data_ptr(),value=capture(after))
     except Exception as error:
      extra["identity_after_actual_graph_consumption"]=dict(status="refusal",type=type(error).__name__,message=str(error))
     row["post_reference_ownership"]=extra
    results.append(row)
   receipt=strict.finish_oracle(state,a.output)
  restored=[{k:v for k,v in row.items()if k not in ("return_reference_observations","post_reference_ownership")}for row in results]
  need(restored==json.loads(original_observations),"all original forty observations preserved exactly")
  need(sum("post_reference_ownership"in row for row in results)==5,"all five exact targeted-alias geometries")
  common.dump(a.output/"restored-original-observations.json",restored)
  common.dump(a.output/"observations.json",results);common.dump(a.output/"cases.json",cases)
  report=dict(status="OBSERVED_ALL_FORTY_ORIGINALS_AND_FIVE_TARGETED_RETURN_REFERENCE_LIFETIMES_ONLY",cases=len(results),targeted_return_cases=5,original_observations_sha256=OLD_OBSERVATIONS_SHA,whole_original_observations_restored=True,source_contract_sha256=a.expected_contract_sha256,
   observations_sha256=sha((a.output/"observations.json").read_bytes()),source_input_manifest_sha256=sha((a.output/"source-input-manifest.json").read_bytes()),
   complete_original_custody=receipt,old_reference_unchanged=True,native_executed=False,compiler_executed=False,native_qualification=False)
  common.dump(a.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  error=traceback.format_exc();common.dump(a.output/"partial-observations.json",results);cleanup=None
  if"wheel"in state:
   try:cleanup=strict.finish_oracle(state,a.output)
   except BaseException:cleanup=traceback.format_exc()
  common.dump(a.output/"failure.json",dict(status="FAIL",traceback=error,complete_custody=cleanup,native_executed=False));raise
if __name__=="__main__":
 ap=argparse.ArgumentParser(description=__doc__)
 for n in("output","oracle-lock"):ap.add_argument("--"+n,type=lambda p:Path(p).resolve(),required=True)
 ap.add_argument("--expected-contract-sha256",required=True);os.environ.pop("HEPTA_RUNTIME_JOB_ID",None);main(ap.parse_args())
