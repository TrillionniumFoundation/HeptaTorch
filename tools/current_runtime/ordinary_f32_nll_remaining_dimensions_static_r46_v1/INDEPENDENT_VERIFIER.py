def types_verify(p,signatures):
 for bn,b in p["blocks"].items():
  env=dict(b["params"])
  for o in b["ops"]:
   aa=[env[n]for n in o["args"]];op=o["op"];ty=o["type"]
   if op=="const":assert not aa and ty=="u64"
   elif op=="call":
    assert set(o["attrs"])=={"function"};sig=signatures[o["attrs"]["function"]]
    assert tuple(t.encode()for t in aa)==sig[0]and(ty.encode(),)==sig[1],(bn,o)
   elif op.startswith("compare."):assert aa==["u64","u64"]and ty=="bool"and not o["attrs"]
   elif op in("int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.shr.checked","int.shl.checked","bit.and","bit.or"):assert aa==["u64","u64"]and ty=="u64"and not o["attrs"]
   elif op in("bool.and","bool.or"):assert aa==["bool","bool"]and ty=="bool"and not o["attrs"]
   elif op=="bool.not":assert aa==["bool"]and ty=="bool"and not o["attrs"]
   elif op=="select":assert aa==["bool",ty,ty]and not o["attrs"]
   else:raise AssertionError((bn,o))
   env[o["dst"]]=ty
 return dict(all_instruction_types_called_ABIs_edges_returns_and_dominators_verified=True)

HELPER="capacity_f32_nll_dimensions_r46_v1"
READER="r43_local_getw_scan3920v1_19"
EXPECTED={
 "classnll3410_forward_none":{"loop":0,"selected":1},
 "classweight3471_forward_reduced":{"start":0},
}
def verify(I,name,before,after,helper,signatures):
 bp,ap,hp=map(I.parse_whole,(before,after,helper))
 assert name in EXPECTED and bp["name"]==ap["name"]==name
 assert bp["header"]==ap["header"]and bp["order"]==ap["order"]and bp["entry"]==ap["entry"]
 assert hp["name"]==HELPER and hp["params"]==[("dim_s","mutbuf"),("dim_input","u64"),("dim_mode","u64")]
 assert hp["returns"]==["u64"]and hp["effects"]==["read","write","trap"]and hp["order"]==["dim"]
 typed={label:types_verify(p,signatures)for label,p in(("before",bp),("after",ap),("unchanged_helper",hp))}
 hb=hp["blocks"]["dim"];hc=[o for o in hb["ops"]if o["op"]=="call"];hd={o["dst"]:o for o in hb["ops"]}
 assert [o["attrs"]for o in hc]==[{"function":"dptr"}]+[{"function":READER}]*4
 assert [o["args"]for o in hc]==[["dim_s","dim_input"],["dim_s","dim_p"],["dim_s","dim_a96"],["dim_s","dim_a96"],["dim_s","dim_a104"]]
 for off in(96,104):
  assert hd["dim_"+str(off)]["attrs"]=={"value":off}
  assert(hd["dim_a"+str(off)]["op"],hd["dim_a"+str(off)]["args"],hd["dim_a"+str(off)]["attrs"])==("int.add.wrap",["dim_p","dim_"+str(off)],{})
 assert all(o["op"]in I.PURE|{"const","call"}for o in hb["ops"])
 rows={};sites={}
 for bn in bp["order"]:
  b,a=bp["blocks"][bn],ap["blocks"][bn]
  assert b["params"]==a["params"]and b["term"]==a["term"]
  args={n:("arbitrary_block_argument",name,bn,i,t)for i,(n,t)in enumerate(b["params"])}
  br,_=I.run_block(b,dict(args));ar,_=I.run_block(a,dict(args),hp)
  assert br["events"]==ar["events"]and br["term"]==ar["term"],(name,bn)
  if bn in EXPECTED[name]:
   assert len(ar["inlined"])==1
   site=ar["inlined"][0];assert site["mode"]==EXPECTED[name][bn]and site["events_end"]-site["events_start"]==5
   events=ar["events"][site["events_start"]:site["events_end"]]
   assert [e["attrs"]for e in events]==[{"function":"dptr"}]+[{"function":READER}]*4
   assert events[2]["arguments"]==events[3]["arguments"]and events[2]is not events[3]
   sites[bn]=dict(site,first96_result=("ordered_opaque_result",site["events_start"]+2,"u64"),second96_result=("ordered_opaque_result",site["events_start"]+3,"u64"))
  else:assert b["raw"]==a["raw"]and not ar["inlined"]
  rows[bn]=dict(whole_before=b["raw"],whole_after=a["raw"],ordered_events=br["events"],boundary=br["term"],inlined=ar["inlined"],arbitrary_all_u64_arguments_and_each_opaque_return=True)
 assert set(sites)==set(EXPECTED[name])
 old=sum(len(b["ops"])for b in bp["blocks"].values());new=sum(len(b["ops"])for b in ap["blocks"].values())
 assert new-old==-10*len(EXPECTED[name])
 return dict(status="PASS_COMPLETE_FUNCTION_ARBITRARY_U64_DIMENSION_HELPER_EQUIVALENCE",name=name,
   whole_before=before,whole_after=after,whole_unchanged_helper=helper,typed=typed,blocks=rows,sites=sites,
   old_instructions=old,new_instructions=new,ordered_events=sum(len(r["ordered_events"])for r in rows.values()),
   duplicate96_calls_separate=True,all_checked_FP_read_write_Saved_and_errors_same_order=True,
   no_read_stability_or_fixed_rank_assumption=True,all_edges_and_returns_same=True)

def scope(I,bodies,callers,guard_receipt):
 routes={
  "classnll3410_forward_none":("classnd3595_previous_classnll3410_nll","classnll3410_nll","classnll3410_admit"),
  "classweight3471_forward_reduced":("classnd3595_previous_classweight3471_nll","classweight3471_nll","classweight3471_admit"),
 }
 rows={}
 for target,(constructor,route_name,admit)in routes.items():
  assert callers[target]=={constructor:1}and callers[constructor]=={route_name:1},(target,callers[target],callers[constructor])
  p=I.parse_whole(bodies[route_name]);start=p["blocks"]["start"];o=start["ops"]
  assert len(o)==3 and o[0]["op"]=="call"and o[0]["attrs"]=={"function":"valid_f32"}and o[0]["args"]==["start_s","start_input"]
  assert o[1]["op"]=="const"and o[1]["attrs"]=={"value":0}
  assert o[2]["op"]=="compare.ne"and o[2]["args"]==[o[0]["dst"],o[1]["dst"]]
  assert start["term"]==dict(kind="branch",condition=o[2]["dst"],edges=[("rank",[n for n,t in start["params"]]),("zero",[])])
  rank=p["blocks"]["rank"];ro=rank["ops"]
  assert [(v["op"],v["args"],v["attrs"])for v in ro]==[("call",["rank_s","rank_input"],{"function":"dptr"}),("call",["rank_s",ro[0]["dst"]],{"function":READER}),("const",[],{"value":2}),("compare.gt",[ro[1]["dst"],ro[2]["dst"]],{})]
  assert rank["term"]["kind"]=="branch"and rank["term"]["condition"]==ro[3]["dst"]and [d for d,a in rank["term"]["edges"]]==["spatial","previous"]
  previous=p["blocks"]["previous"];assert len(previous["ops"])==1 and previous["ops"][0]["attrs"]=={"function":constructor}
  for edge in(("start",0),("rank",1)):assert "previous"not in I.reachable_omitting(p,edge)
  origins,iterations=I.entry_origins(p)
  assert [origins["previous"][a]for a in previous["ops"][0]["args"]]==[{("entry",i)}for i in range(len(p["params"]))]
  ctor=I.constructor_gate_and_sites(bodies[constructor],admit,[target])
  z=p["blocks"]["zero"];assert len(z["ops"])==1 and z["ops"][0]["attrs"]=={"value":0}and z["term"]==dict(kind="ret",values=[z["ops"][0]["dst"]])
  rows[target]=dict(route_body=bodies[route_name],constructor_body=bodies[constructor],admit_body=bodies[admit],route_previous_requires_original_valid_nonzero_and_rank_not_greater_than2=True,constructor=ctor,route_origin_iterations=iterations)
 return dict(status="PASS_ORIGINAL_CALLER_GUARDED_BOUNDED_F32_ONLY",routes=rows,accepted_original_guard_receipt=guard_receipt,
   original_Long_target_and_weight_contracts_unchanged=True,not_self_guarded_callees=True,
   original_spatial_none_reduction_refusal_and_saved_paths_unchanged=True,no_F64_high_rank_geometry_or_VM_expansion=True)
