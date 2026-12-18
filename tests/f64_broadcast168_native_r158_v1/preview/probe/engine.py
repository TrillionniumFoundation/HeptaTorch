"""Actual two-parent F64 graph gate over every original request and complete Owner."""
import struct
import binding,model,reader
UNKNOWN=((1<<64)-1,0,0,0,0,0,0,0)

def original_engine():
 path=binding.ROOT/"tests/common2699_f64_factory_successor_v1/engine.py"
 binding.read(path,"347eeb1b6388f0e95c0083202fdd7bfdd814a1ad4f486e5dd45994ea9ca20adc")
 return binding.load(path,"f64_binary_original_whole_public_and_atomic_rollback")

def factory(wire,snapshot):
 raw=bytes.fromhex(snapshot["physical_hex"]);shape=snapshot["shape"];strides=snapshot["strides"]
 words=[4,len(shape),snapshot["offset"],len(raw)//8,*shape,*strides]
 cfg=struct.pack("<"+"Q"*len(words),*words)
 return (147,1,1,wire.Payload(cfg),len(cfg),wire.Payload(raw),len(raw),0)

def execute(n,native,sample,actual):
 old=original_engine();generator,rng=n.begin()
 state=model.Model(n.s.owner()["bytes"],native.Memory)
 controls=[];tokens={};held={};by_actual={};records=[];births={};private_observations=[]
 private_constant_observations=[]
 reference_address_retirements=[]
 roles={"left":"left","right":"left" if sample["shared_parent"] else "right"}
 variables=[True,True]
 def check(label):return state.observe(n,label)
 def prefix(commands,label):
  controls.append(old.refusal(n,n.wire.packet([*commands,UNKNOWN]),4,label,True))
  check("complete atomic prefix rollback: "+label)
 def create(name,value,requires=False):
  expected=reader.clean(value);command=factory(n.wire,expected["snapshot"])
  commands=[command]+([(202,1,1,n.wire.reference(1))] if requires else [])
  prefix(commands,name+" whole factory/grad-enable")
  status,response,_,_=n.issue(n.wire.packet(commands));n.check("actual entire creation status",status,0)
  n.check("all actual creation response records",[v["opcode"] for v in response],[147]+([202] if requires else []))
  token=response[0]["value"];tokens[name]=token
  state.register(n.s.owner()["bytes"],name,expected,token=token)
  identity=expected["identity"]["tensor_impl"]
  binding.need(identity not in by_actual,"distinct original source/seed TensorImpl")
  by_actual[identity]=name
  if requires:state.bind(name,None)
  old.public(n,token,expected,"entire created "+name);check("all fields after create "+name)
  return token
 def drop(name,label):
  token=tokens[name] if name in tokens else held[name]
  prefix([(41,token)],label+" release")
  n.one(41,token);state.drop(name);check("complete released "+label)
  controls.append(old.refusal(n,n.wire.packet([(96,token,0)]),1,"actual stale "+label))
 def finish():
  n.check("entire unchanged Generator",n.one(63,generator)["payload"],rng)
  n.end(generator,rng);return state.finish(n)
 left=create("left",actual["initial"]["left"],sample["requires_grad"][0])
 if sample["shared_parent"]:
  n.check("one actual source object in both graph slots",actual["initial"]["right"],actual["initial"]["left"])
  right=left
 else:right=create("right",actual["initial"]["right"],sample["requires_grad"][1])
 command=(2,sample["operation_selector"],left,right)
 new_domain=sample["scope"] in ("both_grad_same_shape","single_grad_same_shape","positive_rank4_broadcast_distinct_leaf")
 legacy_success=sample["scope"]=="unchanged_single_grad_route_control" and sample["operation"]=="mul" and sample["requires_grad"]==[True,False] and sample["tensors"][1]["shape"]==[]
 if not new_domain and not legacy_success:
  binding.need(sample["scope"] in ("future_broadcast_reference","unchanged_single_grad_route_control"),"only explicitly fixed unsupported boundary populations")
  controls.append(old.refusal(n,n.wire.packet([command]),5,"entire preserved old forward refusal",True));check("unchanged full Owner after original unsupported route")
  controls.append(old.refusal(n,n.wire.packet([command,UNKNOWN]),5,"same original refusal before trailing invalid command",True));check("unchanged complete prefix refusal")
  for name in dict.fromkeys(roles.values()):drop(name,"unsupported boundary source "+name)
  final=finish()
  return dict(id=sample["id"],status="PASS_FROZEN_ORIGINAL_SCOPE_REFUSAL",scope=sample["scope"],actual_forward_status=5,
   actual_reference_events=len(actual["results"]),actual_reference_backward_calls=actual["actual_backward_calls"],
   actual_backward_calls=0,genuine_saved_errors=0,numerical_PyTorch_equivalence=False,
   unsupported_reference_population_retained=True,controls=controls,successful_prefix_rollbacks=sum(x["status"]==4 for x in controls),
   complete_owner_contract=final,checks=n.checks)
 prefix([command],"two-parent differentiable forward")
 target=n.one(*command)["value"];tokens["target"]=target
 if sample["retained"]:
  controls.append(old.refusal(n,n.wire.packet([(93,target),UNKNOWN]),4,"full retain flag prefix",True));n.one(93,target)
 n.check("whole actual retain flag",n.one(94,target)["value"],int(sample["retained"]))
 parents=(roles["left"],roles["right"])
 saved=tuple((35+side,parents[side]) for side in range(2)
  if ((sample["operation"]=="mul" and sample["requires_grad"][1-side]) or
      (sample["operation"]=="div" and ((side==0 and sample["requires_grad"][1]) or (side==1 and any(sample["requires_grad"]))))))
 state.register(n.s.owner()["bytes"],"target",reader.clean(actual["initial"]["target"]),token=target,
  operation=sample["operation_selector"],parents=parents,saved_parents=saved)
 state.bind("target",None)
 old.public(n,target,reader.clean(actual["initial"]["target"]),"entire independent actual binary target")
 check("all two parent edges and every Saved row, including duplicate parent")
 seeds=[create("seed%d"%i,value) for i,value in enumerate(actual["held_seeds_before"])]
 owners=[]
 for role in ("left","right"):
  name=roles[role]
  if name not in [x[0] for x in owners]:owners.append((name,role+"_gradient"))
 owners.append(("target","target_gradient"))
 def synchronize(event,index):
  raw=n.s.owner()["bytes"];memory=native.Memory(raw)
  for owner,key in owners:
   descriptor=model.indexed(memory,state.known[owner]["index"]);value=event["after"][key]
   if value is None:
    n.check("all absent gradient binding words "+owner,[descriptor[45],descriptor[48],descriptor[49]],[0,0,0]);state.bind(owner,None);continue
   expected=reader.clean(value);identity=expected["identity"]["tensor_impl"]
   if identity in by_actual:
    name=by_actual[identity];item=state.known[name]
    n.check("same actual private accumulated TensorImpl "+owner,[descriptor[48],descriptor[49]],[item["index"],item["incarnation"]])
    state.update(name,expected)
   else:
    name=owner+"-gradient-event%d"%index
    state.register(raw,name,expected,index=descriptor[48]);by_actual[identity]=name;births[identity]=dict(event=index,first=value)
    n.check("actual private gradient incarnation "+owner,descriptor[49],state.known[name]["incarnation"])
   state.bind(owner,name)
  check("all private gradient bits,84words and eight tables before publication event%d"%index)
  for owner,key in owners:
   name=state.bindings.get(owner)
   if name is None:continue
   expected=state.known[name]["expected"]
   if state.known[owner]["public"]:
    token=n.one(91,tokens[owner])["value"]
    if name in held:n.check("same original public accumulated gradient",token,held[name])
    else:state.publish(name,token);held[name]=token
    old.public(n,token,expected,"whole public gradient "+name)
   else:
    # The frozen reference reacquires the parent through AccumulateGrad.
    # This public protocol has no equivalent traversal endpoint. Its exact
    # gradient remains observed through all84words and every physical byte
    # while the original graph holds the released parent. We never retain a
    # hidden extra source capability or claim a public republish occurred.
    n.check("hidden parent has truly zero public references",state.known[owner]["public"],False)
    private_observations.append(dict(event=index,owner=owner,gradient=name,expected=expected,
      original_graph_retains_parent=True,public_republish_claimed=False))
  check("all actual public/private gradient bindings event%d"%index)
 def source_observation(event,phase,role,index):
  side=("left","right").index(role);name=roles[role];item=state.known[name];value=event[phase][role]
  if value is not None:return reader.clean(value)
  binding.need(sample["requires_grad"][side] is False and item["expected"]["identity"]["requires_grad"] is False
   and variables[side] is False and event["public_variables_"+phase][side] is False and item["public"] is False,
   "only an actually released no-gradient source lacks an original public reference observation")
  n.check("released constant has no gradient binding",state.bindings.get(name),None)
  check("all complete internal constant fields equal the last actual reference snapshot")
  private_constant_observations.append(dict(event=index,phase=phase,owner=name,last_actual_reference_snapshot=item["expected"],
   actual_public_reference_observation=None,reference_private_snapshot_observed=False,
   native_internal_invariance_checked=True,public_republish_claimed=False))
  return None
 for index,event in enumerate(actual["results"]):
  action=event["action"];n.check("whole fixed event order",action,sample["actions"][index]);n.check("all actual public-variable flags before",variables,event["public_variables_before"])
  for role in ("left","right"):
   expected=source_observation(event,"before",role,index)
   if expected is not None:n.check("entire actual source before event "+role,state.known[roles[role]]["expected"],expected)
  n.check("entire actual target before event",state.known["target"]["expected"],reader.clean(event["before"]["target"]))
  if action.startswith("release_"):
   releasing=(0,1) if action=="release_both" else (0,) if action=="release_left" else (1,)
   for at in releasing:variables[at]=False
   for name in dict.fromkeys(roles.values()):
    if state.known[name]["public"] and not any(variables[j] and roles[("left","right")[j]]==name for j in range(2)):
     drop(name,"actual early parent "+name)
   check("both full graph slots retain all released source descriptors")
   if sample["operation"] in ("add","sub"):
    for at in releasing:
     if sample["requires_grad"][at] is False:
      role=("left","right")[at];name=roles[role];item=state.known[name]
      binding.need(sample["scope"] in ("single_grad_same_shape","positive_rank4_broadcast_distinct_leaf") and not sample["shared_parent"]
       and sample["requires_grad"] in ([True,False],[False,True]) and not saved,
       "reference address retirement only in the admitted no-Saved single-gradient add/sub domain")
      binding.need(item["expected"]["identity"]["requires_grad"] is False and variables[at] is False
       and event["public_variables_after"][at] is False and event["after"][role] is None and item["public"] is False,
       "only the actual released constant with no remaining reference observation")
      n.check("retired reference constant has no actual gradient binding",state.bindings.get(name),None)
      identity=item["expected"]["identity"]["tensor_impl"]
      binding.need(by_actual.get(identity)==name and name not in held and name not in state.bindings.values(),
       "retire exactly the original constant reference identity, never a live gradient identity")
      reference_address_retirements.append(dict(event=index,owner=name,tensor_impl=identity,
       last_actual_reference=item["expected"],actual_after=None,native_index=item["index"],native_incarnation=item["incarnation"],
       native_internal_object_retained=True,current_reference_private_observation_claimed=False))
      del by_actual[identity]
  elif action.startswith("mutate_"):
   side=event["side"];role=("left","right")[side];name=roles[role];token=tokens[name]
   binding.need(state.known[name]["public"],"fixed fill mutation has an actual public source")
   request=(100,token,0x3ff4000000000000,1,0,0,0,0)
   prefix([request],"whole actual fill_(1.25) under no_grad")
   record=n.one(*request);n.check("original fill success response",record["value"],1)
   state.update(name,reader.clean(event["after"][role]));old.public(n,token,state.known[name]["expected"],"every actual mutated source bit")
   check("one Version increment with both unchanged Saved captured Versions")
  else:
   request=(57,target,seeds[event["seed_index"]],int(event["retain_graph"]))
   if event["status"]=="error":
    code=6 if action=="backward_saved_error" else 5
    controls.append(old.refusal(n,n.wire.packet([request]),code,"actual complete "+action,True))
    check("whole genuine Saved-error rollback, including all existing gradients")
   else:
    prefix([request],"actual "+action+" allocated prefix")
    n.one(*request)
    if not event["retain_graph"]:state.release_saved("target")
    synchronize(event,index)
  for role in ("left","right"):
   name=roles[role];expected=source_observation(event,"after",role,index)
   if expected is not None:
    state.update(name,expected)
    if state.known[name]["public"]:old.public(n,tokens[name],expected,"whole post-event "+role)
  state.update("target",reader.clean(event["after"]["target"]));old.public(n,target,state.known["target"]["expected"],"whole post-event target")
  n.check("all actual public-variable flags after",variables,event["public_variables_after"])
  check("complete actual event%d"%index)
  records.append(dict(action=action,status=event["status"],native_status=0 if event["status"]=="success" else (6 if action=="backward_saved_error" else 5),complete_raw_contract=True))
 for created,value in zip(actual["held_gradient_creation"],actual["held_gradients_after"]):
  expected=reader.clean(value);identity=expected["identity"]["tensor_impl"];name=by_actual[identity]
  n.check("entire actual first held gradient observation",births[identity],dict(event=created["event"],first=created["first"]))
  n.check("entire final held actual gradient",state.known[name]["expected"],expected)
  if name in held:old.public(n,held[name],expected,"complete independently public held "+name)
  else:
   binding.need(any(g==name for g in state.bindings.values()) and not state.known[name]["public"],"unpublished gradient remains held by an actual graph owner")
   check("all complete hidden held gradient fields "+name)
 for i,token in enumerate(seeds):old.public(n,token,reader.clean(actual["held_seeds_after"][i]),"whole unchanged seed")
 for name in dict.fromkeys([*roles.values(),"target"]):
  if state.known[name]["public"]:drop(name,"terminal parent-first "+name)
 for name,token in list(held.items())+[("seed%d"%i,token) for i,token in enumerate(seeds)]:
  old.public(n,token,state.known[name]["expected"],"whole independently public surviving object")
  drop(name,"terminal public gradient or seed "+name)
 final=finish()
 n.check("every complete actual event",len(records),len(sample["actions"]))
 n.check("all actual Saved-error controls",sum(x["status"] in (5,6) for x in controls),sample["error_events"])
 return dict(id=sample["id"],status="PASS_BOUNDED_F64_BINARY_AD_CASE",scope=sample["scope"],
  numerical_PyTorch_equivalence=True,actual_events=len(records),actual_backward_calls=actual["actual_backward_calls"],
  genuine_saved_errors=sample["error_events"],events=records,controls=controls,
  successful_prefix_rollbacks=sum(x["status"]==4 for x in controls),complete_owner_contract=final,
  hidden_parent_private_gradient_observations=private_observations,
  released_constant_internal_invariance_observations=private_constant_observations,
  reference_address_retirements=reference_address_retirements,
  new_private_reference_observations_for_released_constants_claimed=False,
  public_republish_of_hidden_parents_claimed=False,all_actual_held_gradient_observations_checked=True,
  checks=n.checks,expected_numerical_values_versions_or_layouts_calculated_by_host=False)
