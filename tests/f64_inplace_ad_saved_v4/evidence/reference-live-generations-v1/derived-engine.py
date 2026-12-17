"""One full bounded F64 Saved/retain/lifetime contract over actual or replayed Owner bytes."""
import struct
import binding,model,reader
UNKNOWN=((1<<64)-1,0,0,0,0,0,0,0)
def original_engine():
 p=binding.ROOT/"tests/common2699_f64_factory_successor_v1/engine.py"
 binding.read(p,"347eeb1b6388f0e95c0083202fdd7bfdd814a1ad4f486e5dd45994ea9ca20adc")
 return binding.load(p,"f64_saved_original_public_and_whole_rollback")
def factory(wire,snapshot):
 raw=bytes.fromhex(snapshot["physical_hex"]);shape=snapshot["shape"];strides=snapshot["strides"]
 words=[4,len(shape),snapshot["offset"],len(raw)//8,*shape,*strides]
 cfg=struct.pack("<"+"Q"*len(words),*words)
 return (147,1,1,wire.Payload(cfg),len(cfg),wire.Payload(raw),len(raw),0)
def execute(n,native,sample,actual):
 old=original_engine();generator,rng=n.begin();state=model.Model(n.s.owner()["bytes"],native.Memory)
 controls=[];tokens={};held={};by_actual={};records=[];constant_released=False
 identity_plan=_REFERENCE_LIVE_GENERATIONS(sample,actual)
 def check(label):return state.observe(n,label)
 def prefix(commands,label):
  controls.append(old.refusal(n,n.wire.packet([*commands,UNKNOWN]),4,label,True));check("after complete rollback "+label)
 def create(name,value,requires=False):
  expected=reader.clean(value);command=factory(n.wire,expected["snapshot"])
  commands=[command]+([(202,1,1,n.wire.reference(1))] if requires else [])
  prefix(commands,name+" factory and grad-enable prefix")
  status,response,_,_=n.issue(n.wire.packet(commands));n.check("whole literal factory accepted",status,0)
  n.check("all exact creation records",[v["opcode"] for v in response],[147]+([202] if requires else []))
  token=response[0]["value"];tokens[name]=token
  state.register(n.s.owner()["bytes"],name,expected,token=token);by_actual[expected["identity"]["tensor_impl"]]=name
  if requires:state.bind(name,None)
  old.public(n,token,expected,name);check("created "+name);return token
 leaf=create("leaf",actual["initial"]["leaf"],True)
 constant=create("constant",actual["initial"]["constant"]) if sample["operation"]=="mul" else None
 command=(2,3,leaf,constant) if constant is not None else (3,6 if sample["operation"]=="neg" else 16,leaf)
 prefix([command],"actual differentiable forward allocated prefix")
 target=n.one(*command)["value"];tokens["target"]=target
 if sample["retained"]:
  # The exact root has already allocated its Saved/parent state; check the
  # retain prefix against every committed Owner byte before registering flags.
  controls.append(old.refusal(n,n.wire.packet([(93,target),UNKNOWN]),4,"retain flag prefix",True))
  n.one(93,target)
 n.check("actual retained flag",n.one(94,target)["value"],int(sample["retained"]))
 parents=("leaf","constant") if constant is not None else ("leaf",)
 saved="constant" if sample["operation"]=="mul" else ("leaf" if sample["operation"]=="square" else None)
 state.register(n.s.owner()["bytes"],"target",reader.clean(actual["initial"]["target"]),token=target,
  operation=sample["graph_opcode"],parents=parents,save_parent=saved)
 state.bind("target",None);old.public(n,target,reader.clean(actual["initial"]["target"]),"actual independent graph");check("complete forward with all Saved and parent references")
 seeds=[create("seed%d"%i,value) for i,value in enumerate(actual["held_seeds_before"])]
 def drop(name,label):
  token=tokens[name] if name in tokens else held[name]
  prefix([(41,token)],label+" release prefix");n.one(41,token);state.drop(name);check(label+" complete release")
  controls.append(old.refusal(n,n.wire.packet([(96,token,0)]),1,label+" stale public capability"))
 def synchronize(event,index):
  raw=n.s.owner()["bytes"];memory=native.Memory(raw)
  for owner,key in (("leaf","leaf_gradient"),("target","target_gradient")):
   descriptor=model.indexed(memory,state.known[owner]["index"]);value=event["after"][key]
   if value is None:
    n.check("complete absent gradient "+owner,[descriptor[45],descriptor[48],descriptor[49]],[0,0,0])
    state.bind(owner,None);continue
   expected=reader.clean(value);identity=expected["identity"]["tensor_impl"]
   if _EXISTING_REFERENCE_GENERATION(identity_plan,by_actual,identity,expected,state,event,index,owner,constant_released):
    name=by_actual[identity];item=state.known[name]
    n.check("actual same private accumulated object "+owner,[descriptor[48],descriptor[49]],[item["index"],item["incarnation"]])
    state.update(name,expected)
   else:
    name=owner+"-gradient-event%d"%index
    state.register(raw,name,expected,index=descriptor[48]);by_actual[identity]=name
    n.check("actual private gradient incarnation",descriptor[49],state.known[name]["incarnation"])
   state.bind(owner,name)
  check("all private gradient words before publication event%d"%index)
  for owner in ("leaf","target"):
   name=state.bindings.get(owner)
   if name is None:continue
   expected=state.known[name]["expected"]
   if state.known[owner]["public"]:
    token=n.one(91,tokens[owner])["value"]
    if name in held:n.check("same public accumulated gradient",token,held[name])
    else:state.publish(name,token);held[name]=token
   else:
    binding.need(name in held and state.known[name]["public"],"parent-first repeat keeps the actual already held leaf gradient")
   old.public(n,held[name],expected,"entire published "+name)
  check("all published gradient words event%d"%index)
 for index,event in enumerate(actual["results"]):
  action=event["action"];n.check("exact declared event order",action,sample["actions"][index])
  for name in ("leaf","target"):
   n.check("whole actual pre-event source",state.known[name]["expected"],reader.clean(event["before"][name]))
  if action.startswith("logical-not-"):
   name="leaf" if event["mutated_operand"]=="left" else "constant"
   token=tokens[name];prefix([(60028,1,1,token,0,0,0,0)],"logical_not_ prefix")
   record=n.one(60028,1,1,token,0,0,0,0);n.check("same in-place capability",record["value"],token)
   state.update(name,reader.clean(event["operand_after"]));old.public(n,token,state.known[name]["expected"],"whole in-place source")
   check("mutated source and all unchanged Saved captured versions")
  elif action=="clear":
   owners=["leaf"]+(["target"] if sample["retained"] else [])
   prefix([(92,tokens[owner],0) for owner in owners],"whole two-gradient clear prefix")
   for owner in owners:n.one(92,tokens[owner],0);state.bind(owner,None)
   for owner in owners:n.check("complete cleared binding",n.one(91,tokens[owner])["value"],0)
   check("all independently held old gradients survive clear")
  elif action=="release-parents":
   if constant is not None and not constant_released:drop("constant","right constant");constant_released=True
   drop("leaf","parent-first direct leaf")
   check("graph and gradients survive parent-first hidden leaf")
  else:
   backward=int(action[len("backward"):]);retain=int(backward<2)
   if constant is not None and not constant_released:drop("constant","Saved right constant before first backward");constant_released=True
   seed=seeds[min(backward,2)] if seeds else 0
   request=(57,target,seed,retain)
   if event["status"]=="error":
    controls.append(old.refusal(n,n.wire.packet([request]),event["native_status"],"actual "+event["error_kind"]+" rollback",True))
    check("complete genuine Saved-error rollback")
   else:
    prefix([request],"backward%d allocated prefix"%backward)
    n.one(*request)
    if not retain:state.release_saved("target")
    synchronize(event,index)
  for name in ("leaf","target"):
   expected=reader.clean(event["after"][name]);state.update(name,expected)
   if state.known[name]["public"]:old.public(n,tokens[name],expected,"whole actual post-event "+name)
  check("complete actual event%d"%index)
  records.append(dict(action=action,status=event["status"],native_status=event.get("native_status",0),complete_raw_contract=True))
 byid={item["expected"]["identity"]["tensor_impl"]:name for name,item in state.known.items() if name in held}
 for value in actual["held_gradients_after"]:
  expected=reader.clean(value);name=byid[expected["identity"]["tensor_impl"]]
  n.check("entire actual final held gradient",state.known[name]["expected"],expected);old.public(n,held[name],expected,"final independently held "+name)
 for i,token in enumerate(seeds):old.public(n,token,reader.clean(actual["held_seeds_after"][i]),"whole unchanged seed")
 for name in ("constant","leaf","target"):
  if name in state.known and state.known[name]["public"]:drop(name,"terminal parent-first "+name)
 for name,token in list(held.items())+[("seed%d"%i,token) for i,token in enumerate(seeds)]:
  old.public(n,token,state.known[name]["expected"],"whole surviving gradient or seed");drop(name,"terminal "+name)
 n.check("complete unchanged generator",n.one(63,generator)["payload"],rng);n.end(generator,rng);final=state.finish(n)
 n.check("all complete actual events",len(records),len(sample["actions"]))
 n.check("all genuine Saved-error controls",sum(c["status"] in (5,6) for c in controls),sample["error_events"])
 return dict(id=sample["id"],status="PASS_F64_SAVED_RETAIN_LIFETIME_CASE",actual_events=len(records),actual_backward_calls=actual["actual_backward_calls"],
  genuine_saved_errors=sample["error_events"],events=records,controls=controls,successful_prefix_rollbacks=sum(c["status"]==4 for c in controls),
  complete_owner_contract=final,checks=n.checks,expected_numerical_values_or_layouts_calculated_by_host=False,
  actual_TensorImpl_generations=_FINISH_REFERENCE_GENERATIONS(identity_plan))
