import copy,re
SHARED="capacity_f32_nll_shared_cascade_r46_v1"
COUNT="capacity_f32_nll_cascade_count_r46_v1"
DIM="capacity_f32_nll_dimensions_r46_v1"
MODES={"classnd3595_cascade":1,"classweight3471_cascade":0}
COUNT_BLOCKS=("loop",)+tuple("cascade"+str(i)for i in range(7))
def unique(p):
 names=[n for b in p["blocks"].values()for n,t in b["params"]]+[o["dst"]for b in p["blocks"].values()for o in b["ops"]]
 assert len(names)==len(set(names)),p["name"]
 assert max(len(b["params"])for b in p["blocks"].values())<=16
def run(P,p,name,arguments,count,dimensions,follow_loss=False):
 events=[];inlined=[]
 def block(b,e):
  for o in b["ops"]:
   aa=[e[a]for a in o["args"]]
   callee=None
   if o["op"]=="call":
    if count is not None and o["attrs"]=={"function":COUNT}:callee=count
    elif dimensions is not None and o["attrs"]=={"function":DIM}:callee=dimensions
   if callee is not None:
    begin=len(events);value=whole(callee,aa)
    inlined.append(dict(name=callee["name"],arguments=aa,event_start=begin,event_end=len(events),returned=value))
   elif o["op"]=="const"or o["op"]in P.PURE:value=P.pure_expression(o["op"],o["type"],aa,o["attrs"])
   else:
    assert o["op"]=="call"or(o["op"].startswith("int.")and o["op"].endswith(".checked")),(b["name"],o)
    events.append(dict(op=o["op"],type=o["type"],arguments=aa,attrs=o["attrs"],rawattrs=o["rawattrs"]))
    value=("ordered_opaque_result",len(events)-1,o["type"])
   e[o["dst"]]=value
  t=b["term"]
  if t["kind"]=="ret":return dict(kind="ret",values=[e[a]for a in t["values"]])
  r=dict(kind=t["kind"],edges=[dict(destination=d,values=[e[a]for a in aa])for d,aa in t["edges"]])
  if t["kind"]=="branch":r["condition"]=e[t["condition"]]
  return r
 def whole(f,aa):
  n=f["entry"]
  for step in range(8):
   b=f["blocks"][n];assert len(b["params"])==len(aa)
   term=block(b,{v:a for(v,t),a in zip(b["params"],aa)})
   if term["kind"]=="ret":
    assert len(term["values"])==1;return term["values"][0]
   if term["kind"]=="jump":edge=term["edges"][0]
   else:
    condition=term["condition"];assert P.is_constant(condition)and condition[1]=="bool"
    edge=term["edges"][0 if condition[2]else 1]
   n,aa=edge["destination"],edge["values"]
  raise AssertionError("fixed acyclic helper exceeded eight blocks")
 b=p["blocks"][name];assert len(arguments)==len(b["params"])
 term=block(b,{v:a for(v,t),a in zip(b["params"],arguments)})
 if follow_loss:
  assert name=="loss"and not events and term["kind"]=="branch"and P.is_constant(term["condition"])
  edge=term["edges"][0 if term["condition"][2]else 1]
  assert edge["destination"]in("nd_loss","weighted_loss")
  b=p["blocks"][edge["destination"]];assert len(b["params"])==len(edge["values"])
  term=block(b,{v:a for(v,t),a in zip(b["params"],edge["values"])})
 return dict(events=events,term=term,inlined=inlined)
def complete(P,before,after,new,dimensions):
 h=P.parse_whole(new[SHARED]);c=P.parse_whole(new[COUNT]);d=P.parse_whole(dimensions)
 assert set(new)=={SHARED,COUNT}and h["name"]==SHARED and c["name"]==COUNT
 assert h["returns"]==c["returns"]==d["returns"]==["u64"]
 assert h["effects"]==c["effects"]==d["effects"]==["read","write","trap"]
 assert len(h["params"])==7 and len(c["params"])==4
 assert h["entry"]==c["entry"]=="start"and c["order"]==["start","weighted","nd"]
 assert len(h["order"])==24 and d["name"]==DIM and d["order"]==["dim"]
 for p in(h,c,d):unique(p)
 dh=d["blocks"]["dim"];calls=[o for o in dh["ops"]if o["op"]=="call"]
 assert [o["attrs"]for o in calls]==[{"function":"dptr"}]+[{"function":"r43_local_getw_scan3920v1_19"}]*4
 assert [o["args"]for o in calls]==[["dim_s","dim_input"],["dim_s","dim_p"],["dim_s","dim_a96"],["dim_s","dim_a96"],["dim_s","dim_a104"]]
 assert set(before)==set(after)==set(MODES)
 proofs={}
 for name,mode in MODES.items():
  b=P.parse_whole(before[name]);w=P.parse_whole(after[name]);unique(b);unique(w)
  assert w["header"]==b["header"]and w["entry"]==b["entry"]=="start"and w["params"]==b["params"]
  assert w["order"]==["start"]and len(b["order"])==22
  assert [n for n in h["order"]if n not in("nd_loss","weighted_loss")]==b["order"]
  wb=w["blocks"]["start"];assert len(wb["ops"])==2
  k,call=wb["ops"]
  assert k["op"]=="const"and k["type"]=="u64"and k["args"]==[]and k["attrs"]=={"value":mode}
  assert call["op"]=="call"and call["type"]=="u64"and call["attrs"]=={"function":SHARED}
  assert call["args"]==[n for n,t in b["params"]]+[k["dst"]]
  assert wb["term"]==dict(kind="ret",values=[call["dst"]])
  rows={};opaque=0;count_sites=0;dimension_sites=0
  for bn in b["order"]:
   bb,hb=b["blocks"][bn],h["blocks"][bn];extra=bn!="finish"
   assert hb["params"][:len(bb["params"])]==bb["params"]
   assert len(hb["params"])==len(bb["params"])+(1 if extra else 0)
   if extra:assert hb["params"][-1]==("cascade_mode_"+bn,"u64")
   aa=[("arbitrary_block_argument",bn,i,t)for i,(n,t)in enumerate(bb["params"])]
   old=run(P,b,bn,aa,None,d)
   fresh=run(P,h,bn,aa+([P.constant("u64",mode)]if extra else[]),c,d,follow_loss=bn=="loss")
   boundary=copy.deepcopy(fresh["term"])
   for edge in boundary.get("edges",[]):
    if edge["destination"]!="finish":
     assert edge["values"][-1]==P.constant("u64",mode),(name,bn,"mode lost")
     edge["values"].pop()
   assert old["events"]==fresh["events"],(name,bn,"complete ordered effects")
   assert old["term"]==boundary,(name,bn,"whole branch/edge/return")
   cc=[r for r in fresh["inlined"]if r["name"]==COUNT]
   assert len(cc)==(1 if bn in COUNT_BLOCKS else 0)
   count_sites+=len(cc)
   for row in fresh["inlined"]:
    if row["name"]==DIM:
     assert row["event_end"]-row["event_start"]==5
     es=fresh["events"][row["event_start"]:row["event_end"]]
     assert [e["attrs"]["function"]for e in es]==["dptr"]+["r43_local_getw_scan3920v1_19"]*4
     assert es[2]["arguments"]==es[3]["arguments"]and es[2]is not es[3]
     dimension_sites+=1
   opaque+=len(old["events"])
   fragments=[hb["raw"]]
   if bn=="loss":fragments.append(h["blocks"]["weighted_loss"if mode==0 else"nd_loss"]["raw"])
   rows[bn]=dict(original_complete_block=bb["raw"],helper_complete_blocks=fragments,
    complete_ordered_events=old["events"],complete_original_boundary=old["term"],
    complete_helper_boundary=fresh["term"],normalized_helper_boundary=boundary,
    complete_inlined_count_and_dimensions=fresh["inlined"],
    all_block_arguments_and_each_opaque_result_independent=True)
  assert count_sites==8 and dimension_sites==(9 if mode==0 else 0)
  assert opaque==(76 if mode==0 else 45)
  proofs[name]=dict(mode=mode,whole_before=before[name],whole_wrapper=after[name],blocks=rows,
   complete_blocks=22,ordered_events=opaque,count_helper_sites=count_sites,dimensions_sites=dimension_sites)
 return dict(schema="r46-two-nll-cascade-complete-opaque-cfg-equivalence-v1",wrappers=proofs,
  complete_shared_helper=new[SHARED],complete_count_helper=new[COUNT],complete_unchanged_dimensions=dimensions,
  all44_original_blocks_related=True,all_u64_block_values_and_read_returns_arbitrary=True,
  all_FP_Saved_memory_errors_checked_and_geometry_callees_opaque_unchanged=True,
  all_loop_backedges_and_each_independent_count_read_preserved=True,
  original_eight_partial_sums_and_seven_carry_levels_preserved=True,
  no_new_tensor_or_gradient_execution=True)
def scope(P,whole,incoming):
 # Exact complete bodies are bound to the frozen4410 runtime by the controller.
 constructors={
  "classnd3595_nll":("classnd3595_admit_optional",{"classnd3595_forward_none","classnd3595_forward_reduced"}),
  "classnd3595_previous_classweight3471_nll":("classweight3471_admit",{"classweight3471_forward_none","classweight3471_forward_reduced"}),
 }
 gate={n:P.constructor_gate_and_sites(whole[n],guard,targets)for n,(guard,targets)in constructors.items()}
 forward={}
 for name,target in(("classnd3595_forward_reduced","classnd3595_cascade"),("classweight3471_forward_reduced","classweight3471_cascade")):
  p=P.parse_whole(whole[name]);states,iterations=P.entry_origins(p);sites=[]
  for bn,b in p["blocks"].items():
   env={n:set(v)for n,v in states[bn].items()}
   for o in b["ops"]:
    if o["op"]=="call"and o["attrs"]=={"function":target}:
     assert all(env[a]=={("entry",i)}for i,a in enumerate(o["args"][:4]))
     sites.append(dict(block=bn,complete_line=o["line"],four_original_origins=[sorted(env[a])for a in o["args"][:4]]))
    env[o["dst"]]={("local",bn,o["dst"])}
  assert len(sites)==2
  forward[name]=dict(whole_body=whole[name],sites=sites,origin_iterations=iterations)
 def valid_entry(name,yes):
  p=P.parse_whole(whole[name]);b=p["blocks"][p["entry"]];oo=b["ops"];tt=b["term"]
  assert len(oo)==3 and oo[0]["op"]=="call"and oo[0]["attrs"]=={"function":"valid_f32"}
  assert oo[0]["args"]==[p["params"][0][0],p["params"][1][0]]
  assert oo[1]["op"]=="const"and oo[1]["attrs"]=={"value":0}
  assert oo[2]["op"]=="compare.ne"and oo[2]["args"]==[oo[0]["dst"],oo[1]["dst"]]
  assert tt["kind"]=="branch"and tt["condition"]==oo[2]["dst"]and[d for d,a in tt["edges"]]==[yes,"zero"]
  return p
 nd=valid_entry("classnd3595_admit","target")
 rank=nd["blocks"]["rank"];defs={o["dst"]:o for o in rank["ops"]}
 assert defs["v24"]["attrs"]=={"value":3}and defs["v26"]["attrs"]=={"value":4}
 assert defs["v25"]["op"]=="compare.ge"and defs["v25"]["args"]==["v22","v24"]
 assert defs["v27"]["op"]=="compare.le"and defs["v27"]["args"]==["v22","v26"]
 assert defs["v28"]["op"]=="bool.and"and defs["v28"]["args"]==["v25","v27"]
 assert defs["v32"]["op"]=="bool.and"and defs["v32"]["args"][0]=="v28"
 assert defs["v40"]["op"]=="bool.and"and defs["v40"]["args"][0]=="v32"
 assert rank["term"]["condition"]=="v40"and rank["term"]["edges"][0][0]=="shape"
 valid_entry("classnd3595_previous_classnll3410_admit","target")
 routes={}
 for name in("classweight3471_nll","classnll3410_nll","classnll3410_admit"):
  p=valid_entry(name,"rank");b=p["blocks"]["rank"];oo=b["ops"]
  assert oo[0]["attrs"]=={"function":"dptr"}and oo[2]["attrs"]=={"value":2}
  assert oo[3]["op"]=="compare.gt"and oo[3]["args"]==[oo[1]["dst"],oo[2]["dst"]]
  assert b["term"]["kind"]=="branch"and[d for d,a in b["term"]["edges"]]==["spatial","previous"]
  routes[name]=dict(whole_body=whole[name],original_valid_f32_success_and_rank_partition=True)
 # The optional gate and weighted gate remain complete original functions;
 # every branch delegates to an original successful admission, never this transform.
 optional=P.parse_whole(whole["classnd3595_admit_optional"])
 assert optional["order"]==["start","weighted","plain"]
 for bn,callee in(("weighted","classweight3471_admit"),("plain","classnd3595_admit")):
  b=optional["blocks"][bn];assert len(b["ops"])==1 and b["ops"][0]["attrs"]=={"function":callee}
  assert b["term"]==dict(kind="ret",values=[b["ops"][0]["dst"]])
 weighted=P.parse_whole(whole["classweight3471_admit"])
 assert weighted["blocks"]["start"]["ops"][0]["attrs"]=={"function":"classnll3410_admit"}
 assert weighted["blocks"]["start"]["term"]["edges"][0][0]=="weight"
 assert weighted["blocks"]["weight"]["ops"][0]["attrs"]=={"function":"valid_f32"}
 assert weighted["blocks"]["weight"]["term"]["edges"][0][0]=="shape"
 return dict(complete_original_functions=whole,complete_current_runtime_incoming=incoming,
  constructor_gates=gate,forward_cascade_sites=forward,complete_original_routes=routes,
  original_ordinary_F32_success_gates_and_rank_partitions_unchanged=True,
  original_nd_rank3_or4_geometry_callee_opaque_and_unchanged=True,
  no_new_dtype_rank_or_failure_scope=True)
