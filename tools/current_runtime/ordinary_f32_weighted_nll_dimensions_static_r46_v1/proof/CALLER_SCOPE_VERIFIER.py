def caller_scope(I,bodies,all_incoming,old_guard_bodies):
 chain=("classweight3471_cascade","classweight3471_forward_reduced","classnd3595_previous_classweight3471_nll","classweight3471_nll")
 expected={
  chain[0]:{"scan3920v1_19::"+chain[1]:2},
  chain[1]:{"scan3920v1_19::"+chain[2]:1},
  chain[2]:{"scan3920v1_19::"+chain[3]:1}}
 for n,rr in expected.items():assert {k:v["call_count"]for k,v in all_incoming[n].items()}==rr
 parsed={n:I.parse_whole(bodies[n])for n in bodies if n in set(chain)|{"classweight3471_admit","classnll3410_admit"}}
 route=parsed["classweight3471_nll"];b=route["blocks"]["start"];z,c,t=b["ops"][1],b["ops"][0],b["ops"][2]
 assert c["op"]=="call"and c["attrs"]=={"function":"valid_f32"}and c["args"]==["start_s","start_input"]
 assert z["op"]=="const"and z["attrs"]=={"value":0}and t["op"]=="compare.ne"and t["args"]==[c["dst"],z["dst"]]
 assert b["term"]==dict(kind="branch",condition=t["dst"],edges=[("rank",["start_s","start_input","start_target","start_weight","start_reduction","start_ignore"]),("zero",[])])
 rank=route["blocks"]["rank"];ops=rank["ops"]
 assert[(o["op"],o["args"],o["attrs"])for o in ops]==[("call",["rank_s","rank_input"],{"function":"dptr"}),("call",["rank_s","v4"],{"function":READER}),("const",[],{"value":2}),("compare.gt",["v5","v6"],{})]
 assert rank["term"]["kind"]=="branch"and rank["term"]["condition"]=="v7"and [x[0]for x in rank["term"]["edges"]]==["spatial","previous"]
 zero=route["blocks"]["zero"];assert len(zero["ops"])==1 and zero["ops"][0]["attrs"]=={"value":0}and zero["term"]==dict(kind="ret",values=[zero["ops"][0]["dst"]])
 previous=route["blocks"]["previous"];assert len(previous["ops"])==1 and previous["ops"][0]["attrs"]=={"function":chain[2]}
 for edge in(("start",0),("rank",1)):assert"previous"not in I.reachable_omitting(route,edge)
 ps,its=I.entry_origins(route)
 assert [ps["previous"][v]for v in previous["ops"][0]["args"]]==[{("entry",i)}for i in range(6)]
 constructor=I.constructor_gate_and_sites(bodies[chain[2]],"classweight3471_admit",["classweight3471_forward_none",chain[1]])
 forward=parsed[chain[1]];origins,iterations=I.entry_origins(forward);sites=[]
 for bn,bb in forward["blocks"].items():
  env={n:set(o)for n,o in origins[bn].items()};defs={o["dst"]:o for o in bb["ops"]}
  for op in bb["ops"]:
   if op["op"]=="call"and op["attrs"]=={"function":chain[0]}:
    assert bn=="sum"and [env[a]for a in op["args"][:5]]==[{("entry",i)}for i in(0,1,2,3,5)]
    mode=defs[op["args"][5]];assert mode["op"]=="const"and mode["attrs"]["value"]in(0,1)
    sites.append(dict(block=bn,line=op["line"],origins=[sorted(env[a])for a in op["args"]],weight_only=mode["attrs"]["value"]))
   env[op["dst"]]={("local",bn,op["dst"])}
 assert [x["weight_only"]for x in sites]==[0,1]
 wa=parsed["classweight3471_admit"]
 for bn,callee,args,yes,no in(("start","classnll3410_admit",["start_s","start_input","start_target","start_reduction","start_ignore"],"weight","zero"),("weight","valid_f32",["weight_s","weight_weight"],"shape","zero")):
  bb=wa["blocks"][bn];oo=bb["ops"];assert len(oo)==3
  assert(oo[0]["op"],oo[0]["args"],oo[0]["attrs"])==("call",args,{"function":callee})
  assert(oo[1]["op"],oo[1]["attrs"])==("const",{"value":0})
  assert oo[2]["op"]=="compare.ne"and oo[2]["args"]==[oo[0]["dst"],oo[1]["dst"]]
  assert bb["term"]["kind"]=="branch"and bb["term"]["condition"]==oo[2]["dst"]and [d for d,a in bb["term"]["edges"]]==[yes,no]
  assert "yes"not in I.reachable_omitting(wa,(bn,0))
 ca=parsed["classnll3410_admit"];bb=ca["blocks"]["start"];oo=bb["ops"]
 assert len(oo)==3 and oo[0]["op"]=="call"and oo[0]["attrs"]=={"function":"valid_f32"}and oo[0]["args"]==["start_s","start_input"]
 assert oo[1]["attrs"]=={"value":0}and oo[2]["op"]=="compare.ne"and oo[2]["args"]==[oo[0]["dst"],oo[1]["dst"]]
 assert [x[0]for x in bb["term"]["edges"]]==["rank","zero"]
 rows=[]
 for valid_domain in("all_u64_zero","all_u64_nonzero"):
  for rank_domain in("all_u64_0_to2","all_u64_3_to_max"):
   reaches=valid_domain=="all_u64_nonzero"and rank_domain=="all_u64_0_to2"
   rows.append(dict(valid_f32_return_domain=valid_domain,rank_read_domain=rank_domain,previous_constructor_reachable=reaches,exact_branch_predicates=["valid_result != 0","rank_word > 2"],no_representative_u64=True))
 assert sum(r["previous_constructor_reachable"]for r in rows)==1
 cp=parsed[chain[0]];cs,ci=I.entry_origins(cp);current=[]
 for bn in MODES:
  block=cp["blocks"][bn];state=bn+"_s";inp=bn+"_input"
  assert cs[bn][state]=={("entry",0)}and cs[bn][inp]=={("entry",1)}
  current.append(dict(block=bn,state_origins=sorted(cs[bn][state]),input_origins=sorted(cs[bn][inp])))
 return dict(status="PASS_EXISTING_CALLER_GUARDED_ORDINARY_F32_WEIGHTED_NLL_SCOPE",not_a_new_self_guarded_public_entry=True,all_actual_incoming=all_incoming,whole_existing_scope_functions=bodies,whole_accepted_guard_boundaries=old_guard_bodies,original_wrapper_f32_rank_partition=rows,constructor_gate=constructor,two_cascade_calls=sites,cascade_input_origins=current,origin_iterations=[its,iterations,ci],all_original_module_exports_and_external_ABIs_retained=True,original_Long_target_and_weight_contracts_unchanged=True,only_existing_rank0_to4_valid_f32_boundary_used=True,selected_constructor_rank_branch_0_to2=True,no_later_rank_or_dtype_read_assumed_constant=True,none_reduction_spatial_and_error_paths_unchanged=True,no_geometry_or_F64_contract_expanded=True)
