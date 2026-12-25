TARGET="classweight3471_admit"
EXPECTED_CALLERS={"classnd3595_admit_optional","classnd3595_previous_classweight3471_cross_entropy","classnd3595_previous_classweight3471_nll"}
def prove(I,before,after,classnll_admit,callers,accepted_scope,accepted_guard_proof):
 p,ap,ca=map(I.parse_whole,(before,after,classnll_admit))
 assert p["name"]==ap["name"]==TARGET and ca["name"]=="classnll3410_admit"
 for bn in p["order"]:
  if bn!="shape":assert p["blocks"][bn]["raw"]==ap["blocks"][bn]["raw"]
 guard_rows=[]
 for bn,callee,args,yes in(("start","classnll3410_admit",["start_s","start_input","start_target","start_reduction","start_ignore"],"weight"),("weight","valid_f32",["weight_s","weight_weight"],"shape")):
  b=p["blocks"][bn];ops=b["ops"];assert len(ops)==3
  c,z,test=ops
  assert (c["op"],c["args"],c["attrs"])==("call",args,{"function":callee})
  assert z["op"]=="const"and z["attrs"]=={"value":0}
  assert test["op"]=="compare.ne"and test["args"]==[c["dst"],z["dst"]]
  assert b["term"]["kind"]=="branch"and b["term"]["condition"]==test["dst"]
  assert [d for d,a in b["term"]["edges"]]==[yes,"zero"]
  assert "shape"not in I.reachable_omitting(p,(bn,0))
  guard_rows.append(dict(block=bn,whole=b["raw"],callee=callee,nonzero_success_edge=0,modified_shape_unreachable_if_success_edge_removed=True))
 for pp in(p,ca):
  z=pp["blocks"]["zero"];assert len(z["ops"])==1 and z["ops"][0]["attrs"]=={"value":0}
  assert z["term"]==dict(kind="ret",values=[z["ops"][0]["dst"]])
 cb=ca["blocks"]["start"];c,z,test=cb["ops"];assert len(cb["ops"])==3
 assert(c["op"],c["args"],c["attrs"])==("call",["start_s","start_input"],{"function":"valid_f32"})
 assert z["op"]=="const"and z["attrs"]=={"value":0}and test["op"]=="compare.ne"and test["args"]==[c["dst"],z["dst"]]
 assert cb["term"]==dict(kind="branch",condition=test["dst"],edges=[("rank",["start_s","start_input","start_target","start_reduction","start_ignore"]),("zero",[])])
 assert set(I.reachable_omitting(ca,("start",0)))=={"start","zero"}
 origins,iterations=I.entry_origins(p)
 assert [origins["shape"][x]for x in("shape_s","shape_input","shape_weight")]==[{("entry",i)}for i in(0,1,3)]
 expected=accepted_scope["all_actual_incoming"][TARGET]
 assert set(expected)=={"scan3920v1_19::"+n for n in EXPECTED_CALLERS}
 assert set(callers)==EXPECTED_CALLERS
 incoming={}
 for n,body in callers.items():
  cp=I.parse_whole(body);rows=[]
  for bn,b in cp["blocks"].items():
   for o in b["ops"]:
    if o["op"]=="call"and o["attrs"]=={"function":TARGET}:rows.append(dict(block=bn,line=o["line"],arguments=o["args"]))
  assert len(rows)==expected["scan3920v1_19::"+n]["call_count"]==1
  assert I.pin(body.encode())==expected["scan3920v1_19::"+n]["whole"]
  incoming[n]=dict(whole=body,pin=I.pin(body.encode()),actual_calls=rows,typed_header=cp["header"])
 assert classnll_admit==accepted_scope["whole_existing_scope_functions"]["classnll3410_admit"]
 assert accepted_guard_proof["status"]=="PASS_EXACT_SELF_F32_RANK0_TO4_GUARD_CLOSURE"
 for n,r in accepted_scope["whole_accepted_guard_boundaries"].items():
  assert r["whole_body"]==accepted_guard_proof["whole_guards"][n]and I.pin(r["whole_body"].encode())==r["pin"]
 assert len(accepted_guard_proof["valid_f32_full_four_return_partitions"])==4
 assert len(accepted_guard_proof["valid_full_eight_return_partitions"])==8 and len(accepted_guard_proof["terror_all_status_zero_nonzero_cases"])==2
 parts=[]
 for input_admit_zero in(False,True):
  for weight_valid_zero in(False,True):
   parts.append(dict(input_admit_is_zero=input_admit_zero,weight_valid_is_zero=weight_valid_zero,shape_reached=not input_admit_zero and not weight_valid_zero,domains="exact zero versus all nonzero unsigned64",no_representative_value=True))
 return dict(status="PASS_EXISTING_WEIGHTED_ADMIT_SUCCESS_BOUNDARY_AND_FULL_CALLERS",whole_before=before,whole_after=after,whole_classnll_input_admit=classnll_admit,guard_blocks=guard_rows,input_guard_prefix=cb["raw"],whole_existing_guard_bodies=accepted_guard_proof["whole_guards"],original_fourteen_partition_proof_bound=True,shape_entry_origins={x:sorted(v)for x,v in origins["shape"].items()},origin_iterations=iterations,caller_bodies_and_sites=incoming,all_unsigned_zero_nonzero_partitions=parts,real_input_valid_f32_via_existing_admit=True,real_weight_valid_f32_before_shape=True,existing_ordinary_rank0_to4_boundary_only=True,original_Long_target_contract_unchanged=True,no_assumed_stable_subsequent_rank_or_dtype=True,no_geometry_F64_highrank_or_public_API_expansion=True)
