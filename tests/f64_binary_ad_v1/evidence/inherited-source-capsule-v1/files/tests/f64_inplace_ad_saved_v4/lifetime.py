"""Actual-reference live TensorImpl generations; no numerical value synthesis."""
import hashlib,json
REFERENCE_SHA="7abb052af8d20678919fa65466bd9bcc7e198c83ace97aa9c44991391f4bf1bd"
ENGINE_SHA="8b6cd9292b82ffc9f819fb9e60c66ecad381ff5369838d7a8c4f6d4984ad4390"
IDENTITY=("tensor_impl","storage_impl","tensor_data_ptr","storage_data_ptr","device","layout","is_conj","is_neg","is_view","is_leaf","requires_grad","retains_grad","grad_fn")
GEOMETRY=("dtype","width","shape","strides","offset","numel","storage_bytes","is_view")
GRADIENTS=(("leaf","leaf_gradient"),("target","target_gradient"))
def need(ok,message):
 if not ok:raise ValueError(message)
def clean(value):
 if value is None:return None
 need(set(value)=={"snapshot","identity","raw_version_before_snapshot","raw_version_after_snapshot"},"whole actual observation")
 need(value["raw_version_before_snapshot"]==value["raw_version_after_snapshot"]==value["snapshot"]["version"]==value["identity"]["version"],"all actual raw Version observations")
 return dict(snapshot=value["snapshot"],identity=value["identity"])
def pointer(value):return value["identity"]["tensor_impl"]
def stable(value):
 return dict(identity={k:value["identity"][k] for k in IDENTITY},geometry={k:value["snapshot"][k] for k in GEOMETRY})
def digest(value):
 return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def plan(sample,actual):
 need(actual["id"]==sample["id"] and actual["input_sha256"]==digest(sample),"whole actual recipe identity")
 need(actual["actual_Torch_executed"] is True and actual["native_executed"] is False and actual["expected_gradient_values_versions_layouts_calculated_by_host"] is False,"only actual original observations")
 need([e["action"] for e in actual["results"]]==sample["actions"],"all original ordered actions")
 live={};latest={};history={};held=[];reuses=[];release=None;constant_observations=[];previous_after=None
 def create(name,value,kind):
  value=clean(value);p=pointer(value)
  need(isinstance(p,int) and p>0 and p not in live and p not in history,"distinct initially held actual TensorImpl")
  record=dict(name=name,kind=kind,generation=0,stable=stable(value))
  live[p]=record;latest[p]=value;history[p]=[dict(record)]
 initial=actual["initial"]
 for name in ("leaf","target"):create(name,initial[name],name)
 constant=initial["constant"]
 if sample["operation"]=="mul":
  need(constant is not None and not constant["identity"]["requires_grad"] and constant["snapshot"]["shape"]==[] and constant["snapshot"]["numel"]==1,"actual noAD right scalar")
  create("constant",constant,"constant");constant_observations.append(constant)
 else:need(constant is None,"no implicit constant for other operations")
 for i,value in enumerate(actual["held_seeds_before"]):create("seed%d"%i,value,"seed")
 leaf_pointer=pointer(initial["leaf"]);target_pointer=pointer(initial["target"])
 def observe(value,label):
  value=clean(value);p=pointer(value)
  need(p in live and stable(value)==live[p]["stable"],"all live identity/Storage/geometry remains stable: "+label)
  latest[p]=value
 def observe_state(state,label):
  need(set(state)=={"leaf","target","leaf_gradient","target_gradient"},"complete actual state")
  for name,p in (("leaf",leaf_pointer),("target",target_pointer)):
   need(pointer(state[name])==p,"same actual graph object "+name);observe(state[name],label+"/"+name)
  for owner,key in GRADIENTS:
   if state[key] is not None:observe(state[key],label+"/"+key)
 for index,event in enumerate(actual["results"]):
  action=event["action"];before=event["before"];after=event["after"]
  if previous_after is not None:need(before==previous_after,"complete adjacent actual states")
  observe_state(before,"before%d"%index)
  # Exact release point of the whole frozen reference, not a native-handle
  # inference. The graph's private native constant must remain modeled.
  if constant is not None and release is None and (action=="release-parents" or action.startswith("backward")):
   p=pointer(constant)
   need(p in live and live[p]["name"]=="constant" and sample["constant_release"]=="before-first-backward","explicit reference right-scalar release")
   release=dict(event_index=index,action=action,value=latest[p],native_private_graph_parent_must_remain_alive=True)
   del live[p]
  if action.startswith("logical-not-"):
   name="leaf" if event["mutated_operand"]=="left" else "constant"
   operand=clean(event["operand_before"]);p=pointer(operand)
   need(p in live and live[p]["name"]==name and latest[p]==operand,"mutate the actual held operand")
   observe(event["operand_after"],"mutated operand")
   if name=="constant":constant_observations.append(event["operand_after"])
  if action.startswith("backward") and event["status"]=="success":
   for owner,key in GRADIENTS:
    raw=after[key]
    if raw is None:
     need(owner=="target" and not sample["retained"],"every declared successful gradient exists");continue
    value=clean(raw);p=pointer(value)
    if p in live:observe(raw,"accumulated "+key)
    else:
     name=owner+"-gradient-event%d"%index;generation=0
     need(not value["identity"]["requires_grad"] and value["identity"]["is_leaf"] and value["identity"]["grad_fn"] is None,"actual independent noAD gradient")
     if p in history:
      need(constant is not None and p==pointer(constant) and release is not None and release["event_index"]<=index and len(history[p])==1 and history[p][0]["kind"]=="constant","only explicitly retired right scalar gets a reused address")
      old=release["value"]
      need(old["identity"]["storage_impl"]!=value["identity"]["storage_impl"] and old["identity"]["storage_data_ptr"]!=value["identity"]["storage_data_ptr"],"new generation has distinct actual Storage and allocation")
      need(before[key] is None or pointer(before[key])!=p,"the new gradient did not exist before this event")
      generation=1
      reuses.append(dict(event_index=index,action=action,owner=owner,key=key,pointer=p,old_generation=0,new_generation=1,release=release,
       old_complete_actual_value=old,new_complete_actual_value=value,before_gradient=clean(before[key]),
       all_other_live_actual_objects={str(k):dict(v) for k,v in sorted(live.items())},
       complete_original_native_Model_register_required=True))
     record=dict(name=name,kind="gradient",generation=generation,stable=stable(value))
     live[p]=record;history.setdefault(p,[]).append(dict(record));latest[p]=value
    held.append(p)
  elif event["status"]=="error":need(before==after and not sample["retained"],"complete original error rollback")
  elif action=="clear":need(after["leaf_gradient"] is None and after["target_gradient"] is None,"clear bindings but retain all held gradients")
  observe_state(after,"after%d"%index);previous_after=after
 need(actual["constant_python_reference_released"]==(release is not None),"actual full lifetime flag")
 need(actual["constant_observations"]==constant_observations,"all actual scalar observations")
 need(actual["held_seeds_before"]==actual["held_seeds_after"],"all still-held seeds unchanged")
 need([pointer(v) for v in actual["held_gradients_after"]]==held,"complete ordered held-gradient population")
 for value in actual["held_gradients_after"]:need(clean(value)==latest[pointer(value)],"all held gradient bytes/versions/identities survive")
 need(actual["final_surviving_graph"]==previous_after,"whole graph survives terminal Python releases")
 need(sum(e["status"]=="error" for e in actual["results"])==sample["error_events"],"all original Saved errors")
 return dict(schema="heptatorch.f64-saved105.actual-TensorImpl-generations.v1",id=sample["id"],input_sha256=actual["input_sha256"],
  reference_observation_sha256=digest(actual),release=release,retired_constant_reuses=reuses,held_gradient_observations=len(held),
  live_actual_TensorImpl_count=len(live),all_live_initial_and_held_gradient_identities_preserved=True,
  expected_tensor_values_or_layouts_calculated=False,applied=[])
def existing_reference_generation(proof,by_actual,identity,expected,state,event,index,owner,constant_released):
 if identity not in by_actual:return False
 matches=[x for x in proof["retired_constant_reuses"] if x["event_index"]==index and x["owner"]==owner and x["pointer"]==identity]
 if not matches:return True
 need(len(matches)==1,"one exact actual reused TensorImpl generation");witness=matches[0]
 need(by_actual[identity]=="constant" and constant_released and "constant" in state.known and not state.known["constant"]["public"],"only the released public scalar mapping is retired")
 need(state.known["constant"]["expected"]==witness["old_complete_actual_value"] and expected==witness["new_complete_actual_value"] and clean(event["after"][witness["key"]])==expected,"whole old/new actual generation witnesses")
 need(all(name=="constant" or item["expected"]["identity"]["tensor_impl"]!=identity for name,item in state.known.items()),"no live leaf/target/seed/held-gradient identity displaced")
 key=dict(event_index=index,owner=owner,pointer=identity);need(key not in proof["applied"],"one exact generation transition");proof["applied"].append(key)
 # Unchanged original else: full Model.register checks native descriptor,
 # independent Storage/Version/incarnation and all actual bits/geometry.
 return False
def finish(proof):
 need(proof["applied"]==[dict(event_index=x["event_index"],owner=x["owner"],pointer=x["pointer"]) for x in proof["retired_constant_reuses"]],"all actual reused addresses handled at the precise original events")
 return proof
