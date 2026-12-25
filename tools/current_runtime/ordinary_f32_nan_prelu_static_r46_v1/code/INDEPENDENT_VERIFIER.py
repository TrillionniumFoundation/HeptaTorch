import copy,itertools
NAMES=("native_f32_nan_to_num","native_f32_prelu")
HELPER="capacity_f32_nan_prelu_output_body_r46_v1"
NAN={
 "layout":("layout","s x y r p0 p1 p2"),
 "prepare":("prepare","s x y r p0 p1 p2"),
 "loop":("loop","s x y r p0 p1 p2 n i"),
 "element":("element","s x y r p0 p1 p2 n i"),
 "complete":("complete","s x y r"),
 "result":("result","y"),
 "record_node":("record_select","s x y"),
 "failure":("failure","")}
PRELU={
 "layout":("layout","s x p0 y r"),
 "prepare":("prepare","s x p0 y r"),
 "loop":("loop","s x p0 y r yp xp n i"),
 "element":("element","s x p0 y r yp xp n i"),
 "complete":("complete","s x p0 y r"),
 "result":("result","y"),
 "record_node":("record_select","s x p0 y"),
 "failure":("failure","")}
HP={
 "layout":"s x y r p0 p1 p2 m","failure":"",
 "prepare":"s x y r p0 p1 p2 m",
 "nan_prepare":"s x y r p0 p1 p2 m yp i",
 "prelu_prepare":"s x y r p0 p1 p2 m yp i",
 "count":"s x y r p0 p1 p2 m yp xp i",
 "loop":"s x y r p0 p1 p2 m yp xp n i",
 "element":"s x y r p0 p1 p2 m yp xp n i",
 "nan_element":"s x y r p0 p1 p2 m yp xp n i",
 "prelu_element":"s x y r p0 p1 p2 m yp xp n i",
 "write":"s x y r p0 p1 p2 m yp xp n i value",
 "complete":"s x y r p0 m","result":"y",
 "record_select":"s x y p0 m","record_nan":"s x y","record_prelu":"s x y p0"}
def sparams(words):return [(n,"mutbuf"if n=="s"else"u64")for n in words.split()]
def prefix_guard(I,p,cut):
 states,iterations=I.entry_origins(p);guards=[]
 spec=[("admit",1,"refresh")]if p["name"]==NAMES[0]else[("admit_input",1,"admit_weight"),("admit_weight",2,"shape")]
 assert p["entry"]==spec[0][0]
 fail=p["blocks"]["failure"]
 assert not fail["params"]and len(fail["ops"])==1 and fail["ops"][0]["op"]=="const"and fail["ops"][0]["attrs"]=={"value":0}
 assert fail["term"]==dict(kind="ret",values=[fail["ops"][0]["dst"]])
 for bn,index,success in spec:
  b=p["blocks"][bn];assert len(b["ops"])==3
  c,z,t=b["ops"]
  assert c["op"]=="call"and c["attrs"]=={"function":"valid_f32"}and c["type"]=="u64"
  assert(z["op"],z["type"],z["attrs"])==("const","u64",{"value":0})
  assert t["op"]=="compare.eq"and t["args"]==[c["dst"],z["dst"]]and not t["attrs"]
  assert states[bn][c["args"][0]]=={("entry",0)}and states[bn][c["args"][1]]=={("entry",index)}
  assert b["term"]["kind"]=="branch"and b["term"]["condition"]==t["dst"]
  assert[d for d,a in b["term"]["edges"]]==["failure",success]
  assert bn in p["dominators"][cut]and success in p["dominators"][cut]and cut not in I.reachable_omitting(p,(bn,1))
  cases=[]
  for zero in(True,False):
   cases.append(dict(entire_u64_return_domain="zero"if zero else"all_nonzero",original_return_symbol=("arbitrary_guard_return",bn,"zero"if zero else"nonzero"),
    selected_edge=b["term"]["edges"][0 if zero else 1],rejected_immediate_zero_return=zero,only_success_reaches_shared_layout=not zero))
  guards.append(dict(whole_block=b["raw"],call=c,call_entry_origins=[sorted(states[bn][n])for n in c["args"]],cases=cases))
 rank=None;combined=[]
 for values in itertools.product((True,False),repeat=len(spec)):
  chosen=[];allowed=True
  for (bn,index,success),zero in zip(spec,values):
   if allowed:chosen.append(dict(guard=bn,result_zero=zero,next="failure"if zero else success));allowed=allowed and not zero
  combined.append(dict(all_u64_zero_nonzero_tuple=values,actual_guard_order=chosen,shared_suffix_may_be_reached=allowed))
 if p["name"]==NAMES[1]:
  b=p["blocks"]["weight_rank"];a,z,t=b["ops"]
  assert a["op"]=="call"and a["attrs"]=={"function":"r43_local_getw_scan3920v1_16"}
  assert states["weight_rank"][a["args"][0]]=={("entry",0)}
  assert states["weight_rank"][a["args"][1]]=={("local","shape","wp")}
  wp=[o for o in p["blocks"]["shape"]["ops"]if o["dst"]=="wp"];assert len(wp)==1 and wp[0]["attrs"]=={"function":"dptr"}
  assert states["shape"][wp[0]["args"][0]]=={("entry",0)}and states["shape"][wp[0]["args"][1]]=={("entry",2)}
  assert(z["op"],z["type"],z["attrs"])==("const","u64",{"value":1})
  assert t["op"]=="compare.le"and t["args"]==[a["dst"],z["dst"]]
  assert b["term"]==dict(kind="branch",condition=t["dst"],edges=[("refresh_input",["rs","rx","rw"]),("shape_failure",["rs"])])
  assert"weight_rank"in p["dominators"][cut]and cut not in I.reachable_omitting(p,("weight_rank",0))
  sf=p["blocks"]["shape_failure"];assert len(sf["ops"])==2
  assert(sf["ops"][0]["op"],sf["ops"][0]["attrs"])==("const",{"value":2})
  assert sf["ops"][1]["op"]=="call"and sf["ops"][1]["attrs"]=={"function":"terror"}
  assert sf["term"]==dict(kind="ret",values=[sf["ops"][1]["dst"]])
  rank=dict(whole_rank_block=b["raw"],descriptor_origin="actual weight descriptor from original shape dptr",
   whole_shape_error=sf["raw"],error_return_kept_arbitrary=True,
   all_u64_rank_partition=[dict(domain="0_or_1",next="refresh_input"),dict(domain="2_to_UINT64_MAX",next="shape_failure")])
 entry_origins={n:sorted(v)for n,v in states[cut].items()}
 return dict(whole_prefix="".join(p["blocks"][bn]["raw"]for bn in p["order"][:p["order"].index(cut)]),
  guard_blocks=guards,full_guard_combinations=combined,weight_rank_contract=rank,layout_parameter_origins=entry_origins,
  exact_descriptor_pointer_offsets_and_all_original_validation_refresh_allocation_order_unchanged=True,
  entry_origin_fixedpoint_iterations=iterations,cut=cut,dominators=p["dominators"][cut],no_nonzero_representative=True)
def verify(I,E,G,before,after,helper,signatures):
 assert G.NAMES==NAMES and G.HELPER==HELPER
 h=I.parse_whole(helper)
 assert h["name"]==HELPER and h["entry"]=="layout"and h["returns"]==["u64"]and h["effects"]==["read","write","trap"]
 assert h["order"]==list(HP)and set(h["reachable"])==set(HP)
 for bn,words in HP.items():assert h["blocks"][bn]["params"]==[(bn+"_"+n,t)for n,t in sparams(words)]
 assert h["params"]==h["blocks"]["layout"]["params"]
 typed={"helper":E.types_verify(h,signatures)};rows={};covered=set();total=0
 for name,zero,mapping in((NAMES[0],True,NAN),(NAMES[1],False,PRELU)):
  b=I.parse_whole(before[name]);w=I.parse_whole(after[name]);pos=b["order"].index("layout");prefix=b["order"][:pos]
  assert b["header"]==w["header"]and w["order"]==prefix+["layout"]
  assert set(b["order"][pos:])|{"failure"}==set(mapping)
  for bn in prefix:assert b["blocks"][bn]["raw"]==w["blocks"][bn]["raw"]
  typed[name]=dict(before=E.types_verify(b,signatures),after=E.types_verify(w,signatures))
  for bn,(hn,words)in mapping.items():
   assert[t for n,t in b["blocks"][bn]["params"]]==[t for n,t in sparams(words)]
  cutset={hn for hn,words in mapping.values()};mode=("arbitrary_u64_mode","zero"if zero else"all_nonzero")
  def observable(hn):
   fields=HP[hn].split();fields=[n for n in fields if n!="m"]
   if zero:
    fields=[n for n in fields if n not in("yp","xp")]
    if hn in("complete","record_select"):fields.remove("p0")
   else:fields=[n for n in fields if n not in("p1","p2")]
   return fields
  def old_boundary(d,args):
   hn,words=mapping[d];f=dict(zip(words.split(),args))
   return(hn,[(n,f[n])for n in observable(hn)])
  def new_boundary(d,args):
   f=dict(zip(HP[d].split(),args))
   if"m"in f:assert f["m"]==mode,(d,"mode carried unchanged",f)
   return(d,[(n,f[n])for n in observable(d)])
  related={}
  for bn,(hn,words)in mapping.items():
   old=b["blocks"][bn];hb=h["blocks"][hn]
   env={n:("arbitrary_original_cutpoint_parameter",bn,i,t)for i,(n,t)in enumerate(old["params"])}
   sem={word:env[n]for(n,t),word in zip(old["params"],words.split())}
   henv={}
   for(n,t),field in zip(hb["params"],HP[hn].split()):
    if field=="m":value=mode
    elif field in sem:value=sem[field]
    else:
     assert field not in observable(hn),(name,hn,field)
     value=("unobserved_arbitrary_helper_parameter",hn,field,t)
    henv[n]=value
   a=E.segment(I,b,bn,env,set(mapping),old_boundary)
   z=E.segment(I,h,hn,henv,cutset,new_boundary,mode,zero)
   assert a["events"]==z["events"],(name,bn,"all ordered opaque operations",a["events"],z["events"])
   assert a["boundary"]==z["boundary"],(name,bn,"all successor state",a["boundary"],z["boundary"])
   covered.update(x["block"]for x in z["trace"]);total+=1
   related[bn]=dict(whole_original_block=old["raw"],whole_helper_entry=hb["raw"],
    original_semantic_fields=words,helper_observable_fields=observable(hn),
    original_trace=a["trace"],expanded_helper_trace=z["trace"],
    equal_ordered_opaque_events=a["events"],equal_outgoing_boundary=a["boundary"],
    all_original_and_unobserved_helper_parameters_arbitrary=True)
  oc=b["blocks"]["layout"];wc=w["blocks"]["layout"];assert oc["params"]==wc["params"]
  ops=wc["ops"];env={n:("arbitrary_wrapper_layout_parameter",i,t)for i,(n,t)in enumerate(wc["params"])}
  for o in ops[:-1]:
   assert o["op"]=="const"and not o["args"]and o["type"]=="u64"
   env[o["dst"]]=I.constant("u64",o["attrs"]["value"])
  call=ops[-1]
  if zero:
   assert len(ops)==2 and ops[0]["attrs"]=={"value":0}
   expected=["ls","lx","ly","lr","lnan","lpos","lneg",ops[0]["dst"]]
  else:
   assert len(ops)==3 and ops[0]["attrs"]=={"value":0}and ops[1]["attrs"]=={"value":1}
   expected=["ls","lx","ly","lr","lw",ops[0]["dst"],ops[0]["dst"],ops[1]["dst"]]
  assert call["op"]=="call"and call["attrs"]=={"function":HELPER}and call["args"]==expected
  assert wc["term"]==dict(kind="ret",values=[call["dst"]])
  args=[env[n]for n in expected]
  assert args[-1]==I.constant("u64",0 if zero else 1)
  args[-1]=mode
  hf=dict(zip(HP["layout"].split(),args))
  of=dict(zip(mapping["layout"][1].split(),[env[n]for n,t in oc["params"]]))
  assert[(n,hf[n])for n in observable("layout")]==[(n,of[n])for n in observable("layout")]
  a=E.segment(I,b,"layout",{n:env[n]for n,t in oc["params"]},set(mapping),old_boundary)
  he={n:v for(n,t),v in zip(h["params"],args)}
  z=E.segment(I,h,"layout",he,cutset,new_boundary,mode,zero)
  assert a["events"]==z["events"]and a["boundary"]==z["boundary"]
  pg=prefix_guard(I,b,"layout");wg=prefix_guard(I,w,"layout")
  assert {k:x for k,x in pg.items()if k!="entry_origin_fixedpoint_iterations"}=={k:x for k,x in wg.items()if k!="entry_origin_fixedpoint_iterations"}
  rows[name]=dict(whole_before=before[name],whole_after=after[name],whole_helper=helper,
   mode_domain="all_u64_zero"if zero else"all_u64_nonzero",literal_wrapper_mode=0 if zero else 1,
   unchanged_prefix_whole=pg["whole_prefix"],prefix_guard=pg,wrapper_prefix_guard=wg,body_cutpoint_relations=related,
   original_whole_layout=oc["raw"],wrapper_whole_layout=wc["raw"],literal_wrapper_call=call,
   expanded_wrapper_layout_events=a["events"],expanded_wrapper_layout_boundary=a["boundary"],
   record_return_and_failure_returns_unmodified=True)
 assert covered==set(h["blocks"])and total==16,(covered,set(h["blocks"]),total)
 calls=lambda bn:[o["attrs"]["function"]for o in h["blocks"][bn]["ops"]if o["op"]=="call"]
 assert calls("layout")==["native_clamp_empty_layout"]and calls("prepare")==["dptr"]
 assert calls("nan_prepare")==[]and calls("prelu_prepare")==["dptr"]
 assert calls("count")==["r43_local_getw_scan3920v1_16"]
 assert calls("nan_element")==["tget","native_f32_nan_to_num_word"]
 assert calls("prelu_element")==["native_prelu_weight_index","tget","tget","native_prelu_forward_phase","native_f32_prelu_word"]
 assert calls("write")==["taddr","put4"]and calls("record_nan")==calls("record_prelu")==["record"]
 return dict(status="PASS_TYPED_OPAQUE_NAN_PRELU_OUTPUT_LOOPS_ALL_U64_PARTITIONS",functions=rows,
  helper_typed_CFG=h,typed_instruction_call_edge_return_checks=typed,original_tail_cutpoints=total,helper_blocks=len(h["blocks"]),
  all_helper_blocks_covered=True,mode_domain_exhaustive_zero_or_nonzero=True,no_nonzero_representative_used=True,
  all_original_read_write_scalar_math_and_record_events_in_original_order=True,
  NanToNum_does_not_gain_input_descriptor_or_weight_reads=True,
  PReLU_keeps_output_descriptor_then_input_descriptor_then_count_read=True,
  PReLU_keeps_weight_index_input_word_weight_word_phase_scalar_order=True,
  unchanged_complete_shape_weight_rank_refresh_and_tnew_prefixes=True,
  coinductive_loop_argument="For every old tail cutpoint, arbitrary typed block inputs and arbitrary opaque returns produce exactly the same ordered events, branch predicates and observable successor relation. Mode is preserved on every carrying edge. This relation closes all loop backedges for arbitrary iteration count; omitted helper fields are proved absent from every event and observable successor, rather than assigned a representative value.",
  no_F32_F64_arithmetic_expansion_or_reassociation=True,no_actual_source_cold_native_Torch_or_memory_witness=True)
