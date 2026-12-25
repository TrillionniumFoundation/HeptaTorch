import copy,itertools
NAMES=("layernorm","batchnorm_eval")
HELPER="capacity_f32_normalization_affine_tail_r46_v1"
LAYER={
 "b20":("normalize","s input w b eps r one x v"),
 "b21":("weight_mode","s w b x"),
 "b23":("bias_test","s b x"),
 "b24":("bias_mode","s b x"),
 "b26":("layout_mode","s x")}
BATCH={
 "b28":("normalize","s input mean rawvar w b eps r v x"),
 "b29":("weight_mode","s w b r x"),
 "b31":("bias_test","s b r x"),
 "b32":("bias_mode","s b r x"),
 "b34":("layout_mode","s x")}
HP={
 "normalize":"s x v eps w b r m",
 "weight_mode":"s x w b r m",
 "weight_view":"s x w b r m",
 "multiply":"s x w b r m",
 "bias_test":"s x b r m",
 "bias_mode":"s x b r m",
 "bias_view":"s x b r m",
 "add":"s x b m",
 "layout_mode":"s x m",
 "batch_layout":"s x",
 "layout":"s x l"}
def sparams(words):return[(n,"mutbuf"if n=="s"else"u64")for n in words.split()]
def prefix_guard(I,p,cut,marker):
 states,iterations=I.entry_origins(p);b=p["blocks"]["b0"];c,z,t=b["ops"]
 assert p["entry"]=="b0"and c["op"]=="call"and c["attrs"]=={"function":"valid_f32"}and c["type"]=="u64"
 assert(z["op"],z["type"],z["attrs"])==("const","u64",{"value":0})
 assert t["op"]=="compare.eq"and t["args"]==[c["dst"],z["dst"]]and not t["attrs"]
 assert states["b0"][c["args"][0]]=={("entry",0)}and states["b0"][c["args"][1]]=={("entry",1)}
 assert b["term"]==dict(kind="branch",condition=t["dst"],edges=[("b1",["v0"]),("b2",[n for n,t in p["params"]])])
 failure=p["blocks"]["b1"];assert len(failure["ops"])==1 and failure["ops"][0]["op"]=="const"and failure["ops"][0]["attrs"]=={"value":0}
 assert failure["term"]==dict(kind="ret",values=[failure["ops"][0]["dst"]])
 assert {"b0","b2"}<=set(p["dominators"][cut])and cut not in I.reachable_omitting(p,("b0",1))
 rank=p["blocks"]["b2"];dp,rd,k,cmp=rank["ops"]
 assert dp["op"]=="call"and dp["attrs"]=={"function":"dptr"}and states["b2"][dp["args"][1]]=={("entry",1)}
 assert rd["op"]=="call"and rd["attrs"]=={"function":"r43_local_getw_scan3920v1_19"}and rd["args"]==[dp["args"][0],dp["dst"]]
 batch=p["name"]==NAMES[1];rank_const=2 if batch else 0;rank_op="compare.lt"if batch else"compare.eq"
 assert k["op"]=="const"and k["attrs"]=={"value":rank_const}
 assert cmp["op"]==rank_op and cmp["args"]==[rd["dst"],k["dst"]]
 assert rank["term"]["kind"]=="branch"and rank["term"]["condition"]==cmp["dst"]and [d for d,a in rank["term"]["edges"]]==["b3","b4"]
 assert cut not in I.reachable_omitting(p,("b2",1))
 error=p["blocks"]["b3"];assert len(error["ops"])==2 and error["ops"][0]["op"]=="const"and error["ops"][0]["attrs"]=={"value":2}
 assert error["ops"][1]["op"]=="call"and error["ops"][1]["attrs"]=={"function":"terror"}and error["ops"][1]["args"]==[error["params"][0][0],error["ops"][0]["dst"]]
 assert error["term"]==dict(kind="ret",values=[error["ops"][1]["dst"]])
 vspec=[("b10",2),("b11",3),("b19",4),("b24",5)]if batch else[("b11",2),("b16",3)]
 vectors=[]
 for bn,index in vspec:
  calls=[o for o in p["blocks"][bn]["ops"]if o["op"]=="call"and o["attrs"]=={"function":"vector_shape"}];assert len(calls)==1
  v=calls[0];assert v["attrs"]=={"function":"vector_shape"}and len(v["args"])==3
  assert states[bn][v["args"][0]]=={("entry",0)}and states[bn][v["args"][1]]=={("entry",index)}
  block=p["blocks"][bn];zero=[o for o in block["ops"]if o["op"]=="const"and o["attrs"]=={"value":0}];pred=[o for o in block["ops"]if o["op"]=="compare.eq"]
  assert len(zero)==len(pred)==1 and zero[0]["attrs"]=={"value":0}and pred[0]["args"]==[v["dst"],zero[0]["dst"]]
  assert block["term"]["kind"]=="branch"and block["term"]["condition"]==pred[0]["dst"]
  fail=block["term"]["edges"][0][0];fb=p["blocks"][fail]
  assert len(fb["ops"])==1 and fb["ops"][0]["op"]=="const"and fb["ops"][0]["attrs"]=={"value":0}and fb["term"]==dict(kind="ret",values=[fb["ops"][0]["dst"]])
  vectors.append(dict(whole_original_block=block["raw"],node_parameter=index,ordered_call=v,
   all_u64_vector_guard_return_zero_or_arbitrary_nonzero=True,zero_immediately_returns_original_zero=True))
 cb=p["blocks"][cut];k=[i for i,o in enumerate(cb["ops"])if o["dst"]==marker];assert len(k)==1
 prefix=p["header"]+"\n"+"".join(p["blocks"][n]["raw"]for n in p["order"][:p["order"].index(cut)])+cb["raw"].split(cb["ops"][k[0]]["line"],1)[0]
 return dict(whole_prefix=prefix,input_guard_whole=b["raw"],input_guard_domain=["zero","all_nonzero"],no_representative_nonzero=True,
  successful_guard_dominates_cut=True,failed_guard_cannot_reach_cut=True,rank_gate_whole=rank["raw"],shape_error_whole=error["raw"],
  rank_partitions=[dict(domain="0_to_1"if batch else"0",accepted=False),dict(domain="2_to_4"if batch else"1_to_4",accepted=True)],
  original_valid_f32_rank0_to4_gate_not_expanded=True,vector_shape_calls=vectors,all_other_validation_and_opaque_prefix_operations_unchanged=True,
  cut_parameter_origins={n:sorted(v)for n,v in states[cut].items()},origin_fixedpoint_iterations=iterations)
def verify(I,E,T,before,after,helper,signatures):
 assert T.NAMES==NAMES and T.HELPER==HELPER
 h=I.parse_whole(helper);assert h["name"]==HELPER and h["entry"]=="normalize"and h["returns"]==["u64"]and h["effects"]==["read","write","trap"]
 assert h["order"]==list(HP)and set(h["reachable"])==set(HP)
 for bn,words in HP.items():assert h["blocks"][bn]["params"]==[(bn+"_"+n,t)for n,t in sparams(words)]
 assert h["params"]==h["blocks"]["normalize"]["params"]
 typed={"helper":E.types_verify(h,signatures)};rows={};covered=set();total=0
 for idx,name in enumerate(NAMES):
  zero=idx==0;mapping=LAYER if zero else BATCH;cut="b20"if zero else"b28";marker="v204"if zero else"v341"
  p=I.parse_whole(before[name]);w=I.parse_whole(after[name]);pos=p["order"].index(cut)
  assert p["header"]==w["header"]and w["order"]==p["order"][:pos+1]
  for bn in p["order"][:pos]:assert p["blocks"][bn]["raw"]==w["blocks"][bn]["raw"]
  cb=p["blocks"][cut];indices=[i for i,o in enumerate(cb["ops"])if o["dst"]==marker];assert len(indices)==1;k=indices[0]
  assert p["order"][pos:]==list(mapping)
  wc=w["blocks"][cut];assert wc["params"]==cb["params"]and len(wc["ops"])==k+2
  assert [o["line"]for o in wc["ops"][:k]]==[o["line"]for o in cb["ops"][:k]]
  modeop,call=wc["ops"][k:];assert modeop["op"]=="const"and modeop["type"]=="u64"and modeop["attrs"]=={"value":idx}and not modeop["args"]
  expected=["v187","v200","v203","v191","v189","v190","v193"]if zero else["v327","v340","v338","v333","v331","v332","v335"]
  assert call["op"]=="call"and call["attrs"]=={"function":HELPER}and call["args"]==expected+[modeop["dst"]]
  assert wc["term"]==dict(kind="ret",values=[call["dst"]])
  typed[name]=dict(before=E.types_verify(p,signatures),after=E.types_verify(w,signatures))
  tail=copy.deepcopy(p);tb=tail["blocks"][cut];tb["ops"]=tb["ops"][k:]
  if zero:
   one=[o for o in cb["ops"][:k]if o["dst"]=="v196"];assert len(one)==1 and one[0]["op"]=="const"and one[0]["attrs"]=={"value":1}
   added=[("v196","u64"),("v200","u64"),("v203","u64")]
  else:added=[("v338","u64"),("v340","u64")]
  assert not set(n for n,t in added)&set(n for n,t in tb["params"])
  tb["params"]+=added
  for bn,(hn,words)in mapping.items():assert[t for n,t in tail["blocks"][bn]["params"]]==[t for n,t in sparams(words)]
  cutset={hn for hn,words in mapping.values()};mode=("arbitrary_u64_mode","zero"if zero else"all_nonzero")
  def observable(hn):
   fields=[f for f in HP[hn].split()if f!="m"]
   if zero and hn!="normalize":fields=[f for f in fields if f!="r"]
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
   old=tail["blocks"][bn];hb=h["blocks"][hn]
   env={n:("arbitrary_original_cutpoint_parameter",name,bn,i,t)for i,(n,t)in enumerate(old["params"])}
   if zero and bn==cut:env["v196"]=I.constant("u64",1)
   sem={word:env[n]for(n,t),word in zip(old["params"],words.split())};henv={}
   for(n,t),field in zip(hb["params"],HP[hn].split()):
    if field=="m":value=mode
    elif field in sem:value=sem[field]
    else:
     assert field not in observable(hn),(name,hn,field)
     value=("unobserved_arbitrary_helper_parameter",hn,field,t)
    henv[n]=value
   a=E.segment(I,tail,bn,env,set(mapping),old_boundary)
   z=E.segment(I,h,hn,henv,cutset,new_boundary,mode,zero)
   assert a["events"]==z["events"],(name,bn,"ordered opaque effects",a["events"],z["events"])
   assert a["boundary"]==z["boundary"],(name,bn,"complete outgoing state",a["boundary"],z["boundary"])
   covered.update(x["block"]for x in z["trace"]);total+=1
   related[bn]=dict(original_whole_block=p["blocks"][bn]["raw"],original_suffix_starts_at=marker if bn==cut else None,
    original_cutpoint_parameters=old["params"],original_semantic_fields=words,helper_observable_fields=observable(hn),
    original_trace=a["trace"],expanded_helper_trace=z["trace"],equal_ordered_opaque_events=a["events"],equal_outgoing_boundary=a["boundary"],
    all_free_u64_and_mutbuf_parameters_and_all_opaque_returns_arbitrary=True,
    only_layer_rank_ghost_unobserved_when_mode_zero=zero,original_layer_one_constant_proved_in_unchanged_prefix=zero and bn==cut)
   if bn==cut:
    helperargs=[env[n]for n in expected]+[mode]
    assert [helperargs[i]for i,f in enumerate(HP["normalize"].split())if f!="m"]==[sem[f]for f in observable("normalize")]
  pg=prefix_guard(I,p,cut,marker);wg=prefix_guard(I,w,cut,modeop["dst"])
  assert {k:v for k,v in pg.items()if k!="origin_fixedpoint_iterations"}=={k:v for k,v in wg.items()if k!="origin_fixedpoint_iterations"}
  rows[name]=dict(whole_before=before[name],whole_after=after[name],whole_helper=helper,
   mode_domain="all_u64_zero"if zero else"all_u64_nonzero",literal_wrapper_mode=idx,
   unchanged_prefix_whole=pg["whole_prefix"],prefix_guard=pg,wrapper_prefix_guard=wg,body_cutpoint_relations=related,
   original_whole_split_block=cb["raw"],wrapper_whole_split_block=wc["raw"],literal_wrapper_call=call,
   original_suffix_augmented_cut_parameters=added,original_allocation_failure_and_math_return_paths_unmodified=True)
 assert covered==set(h["blocks"])and total==10,(covered,set(h["blocks"]),total)
 calls=lambda bn:[o["attrs"]["function"]for o in h["blocks"][bn]["ops"]if o["op"]=="call"]
 assert calls("normalize")==["constant_tensor","binary","unary","binary"]
 assert calls("weight_mode")==calls("bias_mode")==calls("bias_test")==calls("layout_mode")==calls("batch_layout")==[]
 assert calls("weight_view")==calls("bias_view")==["channel_view"]
 assert calls("multiply")==calls("add")==["binary"]and calls("layout")==["normalization_output_layout"]
 assert all(o["op"]in("const","compare.eq","compare.ne","call")for b in h["blocks"].values()for o in b["ops"])
 return dict(status="PASS_INDEPENDENT_SYMBOLIC_NORMALIZATION_AFFINE_TAIL_BISIMULATION",
  original_tail_cutpoints=total,helper_blocks=len(h["blocks"]),all_helper_blocks_covered=True,
  no_nonzero_representative_used=True,arbitrary_mutbuf_and_all_u64_data_including_zero_opaque_returns=True,
  no_added_checked_arithmetic_or_floating_point_calculation=True,all_ordered_tensor_and_view_calls_preserved=True,
  layernorm_never_executes_BatchNorm_channel_views=True,batchnorm_exact_layout_literal_one_and_layer_literal_zero=True,
  helper_whole=helper,typed=typed,functions=rows,covered_helper_blocks=sorted(covered))

def vector_shape_proof(I,E,text,signatures):
 p=I.parse_whole(text);typed=E.types_verify(p,signatures)
 assert p["name"]=="vector_shape"and p["order"]==["b0","b1","b2","b3","b5","b6"]and p["entry"]=="b0"
 assert p["params"]==[("v0","mutbuf"),("v1","u64"),("v2","u64")]and p["returns"]==["u64"]and p["effects"]==["read","write","trap"]
 expected={
 "b0":([("v0","mutbuf"),("v1","u64"),("v2","u64")],[("u64","call",["v0","v1"],{"function":"valid_f32"}),("u64","const",[],{"value":0}),("bool","compare.eq",["v3","v4"],{})],dict(kind="branch",condition="v5",edges=[("b1",["v0"]),("b2",["v0","v1","v2"])])),
 "b1":([("v6","mutbuf")],[("u64","const",[],{"value":0})],dict(kind="ret",values=["v12"])),
 "b2":([("v9","mutbuf"),("v10","u64"),("v11","u64")],[("u64","call",["v9","v10"],{"function":"dptr"}),("u64","call",["v9","v13"],{"function":"r43_local_getw_scan3920v1_19"}),("u64","const",[],{"value":1}),("bool","compare.ne",["v14","v15"],{})],dict(kind="branch",condition="v16",edges=[("b5",["v9"]),("b3",["v9","v11","v13"])])),
 "b3":([("v17","mutbuf"),("v19","u64"),("v20","u64")],[("u64","const",[],{"value":96}),("u64","int.add.wrap",["v20","v27"],{}),("u64","call",["v17","v28"],{"function":"r43_local_getw_scan3920v1_19"}),("bool","compare.ne",["v29","v19"],{})],dict(kind="branch",condition="v30",edges=[("b5",["v17"]),("b6",["v17"])])),
 "b5":([("v31","mutbuf")],[("u64","const",[],{"value":2}),("u64","call",["v31","v39"],{"function":"terror"})],dict(kind="ret",values=["v40"])),
 "b6":([("v35","mutbuf")],[("u64","const",[],{"value":1})],dict(kind="ret",values=["v41"]))}
 for bn,(params,ops,term)in expected.items():
  b=p["blocks"][bn];assert b["params"]==params and[(o["type"],o["op"],o["args"],o["attrs"])for o in b["ops"]]==ops and b["term"]==term
 rows=[]
 for guard_zero,rank_one,length_equal in itertools.product((False,True),repeat=3):
  env={n:("arbitrary_vector_entry",i,t)for i,(n,t)in enumerate(p["params"])}
  at=p["entry"];events=[];trace=[];seen=set()
  while True:
   assert at not in seen;seen.add(at);b=p["blocks"][at];steps=[]
   for o in b["ops"]:
    args=[env[n]for n in o["args"]]
    if o["op"]=="call":
     name=o["attrs"]["function"];value=("opaque_vector_call_return",name,len(events),o["type"])
     events.append(dict(whole=o["line"],callee=name,arguments=args,arbitrary_value=value))
     if name=="terror":value=I.constant("u64",0)
    elif o["dst"]=="v5":value=I.constant("bool",guard_zero)
    elif o["dst"]=="v16":value=I.constant("bool",not rank_one)
    elif o["dst"]=="v30":value=I.constant("bool",not length_equal)
    else:value=I.pure_expression(o["op"],o["type"],args,o["attrs"])
    env[o["dst"]]=value;steps.append(dict(whole=o["line"],arguments=args,result=value))
   trace.append(dict(block=at,whole=b["raw"],operations=steps));term=b["term"]
   if term["kind"]=="ret":returned=env[term["values"][0]];break
   if term["kind"]=="jump":dest,args=term["edges"][0]
   else:
    c=env[term["condition"]];assert I.is_constant(c)and c[1]=="bool"
    dest,args=term["edges"][0 if c[2]else 1]
   values=[env[n]for n in args];env={n:v for(n,t),v in zip(p["blocks"][dest]["params"],values)};at=dest
  accepted=not guard_zero and rank_one and length_equal
  assert returned==I.constant("u64",1 if accepted else 0)
  names=[x["callee"]for x in events]
  expected_names=["valid_f32"]+([]if guard_zero else["dptr","r43_local_getw_scan3920v1_19"]+(["terror"]if not rank_one else["r43_local_getw_scan3920v1_19"]+([]if length_equal else["terror"])))
  assert names==expected_names
  assert events[0]["arguments"]==[("arbitrary_vector_entry",0,"mutbuf"),("arbitrary_vector_entry",1,"u64")]
  if not guard_zero:
   assert events[1]["arguments"]==events[0]["arguments"]
   assert events[2]["arguments"]==[events[0]["arguments"][0],events[1]["arbitrary_value"]]
   if rank_one:
    offset=I.pure_expression("int.add.wrap","u64",[events[1]["arbitrary_value"],I.constant("u64",96)],{})
    assert events[3]["arguments"]==[events[0]["arguments"][0],offset]
  rows.append(dict(domains=dict(valid_f32_return="zero"if guard_zero else"all_nonzero",rank_word="one"if rank_one else"all_u64_except_one",length_word="equal_to_original_requested_length"if length_equal else"all_u64_unequal_to_original_requested_length"),ordered_opaque_calls=events,trace=trace,returned=returned,accepted=accepted,terror_return_zero_uses_independent_whole_guard_proof=True))
 return dict(whole_body=text,typed=typed,full_eight_partition_cases=rows,all_u64_domains_and_original_requested_length_arbitrary=True,
  same_actual_vector_passes_valid_f32=True,rank_offset_zero_and_length_offset96_reads_preserved=True,no_representative_nonzero_or_length_value_used=True,
  exact_success_requires_own_F32_guard_rank_one_and_original_requested_length=True)
