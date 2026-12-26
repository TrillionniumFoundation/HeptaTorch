import copy,re
HELPER="capacity_f32_sd_reduce_tensor_body_r46_v1"
KINDS={"sd_sum_tensor":47,"sd_mean_tensor_r46_v1":63324}
CARRIED=("b0","b2","b4","b6","b8","b10","b12","b14","b16")
def complete(P,before,after,helper):
 hp=P.parse_whole(helper)
 assert hp["name"]==HELPER and hp["entry"]=="b0"
 assert hp["effects"]==["read","write","trap"]and hp["returns"]==["u64"]
 assert hp["order"]==["b0","b1","b2","b3","b4","b6","b8","b10","b12","b14","b16"]
 assert len(hp["params"])==8 and len(hp["reachable"])==11
 all_defs=[]
 for n,b in hp["blocks"].items():
  all_defs += [v for v,t in b["params"]]+[o["dst"]for o in b["ops"]]
 assert len(all_defs)==len(set(all_defs))
 proofs={}
 for name,kind in KINDS.items():
  bp=P.parse_whole(before[name]);wp=P.parse_whole(after[name])
  assert wp["header"]==bp["header"]and wp["entry"]==bp["entry"]=="b0"
  assert bp["order"]==hp["order"]and bp["returns"]==hp["returns"]and bp["effects"]==hp["effects"]
  assert hp["params"][:-1]==bp["params"]and hp["params"][-1]==("sd_kind_b0","u64")
  assert wp["order"]==["b0"]and wp["params"]==bp["params"]
  w=wp["blocks"]["b0"];assert w["params"]==bp["params"]and len(w["ops"])==2
  k,c=w["ops"]
  assert k["op"]=="const"and k["type"]=="u64"and k["args"]==[]and k["attrs"]=={"value":kind}
  assert c["op"]=="call"and c["type"]=="u64"and c["attrs"]=={"function":HELPER}
  assert c["args"]==[n for n,t in bp["params"]]+[k["dst"]]
  assert w["term"]==dict(kind="ret",values=[c["dst"]])
  rows={};event_count=0
  for n in bp["order"]:
   b,h=bp["blocks"][n],hp["blocks"][n]
   extra=[("sd_kind_"+n,"u64")]if n in CARRIED else[]
   assert h["params"]==b["params"]+extra
   env={v:("arbitrary_block_argument",n,v,t)for v,t in b["params"]}
   henv=dict(env)
   if extra:henv[extra[0][0]]=P.constant("u64",kind)
   old,old_values=P.run_block(b,dict(env));new,new_values=P.run_block(h,henv)
   assert old["events"]==new["events"],(name,n,"ordered opaque or checked event mismatch")
   normalized=copy.deepcopy(new["term"])
   for edge in normalized.get("edges",[]):
    if edge["destination"]in CARRIED:
     assert edge["values"][-1]==P.constant("u64",kind),(name,n,"kind carry")
     edge["values"].pop()
   assert old["term"]==normalized,(name,n,"return/branch/edge mismatch")
   if n!="b16":
    assert [o["line"]for o in b["ops"]]==[o["line"]for o in h["ops"]],(name,n,"changed original operation")
   else:
    assert len(b["ops"])==5 and len(h["ops"])==4
    assert b["ops"][3]["op"]=="const"and b["ops"][3]["attrs"]=={"value":kind}
    assert [o["line"]for o in b["ops"][:3]]==[o["line"]for o in h["ops"][:3]]
    assert old["events"][-1]["attrs"]=={"function":"record"}
    assert old["events"][-1]["arguments"][2]==P.constant("u64",kind)
   if n in("b1","b3"):assert b["raw"]==h["raw"]
   event_count+=len(old["events"])
   rows[n]=dict(original_complete_block=b["raw"],helper_complete_block=h["raw"],
    complete_ordered_opaque_events=old["events"],complete_original_boundary=old["term"],
    helper_boundary_with_kind=new["term"],normalized_helper_boundary=normalized,
    arbitrary_all_u64_inputs_and_each_read_result=True)
  proofs[name]=dict(kind=kind,original_complete=before[name],wrapper_complete=after[name],
   blocks=rows,all11_original_blocks_related=True,static_ordered_events=event_count,
   wrapper_has_only_constant_call_return=True,success_and_each_failure_path_equal=True)
 assert set(proofs)==set(before)==set(after)==set(KINDS)
 return dict(schema="r46-sum-mean-complete-opaque-cfg-equivalence-v1",
  complete_helper=helper,wrappers=proofs,constant_mode_carried_on_each_success_edge=True,
  geometry_arithmetic_and_memory_are_opaque_and_unchanged=True,
  each_read_result_is_independent=True,no_tensor_or_gradient_execution=True)
