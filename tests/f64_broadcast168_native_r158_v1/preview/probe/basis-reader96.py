"""All96 literal observations and the entire unchanged physical Oracle custody."""
import gzip,json
from pathlib import Path
import binding,cases,model,derive

STATE_KEYS={"left","right","target","left_gradient","right_gradient","target_gradient"}
def clean(value):
 binding.need(value is not None and set(value)=={"snapshot","identity","raw_version_before_snapshot","raw_version_after_snapshot"},"whole literal raw reference value")
 binding.need(value["raw_version_before_snapshot"]==value["raw_version_after_snapshot"]==value["snapshot"]["version"]==value["identity"]["version"],"unmodified actual Version observations")
 result={k:value[k] for k in ("snapshot","identity")};model.reference_value(result);return result

def same_object(left,right):
 return all(left["identity"][k]==right["identity"][k] for k in ("tensor_impl","storage_impl","tensor_data_ptr","storage_data_ptr"))

def validate_rows(rows,observed):
 binding.need(len(rows)==len(observed)==96 and cases.digest(rows)==cases.POPULATION_SHA256,"entire original fixed96 population")
 totals=dict(events=0,backwards=0,errors=0,mutations=0)
 for sample,row in zip(rows,observed):
  binding.need(set(row)=={"id","input_sha256","scope","initial","results","calls","held_seeds_before","held_seeds_after","held_gradient_creation","held_gradients_after","final","final_surviving_graph","actual_forward_calls","actual_backward_calls","actual_mutation_calls","actual_Torch_executed","native_executed","expected_gradient_values_versions_layouts_calculated_by_host"},"every original observation field retained")
  binding.need(row["id"]==sample["id"] and row["scope"]==sample["scope"] and row["input_sha256"]==cases.digest(sample) and row["calls"]==len(sample["actions"]) and row["actual_Torch_executed"] is True and row["native_executed"] is False and row["expected_gradient_values_versions_layouts_calculated_by_host"] is False,"exact actual-only case identity")
  binding.need(row["actual_forward_calls"]==1 and row["actual_backward_calls"]==sum(a.startswith("backward_") for a in sample["actions"]) and row["actual_mutation_calls"]==sum(a.startswith("mutate_") for a in sample["actions"]),"complete actual operation census")
  binding.need(set(row["initial"])==STATE_KEYS and all(row["initial"][k] is None for k in ("left_gradient","right_gradient","target_gradient")),"whole initial graph and empty gradients")
  for i,label in enumerate(("left","right")):
   value=clean(row["initial"][label]);s=value["snapshot"];r=sample["tensors"][i]
   binding.need(all(s[k]==r[k] for k in ("shape","strides","offset","physical_hex")) and s["version"]==0 and value["identity"]["is_leaf"] and value["identity"]["requires_grad"]==sample["requires_grad"][i],"every original literal operand bit and geometry")
  target=clean(row["initial"]["target"])
  binding.need(target["identity"]["grad_fn"]=={"add":"AddBackward0","mul":"MulBackward0"}[sample["operation"]] and target["identity"]["retains_grad"]==sample["retained"] and all(target["identity"]["storage_impl"]!=row["initial"][k]["identity"]["storage_impl"] for k in ("left","right")),"actual independent binary graph and retained flag")
  binding.need(row["held_seeds_before"]==row["held_seeds_after"] and len(row["held_seeds_before"])==3,"all three complete actual seed objects unchanged")
  for value in row["held_seeds_before"]:clean(value)
  previous=row["initial"];public=[True,True];seen={};created=[];errors=0
  binding.need([e["action"] for e in row["results"]]==sample["actions"],"complete frozen actual event order")
  for index,event in enumerate(row["results"]):
   action=event["action"]
   binding.need(event["status"] in ("success","error") and event["before"]==previous and event["public_variables_before"]==public,"whole actual cross-event continuity")
   for side in ("before","after"):
    binding.need(set(event[side])==STATE_KEYS,"all six complete source/target/gradient observations")
    for value in event[side].values():
     if value is not None:clean(value)
   binding.need(event["before"]["target"]==event["after"]["target"]==row["initial"]["target"],"whole original target remains unchanged")
   if action.startswith("release_"):
    binding.need(event["status"]=="success" and event["actual_Torch_operator_calls"]==0,"actual public-variable release event")
    if action in ("release_left","release_both"):public[0]=False
    if action in ("release_right","release_both"):public[1]=False
    binding.need(event["before"]==event["after"],"complete differentiable graph survives source Python release")
   elif action.startswith("mutate_"):
    at=0 if action=="mutate_left" else 1;label=("left","right")[at]
    binding.need(event["status"]=="success" and event["side"]==at and event["fill_value"]==1.25 and event["actual_Torch_operator_calls"]==1,"declared actual no_grad fill mutation")
    before,after=event["before"][label],event["after"][label]
    binding.need(same_object(before,after) and after["snapshot"]["version"]==before["snapshot"]["version"]+1,"actual same object and one mutation Version increment")
    for key in STATE_KEYS-{label}:
     if sample["shared_parent"] and key in ("left","right"):continue
     binding.need(event["before"][key]==event["after"][key],"all unrelated complete observations unchanged by mutation")
   else:
    binding.need(action.startswith("backward_") and event["actual_Torch_operator_calls"]==1 and event["create_graph"] is False,"literal actual backward")
    seed_index=1 if action in ("backward_saved_error","backward_freed_error") else (0 if action=="backward_free" else int(action.rsplit("_",1)[1]))
    retain=action not in ("backward_saved_error","backward_freed_error","backward_free") and seed_index<2
    binding.need(event["seed_index"]==seed_index and event["retain_graph"]==retain,"all original actual seed and retain_graph choices")
    binding.need(all(event["before"][k]==event["after"][k] for k in ("left","right")),"backward leaves both entire operands unchanged")
    if event["status"]=="error":
     errors+=1
     binding.need(not sample["retained"] and event["exception_type"]=="RuntimeError" and event["before"]==event["after"],"actual no-hook genuine error and complete unchanged state")
     if action=="backward_saved_error":binding.need("modified by an inplace operation" in event["message"],"actual Saved-version error text")
     else:binding.need(action=="backward_freed_error" and "backward through the graph a second time" in event["message"],"actual freed-Saved error text")
    else:
     for at,label in enumerate(("left_gradient","right_gradient","target_gradient")):
      value=event["after"][label];enabled=sample["requires_grad"][at] if at<2 else sample["retained"]
      binding.need((value is not None)==enabled,"all selected actual gradient bindings")
      if value is not None:
       identity=value["identity"]["tensor_impl"]
       if identity not in seen:seen[identity]=value;created.append(dict(event=index,label=label,first=value))
   if sample["shared_parent"]:
    binding.need(event["after"]["left"]==event["after"]["right"] and event["after"]["left_gradient"]==event["after"]["right_gradient"],"both graph edges resolve to the same actual leaf and gradient")
   binding.need(event["public_variables_after"]==public,"exact actual variable lifetime")
   previous=event["after"]
  binding.need(errors==sample["error_events"] and row["final"]==previous and row["held_gradient_creation"]==created,"every genuine error and every first held gradient in actual order")
  binding.need(len(row["held_gradients_after"])==len(created),"whole held gradient population")
  for first,last in zip(created,row["held_gradients_after"]):
   clean(last);binding.need(same_object(first["first"],last),"actual held gradient cannot change TensorImpl or Storage identity")
  surviving=row["final_surviving_graph"]
  binding.need(set(surviving)==STATE_KEYS,"complete final surviving graph")
  for k in STATE_KEYS:
   value=surviving[k]
   if value is not None:clean(value)
   if k in ("left","right") and not sample["requires_grad"][("left","right").index(k)]:binding.need(value is None,"released noAD Python source has no AccumulateGrad edge")
   else:binding.need(value==previous[k],"every final graph/gradient object survives source Python releases")
  totals["events"]+=len(row["results"]);totals["backwards"]+=row["actual_backward_calls"];totals["errors"]+=errors;totals["mutations"]+=row["actual_mutation_calls"]
 binding.need((totals["events"],totals["backwards"],totals["errors"])==(294,270,12),"all96 complete actual reference counts")
 return totals

ORIGINAL=binding.ROOT/"tests/f64_clone_autograd_smoke_v1/reader.py"
raw=binding.read(ORIGINAL,"436a047bf32fe716b37733e25fc5c3e745d79ae1f7b8f805c04669d22ce99d08")
text=raw.decode();start=text.index("    for sample,row in zip(rows,observed):");end=text.index("    census=",start)
edits=[
 ('"heptatorch.f64-clone-smoke.reference.v1"','"heptatorch.f64-binary-ad.reference.v1"',1),
 ('==[2,8,8,0]','==[96,294,282,12]',1),
 ('len(lines)==2','len(lines)==96',1),
 ('("cases.py","reference.py","collect_reference.py","inputs-lock.json")','("cases.py","cases.json","reference.py","collect_reference.py","inputs-lock.json")',1),
 (text[start:end],"    validate_rows(rows,observed)\n",1),
 ('actual_cases=2,actual_events=8,actual_backward_calls=6','actual_cases=96,actual_events=294,actual_backward_calls=270',1)]
source,DERIVATION=derive.apply(raw,edits,"complete original clone reference custody with fixed96 population")
scope=dict(__name__="f64_binary_whole_original_reference_reader",__file__=str(ORIGINAL),validate_rows=validate_rows)
exec(compile(source,str(ORIGINAL)+":96literalrows","exec",dont_inherit=True,optimize=0),scope)
original_read_reference=scope["read_reference"]

def full_capture_custody(directory):
 import ast
 original=binding.ROOT/"tests/f64_inplace_ad_saved_v1/reader.py";raw=binding.read(original)
 proof=json.loads(binding.read(Path(__file__).with_name("custody-derivation.json")))
 binding.need(derive.pin(raw)==proof["whole_original"],"whole original105 P8 custody reader")
 function=next(n for n in ast.parse(raw) .body if isinstance(n,ast.FunctionDef) and n.name=="full_capture_custody")
 text=ast.get_source_segment(raw.decode(),function)
 binding.need(derive.pin(text.encode())==proof["original"],"complete original physical custody function")
 effective,inverse=derive.apply(text.encode(),[(x["before"],x["after"],x["count"]) for x in proof["edits"]],"only new96 capture identity")
 binding.need(derive.pin(effective.encode())==proof["effective"],"whole original12567/wheel/PID/stream/resources predicates")
 scope=dict(binding=binding,json=json,Path=Path)
 exec(compile(effective,str(original)+":96capture","exec",dont_inherit=True,optimize=0),scope)
 return dict(custody=scope["full_capture_custody"](directory),complete_original_custody_inverse=inverse)

def read_reference(directory):
 rows,observed,proof=original_read_reference(directory)
 proof["complete_P8_capture_and_current_readback"]=full_capture_custody(directory)
 return rows,observed,proof
