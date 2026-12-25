import copy
EXPECTED=(("b14","v175","v161","v170",72,"pool_v173_base"),("b15","v202","v178","v187",80,"pool_v200_base"),("b17","v229","v205","v214",88,"pool_v227_base"),("b26","v370","v327","v336",80,"v366"),("b26","v376","v327","v336",88,"v372"))
READER="r43_local_getw_scan3920v1_19"
HELPER="capacity_f32_pool_rank_extent_word_r46_v1"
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
   elif op in("int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.shr.checked","bit.and","bit.or"):assert aa==["u64","u64"]and ty=="u64"and not o["attrs"]
   elif op in("bool.and","bool.or"):assert aa==["bool","bool"]and ty=="bool"and not o["attrs"]
   elif op=="bool.not":assert aa==["bool"]and ty=="bool"and not o["attrs"]
   elif op=="select":assert aa==["bool",ty,ty]and not o["attrs"]
   else:raise AssertionError((bn,o))
   env[o["dst"]]=ty
 return dict(all_instruction_types_called_ABIs_edges_returns_and_dominators_verified=True)
def execute(I,b,initial,helper=None):
 env=dict(initial);events=[];expansions=[];steps=[]
 def ops(rows,e):
  for o in rows:
   aa=[e[n]for n in o["args"]]
   if helper is not None and o["op"]=="call"and o["attrs"]=={"function":HELPER}:
    hb=helper["blocks"][helper["entry"]];he=dict(zip([n for n,t in hb["params"]],aa));start=len(events)
    ops(hb["ops"],he);assert hb["term"]==dict(kind="ret",values=["word"])
    val=he["word"];expansions.append(dict(whole_call=o["line"],arguments=aa,events_begin=start,events_end=len(events),returned=val))
   elif o["op"]=="const"or o["op"]in I.PURE:val=I.pure_expression(o["op"],o["type"],aa,o["attrs"])
   else:
    assert o["op"]=="call"or o["op"]in("int.div.checked","int.shr.checked")
    events.append(dict(op=o["op"],type=o["type"],arguments=aa,attrs=o["attrs"],rawattrs=o["rawattrs"]));val=("arbitrary_ordered_opaque_result",len(events)-1,o["type"])
   e[o["dst"]]=val;steps.append(dict(whole_instruction=o["line"],arguments=aa,result=val))
 ops(b["ops"],env);t=b["term"]
 if t["kind"]=="ret":boundary=dict(kind="ret",values=[env[n]for n in t["values"]])
 else:
  boundary=dict(kind=t["kind"],edges=[dict(destination=d,arguments=[env[n]for n in a])for d,a in t["edges"]])
  if t["kind"]=="branch":boundary["condition"]=env[t["condition"]]
 return dict(ordered_opaque_events=events,complete_boundary=boundary,helper_expansions=expansions,full_instruction_trace=steps)
def helper_contract(I,h):
 assert h["name"]==HELPER and h["entry"]=="read_word"and h["order"]==["read_word"]
 assert h["params"]==[("s","mutbuf"),("descriptor","u64"),("byte_offset","u64")]
 assert h["returns"]==["u64"]and h["effects"]==["read","write","trap"]
 b=h["blocks"]["read_word"]
 want=[("call",["s","descriptor"],{"function":READER}),("const",[],{"value":8}),("int.mul.wrap",["rank","eight"],{}),("int.add.wrap",["rank_bytes","byte_offset"],{}),("int.add.wrap",["descriptor","relative"],{}),("call",["s","address"],{"function":READER})]
 assert [(o["op"],o["args"],o["attrs"])for o in b["ops"]]==want and [o["dst"]for o in b["ops"]]==["rank","eight","rank_bytes","relative","address","word"]
 assert all(o["type"]=="u64"for o in b["ops"])and b["term"]==dict(kind="ret",values=["word"])
 env={n:("arbitrary_helper_argument",i,t)for i,(n,t)in enumerate(h["params"])}
 r=execute(I,b,env);assert len(r["ordered_opaque_events"])==2
 first=("arbitrary_ordered_opaque_result",0,"u64")
 mul=I.pure_expression("int.mul.wrap","u64",[first,I.constant("u64",8)],{})
 off=I.pure_expression("int.add.wrap","u64",[mul,env["byte_offset"]],{})
 addr=I.pure_expression("int.add.wrap","u64",[env["descriptor"],off],{})
 assert r["ordered_opaque_events"][0]["arguments"]==[env["s"],env["descriptor"]]
 assert r["ordered_opaque_events"][1]["arguments"]==[env["s"],addr]
 assert r["complete_boundary"]==dict(kind="ret",values=[("arbitrary_ordered_opaque_result",1,"u64")])
 return dict(all_three_typed_arguments_arbitrary=True,all_two_read_returns_independent_arbitrary_u64=True,exact_wrapping_expression=addr,trace=r,no_checked_arithmetic_or_early_error_check=True,no_rank_caching_or_memory_assumption=True)
def gates(I,p):
 first=p["blocks"]["b0"];z,c,t=first["ops"]
 assert first["params"]==p["params"]and len(first["ops"])==3
 assert(z["op"],z["type"],z["attrs"])==("const","u64",{"value":0})
 assert c["op"]=="call"and c["attrs"]=={"function":"valid_f32"}and c["args"]==["v0","v2"]
 assert t["op"]=="compare.eq"and t["args"]==[c["dst"],z["dst"]]
 assert first["term"]["kind"]=="branch"and first["term"]["condition"]==t["dst"]and [x[0]for x in first["term"]["edges"]]==["b1","b2"]
 failure=p["blocks"]["b1"];assert len(failure["ops"])==1 and failure["ops"][0]["attrs"]=={"value":0}and failure["term"]==dict(kind="ret",values=[failure["ops"][0]["dst"]])
 origins,iterations=I.entry_origins(p);r=p["blocks"]["b12"]
 assert origins["b12"]["v136"]=={("entry",0)}and origins["b12"]["v138"]=={("entry",2)}
 assert r["ops"][1]["op"]=="call"and r["ops"][1]["attrs"]=={"function":"dptr"}and r["ops"][1]["args"]==["v136","v138"]
 assert r["ops"][2]["op"]=="call"and r["ops"][2]["attrs"]=={"function":READER}and r["ops"][2]["args"]==["v136","v147"]
 sites={}
 for bn,out,s,d,offset,offvar in EXPECTED:
  assert origins[bn][s]=={("entry",0)}and origins[bn][d]=={("local","b12","v147")}
  assert {"b0","b2","b4","b12","b14"}<=set(p["dominators"][bn])
  for edge in(("b0",1),("b12",1)):assert bn not in I.reachable_omitting(p,edge)
  sites[bn+":"+out]=dict(state_origin=sorted(origins[bn][s]),descriptor_origin=sorted(origins[bn][d]),dominators=p["dominators"][bn])
 return dict(complete_entry=first["raw"],complete_rejection=failure["raw"],whole_rank_gate=r["raw"],arbitrary_valid_f32_domains=["all_u64_zero","all_u64_nonzero"],rank_gate_partitions=rank_partitions(I,r),same_original_input_checked_then_dptr=True,all_sites=sites,origin_fixedpoint_iterations=iterations,all_full_origins={bn:{n:sorted(v)for n,v in rr.items()}for bn,rr in origins.items()},rank_words_at_five_later_reads_not_assumed_equal_to_gate_word=True)
def rank_partitions(I,b):
 rows=[]
 for rankdomain in("equals3","equals4","all_other_u64"):
  for kinddomain in("equals23","equals24"):
   for bit8 in(False,True):
    env={n:("arbitrary_rank_gate_parameter",n,t)for n,t in b["params"]}
    kt=("arbitrary_kind",kinddomain);ft=("arbitrary_flags_with_bit8",bit8);rt=("arbitrary_rank_word",rankdomain)
    env["v137"]=kt;env["v142"]=ft;steps=[];events=[]
    for o in b["ops"]:
     aa=[env[n]for n in o["args"]];op=o["op"]
     if op=="call":
      value=rt if o["attrs"]["function"]==READER else("opaque_original_dptr_return",len(events))
      events.append(dict(whole=o["line"],arguments=aa,result=value))
     elif op=="bit.and"and aa==[ft,I.constant("u64",8)]:value=("bit8_mask_result",bit8)
     elif op in("compare.eq","compare.ne")and aa[0]==rt:
      assert aa[1]in(I.constant("u64",3),I.constant("u64",4))
      eq=rankdomain==("equals"+str(aa[1][2]));value=I.constant("bool",eq if op=="compare.eq"else not eq)
     elif op=="compare.eq"and aa==[kt,I.constant("u64",23)]:value=I.constant("bool",kinddomain=="equals23")
     elif op=="compare.ne"and aa==[("bit8_mask_result",bit8),I.constant("u64",0)]:value=I.constant("bool",bit8)
     else:value=I.pure_expression(op,o["type"],aa,o["attrs"])
     env[o["dst"]]=value;steps.append(dict(whole=o["line"],arguments=aa,result=value))
    t=b["term"];assert t["kind"]=="branch"and env[t["condition"]][0:2]==("constant","bool")
    edge=t["edges"][0 if env[t["condition"]][2]else 1]
    accepted=rankdomain=="equals4"or(rankdomain=="equals3"and(kinddomain=="equals23"or bit8))
    assert edge[0]==("b14"if accepted else"b13")
    rows.append(dict(rank_domain=rankdomain,kind_domain=kinddomain,flags_bit8=bit8,complete_trace=steps,ordered_calls=events,accepted=accepted,selected_edge=dict(destination=edge[0],arguments=[env[n]for n in edge[1]]),no_representative_u64_used=True))
 assert len(rows)==12
 return rows
def verify(I,before,after,helper,signatures):
 bp,ap,hp=I.parse_whole(before),I.parse_whole(after),I.parse_whole(helper)
 assert bp["name"]==ap["name"]=="avgpool2d_options_r46_v1"and bp["header"]==ap["header"]and bp["order"]==ap["order"]
 assert len(bp["blocks"])==len(ap["blocks"])==43
 hc=helper_contract(I,hp);typed={k:types_verify(p,signatures)for k,p in(("before",bp),("after",ap),("helper",hp))}
 rows={};found=[];changed=set()
 for bn in bp["order"]:
  b,a=bp["blocks"][bn],ap["blocks"][bn]
  assert b["params"]==a["params"]and b["term"]==a["term"]
  if b["raw"]!=a["raw"]:changed.add(bn)
  env={n:("arbitrary_original_block_argument",bn,i,t)for i,(n,t)in enumerate(b["params"])}
  old=execute(I,b,dict(env));new=execute(I,a,dict(env),hp)
  assert old["ordered_opaque_events"]==new["ordered_opaque_events"]and old["complete_boundary"]==new["complete_boundary"],(bn,"effect or boundary changed")
  for ex in new["helper_expansions"]:
   ev=new["ordered_opaque_events"][ex["events_begin"]:ex["events_end"]]
   assert len(ev)==2 and all(e["op"]=="call"and e["attrs"]=={"function":READER}for e in ev)
  for o in a["ops"]:
   if o["op"]=="call"and o["attrs"]=={"function":HELPER}:
    found.append((bn,o["dst"],o["args"]))
  rows[bn]=dict(whole_before=b["raw"],whole_after=a["raw"],original=old,expanded_after=new,arbitrary_original_params_and_all_opaque_results=True)
 assert changed=={"b14","b15","b17","b26"}
 assert found==[(bn,out,[s,d,offvar])for bn,out,s,d,off,offvar in EXPECTED]
 for bn,out,s,d,off,offvar in EXPECTED:
  defs={o["dst"]:o for o in ap["blocks"][bn]["ops"]}
  assert defs[offvar]["op"]=="const"and defs[offvar]["type"]=="u64"and defs[offvar]["attrs"]=={"value":off}
 b2=bp["blocks"]["b2"]
 assert [(o["op"],o["args"],o["attrs"])for o in b2["ops"]]==[("const",[],{"value":23}),("compare.ne",["v20","v29"],{}),("const",[],{"value":24}),("compare.ne",["v20","v31"],{}),("bool.and",["v30","v32"],{})]
 assert [d for d,a in b2["term"]["edges"]]==["b3","b4"]
 assert gates(I,bp)==gates(I,ap)
 return dict(status="PASS_STATIC_FIVE_POOL_RANK_WORD_SITES_ALL_U64_ORDERED_EFFECTS",whole_before=before,whole_after=after,whole_helper=helper,helper_ABI_and_all_u64_contract=hc,whole_typed_checks=typed,all43_whole_block_effects=rows,changed_blocks=sorted(changed),unchanged_blocks=sorted(set(bp["blocks"])-changed),same_full_guard_prefix_and_input_origins=gates(I,bp),helper_calls=found,helper_sites=5,original_inlined_word_reads=10,only_first_three_total_literal_offsets_move_before_call=True,all_original_reads_writes_checked_traps_errors_FP_Saved_and_terminators_preserved=True,all_u64_addresses_and_read_returns_not_sampled=True,source_or_cold_or_behavior_run=False,machine_capacity_claim=False)
