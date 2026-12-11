#!/usr/bin/env python3
"""Fixed complete softmin composition, graph, SavedTensor and lifecycle reference."""
import argparse,fcntl,hashlib,importlib.util,inspect,json,math,os,sys,traceback,warnings
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,message):
 if not ok:raise AssertionError(message)
def capture(torch,tensor):
 # Public physical metadata only. is_leaf/grad_fn have their own explicit operation.
 return dict(metadata=dict(shape=list(tensor.shape),strides=list(tensor.stride()),offset=tensor.storage_offset(),
  version=tensor._version,dtype=str(tensor.dtype),requires_grad=tensor.requires_grad),
  words=[v&0xffffffff for v in tensor.detach().contiguous().reshape(-1).view(torch.int32).tolist()])
def graph(tensor):
 seen={}
 def visit(fn):
  if fn is None:return None
  key=id(fn)
  if key in seen:return dict(alias=seen[key])
  serial=len(seen);seen[key]=serial
  row=dict(id=serial,name=type(fn).__name__)
  row["next_functions"]=[dict(output_nr=int(nr),node=visit(parent))for parent,nr in fn.next_functions]
  return row
 return dict(is_leaf=tensor.is_leaf,root=visit(tensor.grad_fn))
def trace_forward(torch,function):
 from torch.utils._python_dispatch import TorchDispatchMode
 events=[]
 class Trace(TorchDispatchMode):
  def __torch_dispatch__(self,func,types,args=(),kwargs=None):
   events.append(str(func));return func(*args,**({}if kwargs is None else kwargs))
 with Trace():result=function()
 return result,events
def observe_matrix(torch,row,helper):
 x=helper.make(torch,row["shape"],row["strides"],row["offset"],row["input_words"],row["requires_grad"])
 other=helper.make(torch,row["shape"],row["strides"],row["offset"],row["input_words"],row["requires_grad"])
 seed=helper.make(torch,row["shape"],row["seed_strides"],row["seed_offset"],row["seed_words"])
 result=dict(specification=row,input=capture(torch,x),seed=capture(torch,seed))
 trace=[];other_trace=[];negative=None
 def traced(function,events):
  from torch.utils._python_dispatch import TorchDispatchMode
  class Trace(TorchDispatchMode):
   def __torch_dispatch__(self,func,types,args=(),kwargs=None):
    events.append(str(func));return func(*args,**({}if kwargs is None else kwargs))
  with Trace():return function()
 def explicit():
  nonlocal negative
  negative=-other
  return negative.softmax(row["dimension"])
 error1=error2=None
 try:y=traced(lambda:torch.nn.functional.softmin(x,dim=row["dimension"]),trace)
 except Exception as e:error1=dict(type=type(e).__name__,message=str(e))
 try:z=traced(explicit,other_trace)
 except Exception as e:error2=dict(type=type(e).__name__,message=str(e))
 result.update(forward_dispatch=trace,explicit_forward_dispatch=other_trace)
 need(trace==other_trace,"whole actual softmin and explicit neg/softmax forward dispatch")
 need(len(trace)>=2 and trace[0]=="aten.neg.default" and trace[1]=="aten._softmax.default","neg executes before softmax dimension validation")
 result["negative_intermediate"]=capture(torch,negative)
 if error1 is not None or error2 is not None:
  need(error1==error2 and row["expected_forward"]=="refusal","same full dimension refusal after neg")
  result.update(status="OBSERVED_REFERENCE_REFUSAL",error=error1,input_after=capture(torch,x),seed_after=capture(torch,seed))
  need(result["input_after"]==result["input"] and result["seed_after"]==result["seed"],"failed forward preserves public input and seed")
  return result
 need(row["expected_forward"]=="success","declared forward success")
 result["output"]=capture(torch,y);result["explicit_output"]=capture(torch,z)
 need(result["output"]==result["explicit_output"],"all output F32 words and physical metadata equal exact composite")
 result["public_graph"]=graph(y);result["explicit_graph"]=graph(z)
 need(result["public_graph"]==result["explicit_graph"],"exact public grad_fn and complete next_functions topology")
 if row["requires_grad"]:
  need(result["public_graph"]["root"]["name"]=="SoftmaxBackward0" and
   result["public_graph"]["root"]["next_functions"][0]["node"]["name"]=="NegBackward0",
   "actual SoftmaxBackward0 then NegBackward0; no synthetic SoftminBackward")
  saved=y.grad_fn._saved_result;result["saved_result"]=capture(torch,saved)
  result["saved_dimension"]=int(y.grad_fn._saved_dim)
  result["saved_result_shares_output_storage"]=saved.untyped_storage().data_ptr()==y.untyped_storage().data_ptr()
  need(result["saved_result"]==result["output"] and result["saved_result_shares_output_storage"],"complete actual output SavedTensor alias")
  g1=torch.autograd.grad(y,x,seed,retain_graph=True)[0]
  g2=torch.autograd.grad(z,other,seed,retain_graph=True)[0]
  result["direct_gradient"]=capture(torch,g1)
  need(result["direct_gradient"]==capture(torch,g2),"complete direct derivative equals neg after softmax backward")
  y.backward(seed,retain_graph=True);z.backward(seed,retain_graph=True)
  result["leaf_first"]=capture(torch,x.grad);held=x.grad
  need(result["leaf_first"]==capture(torch,other.grad),"complete first accumulated gradient words/layout/version")
  first_storage=held.untyped_storage().data_ptr()
  y.backward(seed);z.backward(seed)
  result["leaf_second"]=capture(torch,x.grad);result["held_first_after_second"]=capture(torch,held)
  result["same_public_gradient_object"]=x.grad is held
  result["same_gradient_storage"]=x.grad.untyped_storage().data_ptr()==first_storage
  need(result["leaf_second"]==capture(torch,other.grad),"complete second accumulated gradient words/layout/version")
  need(result["held_first_after_second"]==result["leaf_second"] and result["same_public_gradient_object"] and
   result["same_gradient_storage"],"old held first gradient aliases complete second accumulation")
 else:
  need(y.grad_fn is None and not y.requires_grad and y.is_leaf,"exact no-autograd result")
 result["input_after"]=capture(torch,x);result["seed_after"]=capture(torch,seed)
 need(result["input_after"]==result["input"] and result["seed_after"]==result["seed"],"all successful backprop preserves input and seed")
 result.update(status="OBSERVED_SUCCESS",entire_explicit_composite_equal=True)
 return result
def observe_lifecycle(torch,row,helper):
 shape=row["shape"];strides=row["strides"];offset=row["offset"]
 count=math.prod(shape);span=max(1,offset+1+(sum((d-1)*s for d,s in zip(shape,strides))if count else 0))
 root=helper.make(torch,[span],[1],0,row["input_words"],True)
 view=torch.as_strided(root,tuple(shape),tuple(strides),offset);view.retain_grad()
 seed=helper.make(torch,shape,row["seed_strides"],row["seed_offset"],row["seed_words"])
 role=row["kind"];result=dict(specification=row,root=capture(torch,root),input=capture(torch,view),seed=capture(torch,seed),events=[])
 if role=="no-grad":
  with torch.no_grad():y=torch.nn.functional.softmin(view,dim=row["dimension"])
 else:y=torch.nn.functional.softmin(view,dim=row["dimension"])
 result["output"]=capture(torch,y);result["initial_graph"]=graph(y)
 saved=None if y.grad_fn is None else y.grad_fn._saved_result
 if saved is not None:
  result["saved_result"]=capture(torch,saved)
  result["saved_output_same_storage"]=saved.untyped_storage().data_ptr()==y.untyped_storage().data_ptr()
 def snap():
  with warnings.catch_warnings(record=True)as warning_rows:
   warnings.simplefilter("always")
   gradient=None if view is None or view.grad is None else capture(torch,view.grad)
  return dict(root=capture(torch,root),root_gradient=None if root.grad is None else capture(torch,root.grad),
   retained_gradient=gradient,seed=capture(torch,seed),warnings=[dict(type=type(w.message).__name__,message=str(w.message))for w in warning_rows])
 def run(label,fn,expected):
  before=snap()
  try:fn();event=dict(label=label,status="success")
  except Exception as e:event=dict(label=label,status="refusal",error=dict(type=type(e).__name__,message=str(e)))
  event.update(before=before,after=snap());result["events"].append(event)
  need(event["status"]==expected,"actual lifecycle phase: "+label+" / "+role)
  return event
 if role in("input-version","metadata-after-input-mutation","gradfn-after-input-mutation","same-view-reforward"):
  with torch.no_grad():root.add_(1)
  result["mutated_root"]=capture(torch,root)
  if role=="metadata-after-input-mutation":result["metadata_read_after_mutation"]=capture(torch,view)
  if role=="gradfn-after-input-mutation":result["explicit_gradfn_after_mutation"]=graph(view)
  if role=="same-view-reforward":
   newer=torch.nn.functional.softmin(view,dim=row["dimension"])
   result["new_output"]=capture(torch,newer);result["new_graph"]=graph(newer)
   run("old-output-after-same-view-reforward",lambda:y.backward(seed,retain_graph=True),"success")
   run("new-output-backward",lambda:newer.backward(seed),"success")
  else:run("old-output-after-input-mutation",lambda:y.backward(seed),"success")
 elif role in("output-version","saved-result-version"):
  target=y if role=="output-version"else saved
  with torch.no_grad():target.add_(1)
  result["mutated_output"]=capture(torch,y);result["mutated_saved"]=capture(torch,saved)
  run("saved-output-version-refusal",lambda:y.backward(seed),"refusal")
  need(root.grad is None and view.grad is None,"first saved-version refusal does not publish partial gradients")
 elif role=="retained-repeat":
  run("first-retained-backward",lambda:y.backward(seed,retain_graph=True),"success")
  old_root=root.grad;old_view=view.grad
  run("second-retained-backward",lambda:y.backward(seed,retain_graph=True),"success")
  result["held_first_root_gradient"]=capture(torch,old_root);result["held_first_view_gradient"]=capture(torch,old_view)
  result["root_gradient_identity_preserved"]=root.grad is old_root
  result["view_gradient_identity_preserved"]=view.grad is old_view
  run("third-final-backward",lambda:y.backward(seed),"success")
 elif role=="freed-graph":
  run("first-final-backward",lambda:y.backward(seed),"success")
  run("freed-SavedTensor-refusal",lambda:y.backward(seed),"refusal")
 elif role=="release-input":
  view=None
  run("backward-after-public-input-release",lambda:y.backward(seed),"success")
 elif role=="release-output-saved":
  y=None
  run("backward-through-surviving-Saved-output-alias",lambda:saved.backward(seed),"success")
 elif role=="no-grad":
  need(saved is None and not y.requires_grad,"no-grad output has no saved graph")
  run("no-grad-backward-refusal",lambda:y.backward(seed),"refusal")
 else:raise AssertionError("undeclared lifecycle role")
 result["final"]=snap();result["status"]="OBSERVED_COMPLETE_LIFECYCLE"
 return result
def main(args):
 need(sys.version_info[:2]==(3,12)and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.optimize,
  "fixed unoptimized isolated CPython3.12")
 need("torch"not in sys.modules and Path.cwd()==ROOT,"fresh reference process in exact repository")
 need(sha(Path(__file__).read_bytes())==args.expected_checker_sha256,"entire premeasurement observer")
 raw=(HERE/"reference-input-contract.json").read_bytes();need(sha(raw)==args.expected_contract_sha256,"complete frozen reference contract")
 contract=json.loads(raw)
 for n,pin in contract["local_inputs"].items():need(sha((HERE/n).read_bytes())==pin,"frozen source "+n)
 p=HERE/"common.py";spec=importlib.util.spec_from_file_location("softmin_reference_common",p);common=importlib.util.module_from_spec(spec)
 exec(compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0),common.__dict__);common.runtime_guard()
 need(contract["shared_sources"]==common.FIXED,"all original fixed strict sources")
 cases=common.load(HERE/"reference_cases.py","softmin_frozen_cases",contract["local_inputs"]["reference_cases.py"])
 helper=common.load(HERE/"tensor_reference_helpers.py","softmin_original_physical_reference_helpers",contract["local_inputs"]["tensor_reference_helpers.py"])
 rows=cases.specifications();life=cases.lifecycle_specifications()
 protocol=common.load(HERE/"reference_protocol.py","softmin_complete_premeasurement_protocol",contract["local_inputs"]["reference_protocol.py"])
 protocol.verify(contract,lambda n:(HERE/n).read_bytes(),common.FIXED,cases.summary(),cases.digest(rows),cases.digest(life))
 need(cases.summary()==contract["matrix"] and cases.digest(rows)==contract["cases_sha256"] and
  cases.digest(life)==contract["lifecycle_sha256"],"entire frozen case order, parameters and denominator")
 args.output.mkdir(parents=True,exist_ok=False);cache=args.output/"NO_BYTECODE_CACHE";sys.pycache_prefix=str(cache)
 bind,sources=common.source_capture(args.output)
 for n,pin in contract["local_inputs"].items():bind(HERE/n,pin)
 bind(HERE/"reference-input-contract.json",args.expected_contract_sha256)
 strict=common.load(ROOT/"tools/current_runtime/parameterized_elu_layout_f32/qualify.py","softmin_original_strict",common.STRICT)
 custody=common.load(ROOT/"tests/pinned_reference_custody.py","softmin_original_custody",common.CUSTODY)
 q=common.load(ROOT/"tools/current_runtime/empty_saved_view_lifetime/qualify.py","softmin_original_source_inventory",common.HELPERS)
 bind(ROOT/"tests/pytorch_oracle.py",strict.ORACLE);bind(ROOT/"compatibility/pytorch-oracle-lock.json",strict.LOCK)
 for path,data in q.witness.source_inventory([common,cases,helper,strict,custody,q,*list(sys.modules.values())]).items():
  need(bind(path,sha(data))==data,"complete original source capture")
 common.dump(args.output/"source-input-manifest.json",sources)
 common.dump(args.output/"cases.json",rows);common.dump(args.output/"lifecycle-cases.json",life)
 state=dict(strict=strict,custody=custody,sources=sources,cache=cache);observed=[];lifetimes=[]
 try:
  with args.oracle_lock.open("a+b")as lock:
   fcntl.flock(lock,fcntl.LOCK_EX)
   torch=strict.start_oracle(state,args.output)
   need(torch.backends.mkldnn.enabled is False,"original fixed backend")
   functional_source=inspect.getsource(torch.nn.functional.softmin).encode()
   (args.output/"actual-fixed-torch-softmin.py").write_bytes(functional_source)
   for index,row in enumerate(rows):
    observed.append(observe_matrix(torch,row,helper))
    if(index+1)%128==0:strict.progress(args.output,"softmin-reference-matrix",completed=index+1,total=len(rows))
   for row in life:lifetimes.append(observe_lifecycle(torch,row,helper))
   receipt=strict.finish_oracle(state,args.output)
  common.dump(args.output/"observations.json",observed);common.dump(args.output/"lifecycle-observations.json",lifetimes)
  counts={}
  for row in observed:counts[row["status"]]=counts.get(row["status"],0)+1
  report=dict(schema="heptatorch.softmin-f32.fixed-composition-reference.v1",
   status="PASS_COMPLETE_FIXED_REFERENCE_WORDS_LAYOUT_GRAD_FN_SAVED_AND_LIFECYCLE_ONLY",
   matrix=contract["matrix"],cases=len(observed),lifecycle_cases=len(lifetimes),observed_counts=counts,
   complete_softmin_and_neg_softmax_composition_compared=True,public_graph_topology_compared=True,
   no_synthetic_SoftminBackward=True,dimension_refusal_after_actual_neg_dispatch=True,
   original_eleven_and_complete12567_before_after=receipt,exact_raw_F32_words=True,
   source_contract_sha256=args.expected_contract_sha256,observer_sha256=args.expected_checker_sha256,
   actual_functional_source_sha256=sha(functional_source),
   outputs={n:sha((args.output/n).read_bytes())for n in("cases.json","lifecycle-cases.json","observations.json","lifecycle-observations.json","source-input-manifest.json")},
   native_executed=False,compiler_executed=False,native_qualification=False,allocation_refusal_qualification=False,
   target_commit="31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457",target_and_oracle_globally_equivalent=False)
  common.dump(args.output/"report.json",report);print(json.dumps(report,sort_keys=True),flush=True)
 except BaseException:
  common.dump(args.output/"partial-observations.json",observed);common.dump(args.output/"partial-lifecycle-observations.json",lifetimes)
  error=traceback.format_exc();cleanup=None
  if"wheel"in state:
   try:cleanup=strict.finish_oracle(state,args.output)
   except BaseException:cleanup=traceback.format_exc()
  common.dump(args.output/"failure.json",dict(status="FAIL_FIXED_SOFTMIN_REFERENCE",traceback=error,completed_cases=len(observed),
   completed_lifecycle_cases=len(lifetimes),final_custody=cleanup,native_executed=False))
  raise
if __name__=="__main__":
 ap=argparse.ArgumentParser(description=__doc__)
 for n in("oracle-lock","output"):ap.add_argument("--"+n,type=lambda p:Path(p).resolve(),required=True)
 for n in("expected-checker-sha256","expected-contract-sha256"):ap.add_argument("--"+n,required=True)
 # Runtime job bookkeeping is not part of the qualification environment.
 os.environ.pop("HEPTA_RUNTIME_JOB_ID",None)
 main(ap.parse_args())
