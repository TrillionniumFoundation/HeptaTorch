#!/usr/bin/env python3
"""Exact CELU raw words, layouts, repeated leaf gradients and staged atomic refusals."""
import math,struct,hashlib,json
SELECTOR=65558
GRAPH=79
MASK=(1<<64)-1
def counter():
    return dict(words=0, finite=0, NaN_bits=0, infinity_bits=0, zero_bits=0)

def compare(raw, expected, label, counters):
    if len(raw) != len(expected) or len(raw) % 4:
        raise AssertionError((label, 'complete F32 word count', len(raw), len(expected)))
    for offset in range(0, len(raw), 4):
        actual = struct.unpack_from('<I', raw, offset)[0]
        wanted = struct.unpack_from('<I', expected, offset)[0]
        if actual != wanted:
            raise AssertionError((label, offset // 4, 'exact raw F32 word', hex(actual), hex(wanted)))
        counters['words'] += 1
        magnitude = actual & 0x7fffffff
        if magnitude > 0x7f800000:
            counters['NaN_bits'] += 1
        elif magnitude == 0x7f800000:
            counters['infinity_bits'] += 1
        elif magnitude == 0:
            counters['zero_bits'] += 1
        else:
            counters['finite'] += 1

def audit(state, native, label):
    state['project'].need(native.run([(53,)])[0]['value'] == 1,
                          'complete live Owner/Storage/Version/descriptor audit: ' + label)

def check_result(state, native, handle, expected, label, counters, fresh_from=()):
    ctx, project = state["ctx"], state["project"]
    meta = ctx["prod"].meta(ctx["wire"], native, handle)
    rank = len(expected["shape"])
    project.need(meta["rank"] == rank and meta["numel"] == expected["numel"]
        and meta["shape"][:rank] == expected["shape"] and meta["strides"][:rank] == expected["strides"]
        and all(meta[key] == expected[key] for key in
                ("storage_offset","storage_bytes","version","requires_grad")),
        "complete dtype/shape/stride/offset/storage/version/gradient metadata: " + label)
    physical, node = ctx["prod"].physical(native, ctx["Memory"], handle, meta)
    project.need(node[72] == 0, "actual F32 result descriptor")
    logical = native.run([(98,handle,0,expected["numel"])])[0]
    project.need(logical["value"] == expected["numel"], "complete actual result length")
    compare(physical,bytes.fromhex(expected["physical_hex"]),label+"-physical",counters)
    compare(logical["payload"],bytes.fromhex(expected["logical_hex"]),label+"-logical",counters)
    for old in fresh_from:
        project.need(meta["storage_id"] != old["storage_id"] and meta["version_id"] != old["version_id"],
                     "fresh independent native Storage and Version")
    return dict(metadata=meta,physical_hex=physical.hex(),logical_hex=logical["payload"].hex(),
                graph_operation=node[5], graph_parents=list(node[6:8]))

def command(handle,spec):
 raw=spec["alpha_word"]
 if type(raw) is not int or not 0<=raw<=MASK:raise AssertionError("one exact original raw64 alpha")
 return (3,SELECTOR,handle,raw)
def reference(torch,value,spec):
 alpha=struct.unpack("<d",struct.pack("<Q",spec["alpha_word"]))[0]
 return torch.nn.functional.celu(value,alpha=alpha)
def observation_digest(value):
 return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()).hexdigest()
def same_frozen_tensor(actual,old,label):
 meta=old["metadata"];raw=bytes.fromhex(actual["logical_hex"])
 assert len(raw)==4*actual["numel"] and [w[0] for w in struct.iter_unpack("<I",raw)]==old["words"],(label,"all frozen rawF32 words")
 assert actual["shape"]==meta["shape"] and actual["strides"]==meta["strides"],(label,"entire frozen shape and strides")
 assert actual["storage_offset"]==4*meta["offset"] and actual["version"]==meta["version"],(label,"frozen offset and Version")
 assert actual["requires_grad"]==int(meta["requires_grad"]) and meta["dtype"]=="torch.float32"
def verify_frozen_reference(expected,spec,frozen):
 assert frozen["specification"]==spec["original"]
 assert expected["index"]==spec["index"] and expected["study"]==spec["study"] and expected["original_index"]==spec["original_index"]
 assert expected["original_observation_sha256"]==observation_digest(frozen)
 assert expected["original_status"]==frozen["status"] and expected["complete_original_reference_observation_unchanged"] is True
 assert expected["alpha_word"]==spec["alpha_word"]==frozen["specification"]["alpha_word"]
 assert expected["forward_reciprocal_raw64"]==frozen["forward_reciprocal_raw64"]
 assert expected["backward_reciprocal_raw64"]==frozen["backward_reciprocal_raw64"]
 for newkey,oldkey in (("input","input"),("seed","seed"),("output","output"),
                       ("contribution","direct_gradient"),("leaf_first","leaf_first"),("leaf_second","leaf_second")):
  assert (newkey in expected)==(oldkey in frozen),(newkey,"all and only original tensor roles")
  if oldkey in frozen:
   same_frozen_tensor(expected[newkey],frozen[oldkey],oldkey)
   assert expected["leaf_flags"][newkey]==frozen[oldkey]["metadata"]["leaf"]
 assert expected["root"]["physical_hex"]==spec["root_hex"] and expected["seed_root"]["physical_hex"]==spec["seed_root_hex"]
 if frozen["status"]=="OBSERVED_SUCCESS":
  assert expected["expected_status"]==0 and expected["phase"]=="complete"
  assert expected["same_leaf_gradient_object"] is True and expected["first_gradient_after_repeat"]==expected["leaf_second"]
 else:
  assert expected["error"]==frozen["error"] and expected["phase"]==frozen["error"]["phase"]
  code=6 if frozen.get("observed_priority")=="saved-input-version" else 1
  assert expected["expected_status"]==code and expected["final"]["leaf_gradient"] is None
 if spec["study"]=="priority":
  assert expected["observed_priority"]==frozen["observed_priority"]
  for phase in ("pre_backward","post_backward"):
   assert set(expected[phase])=={"input","seed","output","leaf_gradient"}
   for role in ("input","seed","output"):same_frozen_tensor(expected[phase][role],frozen[phase][role],phase+":"+role)
   assert expected[phase]["leaf_gradient"] is frozen[phase]["leaf_gradient"] is None
  assert expected["pre_backward"]==expected["post_backward"]
 for oldkey,role in (("input_after","input"),("seed_after","seed"),("output_after","output")):
  if oldkey in frozen:
   if frozen[oldkey] is None:assert expected["final"][role] is None
   else:same_frozen_tensor(expected["final"][role],frozen[oldkey],"final:"+role)
 if "leaf_gradient_after" in frozen:
  if frozen["leaf_gradient_after"] is None:assert expected["final"]["leaf_gradient"] is None
  else:same_frozen_tensor(expected["final"]["leaf_gradient"],frozen["leaf_gradient_after"],"final:leaf_gradient")
def observe(torch,strict,spec,study,frozen):
 # The actual original observer executes unchanged before the additional physical observations.
 observed=study.observe(torch,spec["original"])
 assert observed==frozen,("every original CELU reference field",spec["study"],spec["original_index"])
 root=strict.tensor(torch,bytes.fromhex(spec["root_hex"])).reshape(spec["root_shape"])
 value=torch.as_strided(root,spec["shape"],spec["input_strides"],spec["input_offset"]).detach().requires_grad_(True)
 seed_root=strict.tensor(torch,bytes.fromhex(spec["seed_root_hex"]))
 seed=torch.as_strided(seed_root,spec["output_shape"],spec["seed_strides"],spec["seed_offset"]).detach()
 result=dict(index=spec["index"],study=spec["study"],original_index=spec["original_index"],alpha_word=spec["alpha_word"],
 original_observation_sha256=observation_digest(observed),original_status=observed["status"],
 forward_reciprocal_raw64=observed["forward_reciprocal_raw64"],backward_reciprocal_raw64=observed["backward_reciprocal_raw64"],
 complete_original_reference_observation_unchanged=True,root=strict.snapshot(root),input=strict.snapshot(value),
 seed_root=strict.snapshot(seed_root),seed=strict.snapshot(seed),leaf_flags=dict(input=value.is_leaf,seed=seed.is_leaf))
 output=None;phase="forward"
 try:
  output=reference(torch,value,spec);result["output"]=strict.snapshot(output);result["leaf_flags"]["output"]=output.is_leaf
  phase="backward"
  if spec["study"]=="priority":
   with torch.no_grad():
    mutation=spec["original"]["mutation"]
    if mutation=="saved-input":value.add_(1)
    elif mutation=="output-only":output.add_(1)
    else:assert mutation=="none"
   result["pre_backward"]=dict(input=strict.snapshot(value),seed=strict.snapshot(seed),output=strict.snapshot(output),leaf_gradient=None)
  contribution,=torch.autograd.grad(output,value,seed,retain_graph=True)
  assert spec["study"]!="priority","original priority fixture must refuse"
  result["contribution"]=strict.snapshot(contribution);result["leaf_flags"]["contribution"]=contribution.is_leaf
  phase="leaf_accumulation"
  output.backward(seed,retain_graph=True);first=value.grad
  result["leaf_first"]=strict.snapshot(first);result["leaf_flags"]["leaf_first"]=first.is_leaf
  output.backward(seed);result["leaf_second"]=strict.snapshot(value.grad);result["leaf_flags"]["leaf_second"]=value.grad.is_leaf
  result["first_gradient_after_repeat"]=strict.snapshot(first);result["same_leaf_gradient_object"]=first is value.grad
  assert result["same_leaf_gradient_object"] and root.grad is None
  result.update(expected_status=0,phase="complete")
 except AssertionError:raise
 except Exception as error:
  assert observed["status"]=="OBSERVED_REFERENCE_REFUSAL"
  actual_error=dict(phase=phase,type=type(error).__name__,message=str(error))
  assert actual_error==observed["error"],("actual original rejection phase/type/message",spec["index"])
  result.update(error=actual_error,phase=phase,expected_status=6 if observed.get("observed_priority")=="saved-input-version" else 1)
  if spec["study"]=="priority":
   result["observed_priority"]=observed["observed_priority"]
   result["post_backward"]=dict(input=strict.snapshot(value),seed=strict.snapshot(seed),output=strict.snapshot(output),leaf_gradient=None if value.grad is None else strict.snapshot(value.grad))
 result["final"]=dict(root=strict.snapshot(root),input=strict.snapshot(value),seed_root=strict.snapshot(seed_root),seed=strict.snapshot(seed),
 output=None if output is None else strict.snapshot(output),leaf_gradient=None if value.grad is None else strict.snapshot(value.grad))
 assert root.grad is None and strict.snapshot(seed_root)==result["seed_root"] and strict.snapshot(seed)==result["seed"]
 if spec["study"]!="priority":
  assert result["final"]["root"]==result["root"] and result["final"]["input"]==result["input"]
 verify_frozen_reference(result,spec,frozen)
 return result

def execute(state,native,spec,expected,counters):
 ctx,strict,project=state["ctx"],state["strict"],state["project"]
 wire,prod,life,memory,old=(ctx[k] for k in ("wire","prod","life","Memory","old"));need=project.need
 baseline=life.counts(native.owner(),memory);first_frame=native.frames+1
 native.phase="celu-"+spec["study"]+"-%04d-create"%spec["index"]
 root_raw=bytes.fromhex(spec["root_hex"]);root=prod.create(wire,native,0,spec["root_shape"],root_raw,0)
 value=native.run([old.view_packet(wire,root,spec["shape"],spec["input_strides"],spec["input_offset"])])[0]["value"]
 need(native.run([(90,value,1)])[0]["value"]==value,"real CELU strided leaf requires_grad")
 root_meta=strict.check_tensor(ctx,native,root,expected["root"]);input_meta=strict.check_tensor(ctx,native,value,expected["input"])
 need(native.run([(93,value)])[0]["value"]==1,"retain actual CELU leaf gradient")
 seed_root=prod.create(wire,native,0,[spec["seed_extent"]],bytes.fromhex(spec["seed_root_hex"]),0)
 seed=native.run([old.view_packet(wire,seed_root,spec["output_shape"],spec["seed_strides"],spec["seed_offset"])])[0]["value"]
 seed_meta=strict.check_tensor(ctx,native,seed,expected["seed"]);strict.check_tensor(ctx,native,seed_root,expected["seed_root"])
 audit(state,native,"CELU full physical input and seed")
 handles=[seed,seed_root,value,root];actual=dict(index=spec["index"],study=spec["study"],original_index=spec["original_index"],alpha_word=spec["alpha_word"])
 target=None;gradient=None
 native.phase="celu-"+spec["study"]+"-%04d-forward"%spec["index"]
 if expected["phase"]=="forward":
  need(expected["expected_status"]==1,"original forward parameter refusal")
  before=native.owner();native.error([command(value,spec)],1)
  need(native.owner()==before,"failed CELU forward restores entire Owner dictionary and bytes")
  actual.update(status=1,phase="forward",owner_rollback_sha256=hashlib.sha256(before["bytes"]).hexdigest())
 else:
  target=native.run([command(value,spec)])[0]["value"];handles.insert(0,target)
  actual["output"]=check_result(state,native,target,expected["output"],"CELU-forward",counters,(root_meta,input_meta))
  need(actual["output"]["graph_operation"]==GRAPH and actual["output"]["graph_parents"][0]!=0
       and actual["output"]["graph_parents"][1]==0,"one actual CELU saved-input graph parent")
  _,node=prod.physical(native,memory,target,actual["output"]["metadata"])
  need(node[22]==spec["alpha_word"],"saved raw64 alpha preserves sign, NaN payload and conversion boundary")
  actual["saved_alpha_word"]=node[22];audit(state,native,"CELU forward and exact saved input/alpha")
  if spec["study"]=="priority":
   mutation=spec["original"]["mutation"]
   if mutation!="none":
    mutated=value if mutation=="saved-input" else target
    need(native.run([(95,mutated,0x3f800000)])[0]["value"]==mutated,"actual no-grad CELU priority mutation")
   for handle,name in ((value,"input"),(seed,"seed"),(target,"output")):
    strict.check_tensor(ctx,native,handle,expected["pre_backward"][name])
   need(native.run([(91,value)])[0]["value"]==0 and native.run([(91,root)])[0]["value"]==0,"no leaf gradient before priority refusal")
  native.phase="celu-"+spec["study"]+"-%04d-first-backward"%spec["index"]
  if expected["expected_status"]:
   status=expected["expected_status"];need(status in (1,6) and expected["phase"]=="backward","only the original staged backward refusal")
   before=native.owner();native.error([(29,target,seed)],status)
   need(native.owner()==before,"failed CELU backward restores every original Owner byte and all views")
   need(native.run([(91,value)])[0]["value"]==0 and native.run([(91,root)])[0]["value"]==0,"refused backward publishes no gradient")
   actual.update(status=status,phase="backward",owner_rollback_sha256=hashlib.sha256(before["bytes"]).hexdigest())
   if spec["study"]=="priority":
    for handle,name in ((value,"input"),(seed,"seed"),(target,"output")):strict.check_tensor(ctx,native,handle,expected["post_backward"][name])
    actual["observed_priority"]=expected["observed_priority"]
  else:
   need(native.run([(29,target,seed)])[0]["value"]==1,"first actual CELU seeded backward")
   audit(state,native,"CELU first backward")
   need(native.run([(91,root)])[0]["value"]==0,"detached strided leaf does not accumulate on physical base")
   gradient=native.run([(91,value)])[0]["value"];handles.insert(0,gradient)
   actual["leaf_first"]=check_result(state,native,gradient,expected["leaf_first"],"CELU-first-leaf-gradient",counters,(input_meta,seed_meta))
   compare(bytes.fromhex(actual["leaf_first"]["logical_hex"]),bytes.fromhex(expected["contribution"]["logical_hex"]),"CELU-independent-direct-gradient-words",counters)
   first_meta=actual["leaf_first"]["metadata"];first_raw=native.run([(11,value)])[0]
   need(first_raw["value"]==expected["leaf_first"]["numel"],"complete first leaf gradient length")
   compare(first_raw["payload"],bytes.fromhex(expected["leaf_first"]["logical_hex"]),"CELU-public-first-gradient",counters)
   native.phase="celu-"+spec["study"]+"-%04d-repeat-backward"%spec["index"]
   need(native.run([(29,target,seed)])[0]["value"]==1,"second actual CELU seeded backward")
   audit(state,native,"CELU repeated backward and retained publication")
   second=native.run([(91,value)])[0]["value"]
   actual["leaf_second"]=check_result(state,native,second,expected["leaf_second"],"CELU-second-leaf-gradient",counters,(input_meta,seed_meta))
   need(expected["same_leaf_gradient_object"] and second==gradient
        and all(actual["leaf_second"]["metadata"][k]==first_meta[k] for k in ("storage_id","version_id")),"repeat updates actual first leaf gradient Storage and Version")
   actual["first_gradient_after_repeat"]=check_result(state,native,gradient,expected["first_gradient_after_repeat"],"CELU-held-gradient-alias-after-repeat",counters)
   second_raw=native.run([(11,value)])[0]
   need(second_raw["value"]==expected["leaf_second"]["numel"],"complete repeated gradient length")
   compare(second_raw["payload"],bytes.fromhex(expected["leaf_second"]["logical_hex"]),"CELU-public-repeated-gradient",counters)
   need(native.run([(91,root)])[0]["value"]==0,"repeated backward preserves detached physical base")
   actual.update(status=0,phase="complete")
 for handle,name in ((root,"root"),(value,"input"),(seed_root,"seed_root"),(seed,"seed")):
  strict.check_tensor(ctx,native,handle,expected["final"][name])
 if target is not None:strict.check_tensor(ctx,native,target,expected["final"]["output"])
 if expected["expected_status"]:
  need(native.run([(91,value)])[0]["value"]==0,"all original rejected paths keep grad None")
 audit(state,native,"CELU complete output, gradients, input and post-error states")
 native.phase="celu-"+spec["study"]+"-%04d-release"%spec["index"]
 strict.release(native,*dict.fromkeys(handles))
 terminal=life.counts(native.owner(),memory);life.assert_results(baseline,terminal,0)
 audit(state,native,"CELU complete release")
 actual.update(first_frame=first_frame,last_frame=native.frames,terminal_counts=terminal)
 return actual
