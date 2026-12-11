#!/usr/bin/env python3
"""Execute the complete original Rsqrt corpus with exact raw words and physical state."""
import hashlib,json,math,struct
SELECTOR=65562
GRAPH=83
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


def command(handle):return (3,SELECTOR,handle)
def verify_frozen_reference(expected,spec,frozen):
 assert expected==frozen,("every original reference field",spec["index"])
 assert expected["index"]==spec["index"] and expected["family"]==spec["family"] and expected["spec"]==spec
 assert expected["inputs_after"]==expected["inputs"]
 assert ("direct" in expected)==("leaf_first" in expected)==("leaf_second" in expected)==spec["requires_grad"]
 if spec["requires_grad"]:assert expected["same_leaf_object_after_repeat"] is True
def observe(torch,strict,spec,reference,frozen):
 actual=reference.observe(torch,strict,spec);verify_frozen_reference(actual,spec,frozen);return actual
def create_inputs(state,native,spec,input_expected,seed_expected):
 ctx,strict,need=state["ctx"],state["strict"],state["project"].need
 wire,prod,old=ctx["wire"],ctx["prod"],ctx["old"]
 def create(row,requires,expected):
  raw=b"".join(w.to_bytes(4,"little") for w in row["physical_words"])
  need(len(raw)>=4,"original nonempty backing even for empty views")
  root=prod.create(wire,native,0,[len(raw)//4],raw,0)
  value=native.run([old.view_packet(wire,root,row["shape"],row["strides"],row["offset"])])[0]["value"]
  if requires:need(native.run([(90,value,1)])[0]["value"]==value,"actual detached strided leaf")
  meta=strict.check_tensor(ctx,native,value,expected);rm=prod.meta(wire,native,root)
  need(meta["storage_id"]==rm["storage_id"] and meta["version_id"]==rm["version_id"],"actual physical view shares Storage and Version")
  if requires:need(native.run([(93,value)])[0]["value"]==1,"retain actual leaf gradient")
  return root,value,meta,rm
 root,value,im,rm=create(spec["input"],spec["requires_grad"],input_expected)
 seed_root,seed,sm,srm=create(spec["seed"],False,seed_expected)
 return dict(root=root,value=value,seed_root=seed_root,seed=seed,input_meta=im,root_meta=rm,seed_meta=sm,seed_root_meta=srm)
def public_aliases(state,native,named):
 prod,wire=state["ctx"]["prod"],state["ctx"]["wire"]
 metas={n:prod.meta(wire,native,h) for n,h in named.items()};keys=sorted(named)
 return {a+"/"+b:dict(same_tensor=named[a]==named[b],same_storage=metas[a]["storage_id"]==metas[b]["storage_id"])
  for i,a in enumerate(keys) for b in keys[i+1:]}
def compare_public_aliases(state,native,named,frozen,label):
 actual=public_aliases(state,native,named)
 expected={k:v for k,v in frozen.items() if all(n in named for n in k.split("/"))}
 state["project"].need(actual==expected,"all directly observable tensor/Storage aliases: "+label);return actual
def execute(state,native,spec,expected,counters):
 ctx,strict,project=state["ctx"],state["strict"],state["project"];need=project.need
 wire,prod,life,memory=(ctx[k] for k in ("wire","prod","life","Memory"))
 verify_frozen_reference(expected,spec,expected)
 baseline=life.counts(native.owner(),memory);first_frame=native.frames+1
 native.phase="rsqrt-%04d-create"%spec["index"]
 h=create_inputs(state,native,spec,expected["inputs"]["input"],expected["inputs"]["seed"])
 root,value,seed_root,seed=(h[k] for k in ("root","value","seed_root","seed"))
 handles=[seed,seed_root,value,root];audit(state,native,"Rsqrt complete input and seed")
 native.phase="rsqrt-%04d-forward"%spec["index"]
 target=native.run([command(value)])[0]["value"];handles.insert(0,target)
 actual=dict(index=spec["index"],family=spec["family"],requires_grad=spec["requires_grad"])
 actual["output"]=check_result(state,native,target,expected["output"],"Rsqrt forward",counters,(h["input_meta"],h["root_meta"]))
 need(actual["output"]["graph_operation"]==(GRAPH if spec["requires_grad"] else 0),"actual Rsqrt graph mode")
 if spec["requires_grad"]:
  need(actual["output"]["graph_parents"][0]!=0 and actual["output"]["graph_parents"][1]==0,"single actual Rsqrt parent")
 else:need(actual["output"]["graph_parents"]==[0,0],"no-gradient Rsqrt has no graph parents")
 audit(state,native,"Rsqrt full output and Saved graph")
 if spec["requires_grad"]:
  native.phase="rsqrt-%04d-first-backward"%spec["index"]
  need(native.run([(29,target,seed)])[0]["value"]==1,"first actual retained Rsqrt backward");audit(state,native,"Rsqrt first backward")
  need(native.run([(91,root)])[0]["value"]==0,"detached input does not accumulate on physical base")
  gradient=native.run([(91,value)])[0]["value"];handles.insert(0,gradient)
  actual["leaf_first"]=check_result(state,native,gradient,expected["leaf_first"],"Rsqrt first leaf",counters,(h["input_meta"],h["seed_meta"]))
  compare(bytes.fromhex(actual["leaf_first"]["logical_hex"]),bytes.fromhex(expected["direct"]["logical_hex"]),"independent direct-gradient words",counters)
  raw=native.run([(11,value)])[0];need(raw["value"]==expected["leaf_first"]["numel"],"complete first public leaf length")
  compare(raw["payload"],bytes.fromhex(expected["leaf_first"]["logical_hex"]),"first public leaf words",counters)
  actual["aliases_first"]=compare_public_aliases(state,native,dict(input=value,seed=seed,output=target,leaf=gradient),expected["aliases_first"],"first")
  native.phase="rsqrt-%04d-default-repeat-backward"%spec["index"]
  need(native.run([(58,target,seed,0)])[0]["value"]==0,"second actual default backward consumes Saved output")
  audit(state,native,"Rsqrt repeated accumulation and Saved consumption")
  second=native.run([(91,value)])[0]["value"];handles.insert(0,second)
  actual["leaf_second"]=check_result(state,native,second,expected["leaf_second"],"Rsqrt repeated leaf",counters,(h["input_meta"],h["seed_meta"]))
  need(expected["same_leaf_object_after_repeat"] and second==gradient
   and all(actual["leaf_first"]["metadata"][k]==actual["leaf_second"]["metadata"][k] for k in ("storage_id","version_id")),"same actual leaf object Storage and Version on repeat")
  actual["first_gradient_after_repeat"]=check_result(state,native,gradient,expected["leaf_second"],"held first leaf after repeat",counters)
  raw=native.run([(11,value)])[0];need(raw["value"]==expected["leaf_second"]["numel"],"complete repeat public leaf length")
  compare(raw["payload"],bytes.fromhex(expected["leaf_second"]["logical_hex"]),"repeat public leaf words",counters)
  actual["aliases_second"]=compare_public_aliases(state,native,dict(input=value,seed=seed,output=target,leaf=second),expected["aliases_second"],"repeat")
  need(native.run([(91,root)])[0]["value"]==0,"repeat preserves detached physical base")
 else:
  need(native.run([(91,value)])[0]["value"]==0 and native.run([(91,root)])[0]["value"]==0,"no-gradient case publishes no cotangent")
 for handle,name in ((value,"input"),(seed,"seed")):strict.check_tensor(ctx,native,handle,expected["inputs_after"][name])
 check_result(state,native,target,expected["output"],"output after all backward work",counters)
 audit(state,native,"Rsqrt final complete physical state");native.phase="rsqrt-%04d-release"%spec["index"]
 strict.release(native,*dict.fromkeys(handles))
 terminal=life.counts(native.owner(),memory);life.assert_results(baseline,terminal,0);audit(state,native,"Rsqrt complete release")
 actual.update(status=0,first_frame=first_frame,last_frame=native.frames,terminal_counts=terminal);return actual

def physical_snapshot(state,native,named):
 ctx=state["ctx"];prod,wire,memory=ctx["prod"],ctx["wire"],ctx["Memory"];result={}
 for role,handle in sorted(named.items()):
  meta=prod.meta(wire,native,handle);raw,node=prod.physical(native,memory,handle,meta)
  result[role]=dict(metadata=meta,physical_hex=raw.hex())
 return result
def lifecycle_spec(cases,row):
 s=row["spec"];stride=cases.cstrides(s["shape"])
 return dict(index=s["index"],family="lifecycle:"+s["role"],requires_grad=True,
  input=cases.tensor_spec(s["shape"],stride,s["input_words"],0,1),
  seed=cases.tensor_spec(s["shape"],stride,s["seed_words"],0,1))
def verify_lifecycle_reference(expected,cases,frozen):
 assert expected==frozen and [r["spec"] for r in expected]==cases.lifecycle_cases() and len(expected)==42
 for row in expected:
  role=row["spec"]["role"]
  wanted=["REJECTED"] if role in ("output-mutation","input-and-output-mutation") else ["SUCCESS","REJECTED"] if role=="default-second" else ["SUCCESS"]*(2 if role=="retained-repeat" else 1)
  assert [s["status"] for s in row["backward"]]==wanted
  assert [s["step"] for s in row["backward"]]==list(range(len(wanted)))
def observe_lifecycle(torch,strict,cases,reference,frozen):
 actual=reference.observe_lifecycle(torch,strict,cases);verify_lifecycle_reference(actual,cases,frozen);return actual
def execute_lifecycle(state,native,expected,cases,counters):
 ctx,strict,project=state["ctx"],state["strict"],state["project"];need=project.need
 wire,prod,life,memory=(ctx[k] for k in ("wire","prod","life","Memory"))
 verify_lifecycle_reference(expected,cases,expected);results=[]
 for row in expected:
  spec=lifecycle_spec(cases,row);index=spec["index"];role=row["spec"]["role"]
  baseline=life.counts(native.owner(),memory);first_frame=native.frames+1
  native.phase="rsqrt-lifecycle-%02d-create"%index
  h=create_inputs(state,native,spec,row["before"]["input"],row["before"]["seed"])
  root,value,seed_root,seed=(h[k] for k in ("root","value","seed_root","seed"))
  target=native.run([command(value)])[0]["value"];handles=[target,seed,seed_root,value,root];gradient=None
  output=check_result(state,native,target,row["before"]["output"],"lifecycle initial output",counters,(h["input_meta"],))
  need(output["graph_operation"]==GRAPH and output["graph_parents"][0]!=0 and output["graph_parents"][1]==0,"actual lifecycle Rsqrt graph")
  audit(state,native,"lifecycle full initial Saved output");native.phase="rsqrt-lifecycle-%02d-mutations"%index
  for mutate,condition,word in ((value,role in ("input-mutation","input-and-output-mutation"),0x3e800000),
   (target,role in ("output-mutation","input-and-output-mutation"),0x3e800000),(seed,role=="seed-mutation",0x3f800000)):
   if condition:need(native.run([(95,mutate,word)])[0]["value"]==mutate,"actual lifecycle no-grad scalar mutation")
  for handle,name in ((value,"input"),(seed,"seed"),(target,"output")):
   check_result(state,native,handle,row["before_backward"][name],"lifecycle before backward "+name,counters)
  steps=[]
  for wanted in row["backward"]:
   native.phase="rsqrt-lifecycle-%02d-step%d"%(index,wanted["step"])
   step=dict(step=wanted["step"],reference_status=wanted["status"])
   if wanted["status"]=="SUCCESS":
    retained=role=="retained-repeat";packet=(29,target,seed) if retained else (58,target,seed,0)
    need(native.run([packet])[0]["value"]==(1 if retained else 0),"actual retained/default lifecycle backward")
    audit(state,native,"lifecycle complete successful backward")
    observed=native.run([(91,value)])[0]["value"];handles.insert(0,observed)
    step["gradient"]=check_result(state,native,observed,wanted["gradient"],"lifecycle leaf gradient",counters,(h["input_meta"],h["seed_meta"]))
    step["same_actual_publication"]=None if gradient is None else observed==gradient;gradient=observed
   else:
    need(wanted["error_type"]=="RuntimeError" and bool(wanted["message"]),"whole original reference exception")
    code=10 if role=="default-second" else 6
    need(role in ("default-second","output-mutation","input-and-output-mutation"),"only original lifecycle refusals")
    named=dict(input=value,seed=seed,output=target)
    if gradient is not None:named["gradient"]=gradient
    before_physical=physical_snapshot(state,native,named);before=native.owner()
    native.error([(29,target,seed)],code)
    need(native.owner()==before,"failed backward restores every complete Owner byte")
    need(physical_snapshot(state,native,named)==before_physical,"failed backward preserves all public Storage bytes and Version metadata")
    step.update(native_status=code,owner_rollback_sha256=hashlib.sha256(before["bytes"]).hexdigest(),all_public_physical_state_unchanged=True)
    if code==10:
     engine=native.run([(58,target,seed,0)])[0]
     need(engine["value"]==10 and engine["payload"]==struct.pack("<4Q",10,0,0,GRAPH),"default second-backward diagnostics identify freed Saved and Rsqrt graph")
     need(physical_snapshot(state,native,named)==before_physical,"engine diagnostics preserve public tensors and gradients")
     step["extra_engine_diagnostic"]=dict(value=engine["value"],payload_hex=engine["payload"].hex())
    if wanted["gradient"] is None:need(native.run([(91,value)])[0]["value"]==0,"failed first backward leaves grad None")
    else:
     observed=native.run([(91,value)])[0]["value"];need(observed==gradient,"failed repeat retains existing public gradient")
     step["gradient"]=check_result(state,native,observed,wanted["gradient"],"gradient after refused repeat",counters)
    audit(state,native,"lifecycle full Owner after refusal")
   need(native.run([(91,root)])[0]["value"]==0,"lifecycle detached base receives no gradient");steps.append(step)
  for handle,name in ((value,"input"),(seed,"seed"),(target,"output")):
   check_result(state,native,handle,row["after"][name],"lifecycle complete final "+name,counters)
  native.phase="rsqrt-lifecycle-%02d-release"%index;strict.release(native,*dict.fromkeys(handles))
  before=native.owner();native.error([(13,value)],1);need(native.owner()==before,"released public input refuses atomically")
  terminal=life.counts(native.owner(),memory);life.assert_results(baseline,terminal,0);audit(state,native,"lifecycle complete release")
  results.append(dict(index=index,role=role,steps=steps,first_frame=first_frame,last_frame=native.frames,terminal_counts=terminal))
 need(len(results)==42,"all42 original lifecycle roles executed");return results
