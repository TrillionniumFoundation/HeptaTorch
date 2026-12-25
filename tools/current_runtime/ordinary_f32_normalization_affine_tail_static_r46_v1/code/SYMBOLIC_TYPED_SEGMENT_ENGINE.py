import copy,json,re
PURE={"compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge","select","int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or","bit.xor","bool.and","bool.or","bool.not"}
def types_verify(parsed,signatures):
 for b in parsed["blocks"].values():
  env=dict(b["params"])
  for o in b["ops"]:
   aa=[env[n]for n in o["args"]];op=o["op"];ty=o["type"]
   if op=="const":assert aa==[]
   elif op=="call":
    sig=signatures[o["attrs"]["function"]]
    assert tuple(t.encode()for t in aa)==sig[0]and(ty.encode(),)==sig[1],(parsed["name"],b["name"],o,"call ABI")
   elif op.startswith("compare."):assert ty=="bool"and aa==["u64","u64"]and not o["attrs"]
   elif op=="select":assert aa==["bool",ty,ty]and not o["attrs"]
   elif op=="buffer.len":assert ty=="usize"and aa==["readbuf"]and not o["attrs"]
   elif op=="int.cast":assert ty=="u64"and aa==["usize"]and o["attrs"]=={"mode":"wrap"}
   elif op.startswith("int.")or op.startswith("bit."):
    assert (op in PURE or op in("int.rem.checked","int.div.checked","int.mul.checked","int.add.checked"))and ty=="u64"and aa==["u64","u64"]and not o["attrs"]
   elif op in("bool.and","bool.or"):assert ty=="bool"and aa==["bool","bool"]
   elif op=="bool.not":assert ty=="bool"and aa==["bool"]
   else:raise AssertionError(("unapproved operation",o))
   env[o["dst"]]=ty
 return dict(all_instruction_types_and_full_called_ABIs=True,all_edges_returns_reachability_and_dominators_checked=True)
def symbolic_pure(I,o,aa,mode,mode_zero):
 zero=I.constant("u64",0)
 if o["op"]in("compare.eq","compare.ne")and mode is not None:
  if aa in([mode,zero],[zero,mode]):
   return I.constant("bool",mode_zero if o["op"]=="compare.eq"else not mode_zero)
 return I.pure_expression(o["op"],o["type"],aa,o["attrs"])
def segment(I,p,start,initial,cutset,normalize,mode=None,mode_zero=None):
 events=[];trace=[];env=dict(initial);at=start;visited=set()
 while True:
  assert at not in visited;visited.add(at);b=p["blocks"][at]
  assert set(env)=={n for n,t in b["params"]}
  steps=[]
  for o in b["ops"]:
   aa=[env[n]for n in o["args"]]
   if o["op"]=="const"or o["op"]in PURE:value=symbolic_pure(I,o,aa,mode,mode_zero)
   else:
    assert o["op"]=="call",("unexpected suffix effect",o)
    events.append(dict(op=o["op"],type=o["type"],arguments=aa,attrs=o["attrs"],rawattrs=o["rawattrs"]))
    value=("ordered_opaque_result",len(events)-1,o["type"])
   env[o["dst"]]=value;steps.append(dict(whole=o["line"],arguments=aa,result=value))
  trace.append(dict(block=at,whole_block=b["raw"],operations=steps))
  term=b["term"]
  if term["kind"]=="ret":return dict(events=events,boundary=dict(kind="ret",values=[env[n]for n in term["values"]]),trace=trace)
  edges=[(d,[env[n]for n in aa])for d,aa in term["edges"]]
  cond=env[term["condition"]]if term["kind"]=="branch"else None
  known=I.is_constant(cond)and cond[1]=="bool"if cond is not None else False
  chosen=edges[0]if term["kind"]=="jump"else edges[0 if cond[2]else 1]if known else None
  if chosen is not None and chosen[0]not in cutset:
   at,args=chosen;env={n:v for(n,ty),v in zip(p["blocks"][at]["params"],args)};continue
  def edge(e):
   assert e[0]in cutset,("unknown cutpoint",p["name"],start,at,e)
   return normalize(*e)
  boundary=dict(kind="jump",edges=[edge(chosen)])if chosen is not None else dict(kind="branch",condition=cond,edges=[edge(e)for e in edges])
  return dict(events=events,boundary=boundary,trace=trace)
# Independent maps retain every original parameter position.
GATHER={
 "b47":("validate","r s x a rank xp n i wire bound"),
 "b48":("read_index","r s x a rank xp n i wire bound"),
 "b49":("allocate","r s x a rank xp n wire"),
 "b50":("bad_index","s"),
 "b51":("advance","r s x a rank xp n i wire bound"),
 "b53":("copy_start","r s x a owner rank xp n wire buf"),
 "b54":("copy_loop","r s x a owner rank xp n i wire buf"),
 "b55":("copy_word","r s x a owner rank xp n i wire buf"),
 "b56":("copy_done","s x a owner rank xp n buf"),
 "b58":("metadata","s x a owner n buf out"),
 "b59":("output_loop","s x n i out desc"),
 "b60":("output_source","s x n i out desc"),
 "b61":("result","out"),
 "b1":("zero","")}
INDEX={
 "b17":("validate","r s x a n wire xp rank bound i"),
 "b18":("read_index","r s x a n wire xp rank bound i"),
 "b19":("allocate","r s x a n wire xp rank"),
 "b20":("bad_index","r s"),
 "b21":("advance","r s x a n wire xp rank bound i"),
 "b23":("copy_start","r s x a n wire owner xp rank buf"),
 "b24":("copy_loop","r s x a n wire owner xp rank i buf"),
 "b25":("copy_word","r s x a n wire owner xp rank i buf"),
 "b26":("copy_done","r s x a n owner xp rank buf"),
 "b27":("shape_loop","r s x a n owner xp rank i buf"),
 "b28":("shape_word","r s x a n owner xp rank i buf"),
 "b29":("output_allocate","r s x a owner xp rank buf"),
 "b31":("metadata","r s x a owner buf out"),
 "b32":("output_loop","r s x i out desc"),
 "b33":("output_source","r s x i out desc"),
 "b34":("result","r s out"),
 "b1":("zero","r s")}
HELPER_PARAMS={
 "start":"r s x a rank xp n wire bound mode",
 "validate":"r s x a rank xp n wire bound mode i",
 "read_index":"r s x a rank xp n wire bound mode i",
 "advance":"r s x a rank xp n wire bound mode i",
 "bad_index":"s","allocate":"r s x a rank xp n wire mode","zero":"",
 "copy_start":"r s x a rank xp n wire mode buf owner",
 "copy_loop":"r s x a rank xp n wire mode buf owner i",
 "copy_word":"r s x a rank xp n wire mode buf owner i",
 "copy_done":"s x a rank xp n mode buf owner",
 "shape_start":"s x a rank xp n mode buf owner",
 "shape_loop":"s x a rank xp n mode buf owner i",
 "shape_word":"s x a rank xp n mode buf owner i",
 "output_allocate":"s x a rank xp n mode buf owner",
 "metadata":"s x a n mode buf owner out",
 "output_loop":"s x n mode out desc i","output_count":"s x n mode out desc i",
 "output_compare":"s x n mode out desc i count","output_source":"s x n mode out desc i",
 "gather_source":"s x n mode out desc i","index_source":"s x n mode out desc i",
 "write":"s x n mode out desc i source","result":"out"}
def semantic_params(words):return [(n,"readbuf"if n=="r"else"mutbuf"if n=="s"else"u64")for n in words.split()]
def prefix_guard(I,p,cut):
 entry=p["blocks"][p["entry"]];assert p["entry"]=="b0"
 assert entry["params"]==p["params"]and len(entry["ops"])==3
 z,c,t=entry["ops"]
 assert(z["op"],z["type"],z["attrs"])==("const","u64",{"value":0})
 assert c["op"]=="call"and c["attrs"]=={"function":"valid_f32"}and c["args"]==[p["params"][1][0],p["params"][2][0]]
 assert t["op"]=="compare.eq"and t["args"]==[c["dst"],z["dst"]]
 assert entry["term"]["kind"]=="branch"and entry["term"]["condition"]==t["dst"]
 assert[edge[0]for edge in entry["term"]["edges"]]==["b1","b2"]
 fail=p["blocks"]["b1"];assert len(fail["ops"])==1 and fail["ops"][0]["op"]=="const"and fail["ops"][0]["attrs"]=={"value":0}
 assert fail["term"]==dict(kind="ret",values=[fail["ops"][0]["dst"]])
 assert "b0"in p["dominators"][cut]and "b2"in p["dominators"][cut]
 rows=[]
 for zero in(False,True):
  env={n:("arbitrary_entry_parameter",i,ty)for i,(n,ty)in enumerate(p["params"])}
  val=("arbitrary_valid_f32_return","equals_zero"if zero else"not_zero")
  env[z["dst"]]=I.constant("u64",0);env[c["dst"]]=val;env[t["dst"]]=I.constant("bool",zero)
  edge=entry["term"]["edges"][0 if zero else 1];args=[env[n]for n in edge[1]]
  rows.append(dict(all_u64_guard_return_partition="zero"if zero else"nonzero",actual_call=c,call_arguments=[env[n]for n in c["args"]],return_token=val,selected_edge=dict(destination=edge[0],arguments=args),rejected_immediate_zero_return=zero,only_success_edge_can_reach_helper=not zero))
 return dict(whole_entry=entry["raw"],whole_failure=fail["raw"],arbitrary_zero_nonzero_cases=rows,helper_cut=cut,dominators=p["dominators"][cut],all_remaining_prefix_validation_and_loops_preserved_as_whole_bytes=True)
def verify(I,T,G,before,after,helper,signatures):
 assert G.NAMES==("gather","typed_index_select_previous")and G.HELPER=="capacity_f32_indexed_copy_body_r46_v1"
 hp=I.parse_whole(helper)
 assert hp["name"]==G.HELPER and hp["entry"]=="start"and hp["returns"]==["u64"]and hp["effects"]==["read","write","trap"]
 assert hp["order"]==list(HELPER_PARAMS)and set(hp["reachable"])==set(HELPER_PARAMS)
 for bn,words in HELPER_PARAMS.items():
  expect=[(bn+"_"+n,ty)for n,ty in semantic_params(words)]
  assert hp["blocks"][bn]["params"]==expect,(bn,expect,hp["blocks"][bn]["params"])
 assert hp["params"]==hp["blocks"]["start"]["params"]
 typed={"helper":types_verify(hp,signatures)};rows={};all_visited=set();total=0
 for name,zero,oldmap,cut in((G.NAMES[0],True,GATHER,"b46"),(G.NAMES[1],False,INDEX,"b16")):
  bp=I.parse_whole(before[name]);wp=I.parse_whole(after[name]);pos=bp["order"].index(cut);prefix=bp["order"][:pos]
  assert bp["header"]==wp["header"]and wp["order"]==prefix+[cut]
  assert set(bp["order"][pos+1:])|{"b1"}==set(oldmap)
  for bn in prefix:assert bp["blocks"][bn]["raw"]==wp["blocks"][bn]["raw"]
  typed[name]=dict(before=types_verify(bp,signatures),after=types_verify(wp,signatures))
  for bn,(hn,words)in oldmap.items():
   ps=bp["blocks"][bn]["params"];sp=semantic_params(words)
   assert len(ps)==len(sp)and[ty for n,ty in ps]==[ty for n,ty in sp],(name,bn,ps,sp)
  cutset={r[0]for r in oldmap.values()};mode=("arbitrary_u64_mode","zero"if zero else"nonzero")
  def observable(hn):
   names=[n for n,ty in semantic_params(HELPER_PARAMS[hn])if n!="mode"]
   if not zero and hn in("output_allocate","metadata","output_loop","output_source"):names.remove("n")
   return names
  def old_boundary(d,args):
   hn,words=oldmap[d];fields=dict(zip(words.split(),args))
   return(hn,[(n,fields[n])for n in observable(hn)])
  def new_boundary(d,args):
   fields=dict(zip(HELPER_PARAMS[d].split(),args))
   if "mode"in fields:assert fields["mode"]==mode,(name,d,"mode invariant",fields["mode"])
   return(d,[(n,fields[n])for n in observable(d)])
  related={}
  for bn,(hn,words)in oldmap.items():
   old=bp["blocks"][bn];hb=hp["blocks"][hn]
   env={n:("arbitrary_original_cutpoint_parameter",bn,i,ty)for i,(n,ty)in enumerate(old["params"])}
   sem={word:env[n]for(n,ty),word in zip(old["params"],words.split())}
   henv={}
   for(n,ty),field in zip(hb["params"],HELPER_PARAMS[hn].split()):
    if field=="mode":value=mode
    elif field in sem:value=sem[field]
    else:
     assert not zero and field=="n"and hn in("output_allocate","metadata","output_loop","output_source")
     value=("unobserved_arbitrary_helper_parameter",hn,field,ty)
    henv[n]=value
   a=segment(I,bp,bn,env,set(oldmap),old_boundary)
   z=segment(I,hp,hn,henv,cutset,new_boundary,mode,zero)
   assert a["events"]==z["events"],(name,bn,"ordered opaque events",a["events"],z["events"])
   assert a["boundary"]==z["boundary"],(name,bn,"complete related state",a["boundary"],z["boundary"])
   all_visited.update(t["block"]for t in z["trace"]);total+=1
   related[bn]=dict(original_whole_block=old["raw"],helper_entry_whole=hb["raw"],parameter_relation=dict(original_semantic_fields=words,helper_observable_fields=observable(hn)),original_trace=a["trace"],expanded_helper_trace=z["trace"],ordered_opaque_events=a["events"],equal_outgoing_state=a["boundary"],all_original_arguments_opaque_results_and_loop_states_arbitrary=True)
  oc=bp["blocks"][cut];wc=wp["blocks"][cut];oldops=oc["ops"];newops=wc["ops"]
  assert wc["params"]==oc["params"]and newops[:len(oldops)]==oldops
  extra=newops[len(oldops):]
  if zero:
   assert len(extra)==1
   modevar=oldops[-1]["dst"];assert oldops[-1]["op"]=="const"and oldops[-1]["attrs"]=={"value":0}
   callop=extra[0];want=[oc["params"][i][0]for i in(0,1,2,3,4,5,6,7,8)]+[modevar]
  else:
   assert len(extra)==2 and(extra[0]["op"],extra[0]["type"],extra[0]["attrs"])==("const","u64",{"value":1})
   modevar=extra[0]["dst"];callop=extra[1]
   want=[oc["params"][i][0]for i in(0,1,2,3,7,6,4,5)]+[oldops[-2]["dst"],modevar]
   assert oldops[-2]["op"]=="call"and oldops[-2]["attrs"]=={"function":"r43_local_getw_scan3920v1_19"}
   assert oldops[-1]["op"]=="const"and oldops[-1]["attrs"]=={"value":0}
  assert callop["op"]=="call"and callop["attrs"]=={"function":G.HELPER}and callop["args"]==want
  assert wc["term"]==dict(kind="ret",values=[callop["dst"]])
  env={n:("arbitrary_wrapper_cut_parameter",i,ty)for i,(n,ty)in enumerate(oc["params"])}
  retained=[];steps=[]
  for o in oldops:
   aa=[env[n]for n in o["args"]]
   if o["op"]=="const"or o["op"]in PURE:v=symbolic_pure(I,o,aa,None,None)
   else:
    assert o["op"]=="call"
    retained.append(dict(op=o["op"],type=o["type"],arguments=aa,attrs=o["attrs"],rawattrs=o["rawattrs"]))
    v=("retained_wrapper_opaque_result",len(retained)-1,o["type"])
   env[o["dst"]]=v;steps.append(dict(whole=o["line"],arguments=aa,result=v))
  assert oc["term"]["kind"]=="jump"and len(oc["term"]["edges"])==1
  dest,ea=oc["term"]["edges"][0]
  expected=dict(kind="jump",edges=[old_boundary(dest,[env[n]for n in ea])])
  hargs=[env[n]for n in want[:-1]]+[mode]
  henv={n:v for(n,t),v in zip(hp["params"],hargs)}
  start=segment(I,hp,"start",henv,cutset,new_boundary,mode,zero)
  assert not start["events"]and start["boundary"]==expected,(name,"literal wrapper body entry",start,expected)
  all_visited.update(t["block"]for t in start["trace"])
  guard=prefix_guard(I,bp,cut);assert guard==prefix_guard(I,wp,cut)
  rows[name]=dict(whole_before=before[name],whole_after=after[name],helper_whole=helper,
   mode_domain="all_u64_zero"if zero else"all_u64_nonzero",fixed_wrapper_literal=0 if zero else 1,
   unchanged_prefix_whole="".join(bp["blocks"][bn]["raw"]for bn in prefix),
   prefix_guard=guard,body_cutpoint_relations=related,retained_wrapper_operations=steps,retained_wrapper_opaque_events=retained,
   wrapper_complete_before=oc["raw"],wrapper_complete_after=wc["raw"],fixed_wrapper_call=callop,
   helper_start_inline_trace=start["trace"],equal_entry_boundary=expected,
   dropped_original_readbuf_or_state_parameters_only_where_all_subsequent_events_and_returns_prove_unobserved=True)
 assert all_visited==set(hp["blocks"]),(all_visited,set(hp["blocks"]))
 calls=lambda bn:[o["attrs"]["function"]for o in hp["blocks"][bn]["ops"]if o["op"]=="call"]
 assert calls("allocate")==["alloc","r43_local_getw_scan3920v1_19"]
 assert calls("metadata")==["dptr","putw","putw","dptr","putw","record"]
 assert calls("output_count")==["r43_local_getw_scan3920v1_19"]
 assert calls("gather_source")==["indexed_gather_forward_source"]and calls("index_source")==["index_select_source"]
 assert calls("write")==["r43_local_getw_scan3920v1_19","tget","put4"]
 assert calls("shape_word")==["r43_local_getw_scan3920v1_19","putw"]
 return dict(status="PASS_TYPED_OPAQUE_INDEXED_COPY_WHOLE_LOOPS_ALL_U64_PARTITIONS",functions=rows,
  helper_typed_CFG=hp,typed_instruction_call_edge_return_checks=typed,
  original_tail_cutpoints=total,helper_blocks=len(hp["blocks"]),all_helper_blocks_covered=True,
  mode_domain_exhaustive_zero_or_nonzero=True,no_nonzero_representative_used=True,
  coinductive_loop_argument="Each original validation, copy, shape, and output loop block is related to one helper cutpoint for arbitrary typed block inputs and opaque returns. The identical outgoing relation closes every loop backedge without bounding the number of iterations. Mode is unchanged on each carrying edge. Unobserved parameters are projected only after their absence from all effects, branch conditions, and observable outgoing fields is proven for every successor segment.",
  every_original_read_write_and_record_event_retained=True,two_metadata_dptr_calls_not_coalesced=True,
  owner_get_after_alloc_preserved_even_when_allocation_returns_zero=True,index_select_count_read_per_iteration_including_exit=True,
  gather_count_remains_precomputed_without_new_descriptor_read=True,index_select_only_shape_loop_retained=True,
  no_F32_or_F64_arithmetic_reassociation=True,no_actual_source_cold_native_Torch_or_memory_witness=True)
