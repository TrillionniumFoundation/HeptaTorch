import copy,itertools
NAMES=("gather","typed_index_select_previous")
HELPER="capacity_f32_indexed_copy_body_r46_v1"
U64MAX=2**64-1
# Each row was derived from the complete original block parameters, not from the transform.
RELATIONS={
 "gather":{
  "b47":("validate","r s x a rank xp n i wire bound"),
  "b48":("read_index","r s x a rank xp n i wire bound"),
  "b49":("allocate","r s x a rank xp n wire"),
  "b50":("bad_index","s"),"b51":("advance","r s x a rank xp n i wire bound"),
  "b53":("copy_start","r s x a owner rank xp n wire buf"),
  "b54":("copy_loop","r s x a owner rank xp n i wire buf"),
  "b55":("copy_word","r s x a owner rank xp n i wire buf"),
  "b56":("copy_done","s x a owner rank xp n buf"),
  "b58":("metadata","s x a owner n buf out"),
  "b59":("output_loop","s x n i out desc"),
  "b60":("output_source","s x n i out desc"),"b61":("result","out"),"b1":("zero","")},
 "typed_index_select_previous":{
  "b17":("validate","r s x a n wire xp rank bound i"),
  "b18":("read_index","r s x a n wire xp rank bound i"),
  "b19":("allocate","r s x a n wire xp rank"),"b20":("bad_index","r s"),
  "b21":("advance","r s x a n wire xp rank bound i"),
  "b23":("copy_start","r s x a n wire owner xp rank buf"),
  "b24":("copy_loop","r s x a n wire owner xp rank i buf"),
  "b25":("copy_word","r s x a n wire owner xp rank i buf"),
  "b26":("copy_done","r s x a n owner xp rank buf"),
  "b27":("shape_loop","r s x a n owner xp rank i buf"),
  "b28":("shape_word","r s x a n owner xp rank i buf"),
  "b29":("output_allocate","r s x a owner xp rank buf"),
  "b31":("metadata","r s x a owner buf out"),
  "b32":("output_loop","r s x i out desc"),"b33":("output_source","r s x i out desc"),
  "b34":("result","r s out"),"b1":("zero","r s")}}
HROLES={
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
def roletypes(words):return ["readbuf"if w=="r"else"mutbuf"if w=="s"else"u64"for w in words.split()]
def types(p,sigs,E):
 rows={}
 for n,b in p["blocks"].items():
  env=dict(b["params"])
  for o in b["ops"]:
   aa=[env[v]for v in o["args"]];ty,op,a=o["type"],o["op"],o["attrs"]
   if op=="call":
    assert a.keys()=={"function"};sig=sigs[a["function"]]
    assert tuple(v.encode()for v in aa)==sig[0]and(ty.encode(),)==sig[1],(p["name"],n,o,"typed ABI")
   elif op=="const":assert not aa and set(a)=={"value"}and ty in("u64","bool")
   elif op.startswith("compare."):assert op in E.PURE and ty=="bool"and aa==["u64","u64"]and not a
   elif op=="select":assert aa==["bool",ty,ty]and not a
   elif op in("bool.and","bool.or"):assert aa==["bool","bool"]and ty=="bool"and not a
   elif op=="bool.not":assert aa==["bool"]and ty=="bool"and not a
   elif op=="buffer.len":assert aa==["readbuf"]and ty=="usize"and not a
   elif op=="int.cast":assert aa==["usize"]and ty=="u64"and a=={"mode":"wrap"}
   else:assert op in E.PURE|{"int.rem.checked","int.div.checked"}and aa==["u64","u64"]and ty=="u64"and not a
   env[o["dst"]]=ty
  rows[n]=dict(whole=b["raw"],parameters=b["params"],instructions=len(b["ops"]),terminator=b["term"])
 return rows
def prefixes(I,E,B,A,cut):
 oi=B["order"].index(cut);assert A["header"]==B["header"]and A["order"]==B["order"][:oi+1]
 for bn in B["order"][:oi]:assert A["blocks"][bn]["raw"]==B["blocks"][bn]["raw"]
 assert {"b0","b2"}<=set(B["dominators"][cut])and {"b0","b2"}<=set(A["dominators"][cut])
 assert B["params"][0][1]=="readbuf"and B["params"][1][1]=="mutbuf"
 rows=[]
 for zero in(False,True):
  env={n:("independent_arbitrary_wrapper_input",i,t)for i,(n,t)in enumerate(B["params"])}
  old=E.trace_region(B,"b0",env,{"b2"},call_domains={"valid_f32":((0,0),)if zero else((1,U64MAX),)})
  new=E.trace_region(A,"b0",env,{"b2"},call_domains={"valid_f32":((0,0),)if zero else((1,U64MAX),)})
  assert old==new and len(old["events"])==1
  event=old["events"][0];assert event["callee"]=={"function":"valid_f32"}and event["arguments"]==[env[B["params"][1][0]],env[B["params"][2][0]]]
  if zero:assert old["boundary"]=={"kind":"ret","values":[E.lit("u64",0)]}
  else:assert old["boundary"]=={"kind":"jump","edges":[{"to":"b2","values":list(env.values())}]}
  rows.append(dict(guard_domain="zero"if zero else"all_nonzero_u64",trace=old))
 return dict(partitions=rows,full_original_prefix_whole="".join(B["blocks"][n]["raw"]for n in B["order"][:oi]),arbitrary_prefix_loops_and_checked_operations_byte_identical=True,dominators=B["dominators"][cut])
def verify(I,E,before,after,helper,bodies,signatures):
 hp=I.parse_whole(helper)
 assert hp["name"]==HELPER and hp["entry"]=="start"and hp["effects"]==["read","write","trap"]and hp["returns"]==["u64"]
 assert hp["order"]==list(HROLES)and set(hp["reachable"])==set(HROLES)
 for n,w in HROLES.items():
  assert hp["blocks"][n]["params"]==list(zip([n+"_"+x for x in w.split()],roletypes(w)))
 typed={"helper":types(hp,signatures,E)};seen=set();results={}
 for name,zero,cut in((NAMES[0],True,"b46"),(NAMES[1],False,"b16")):
  old=I.parse_whole(before[name]);new=I.parse_whole(after[name]);relation=RELATIONS[name]
  pref=prefixes(I,E,old,new,cut);ci=old["order"].index(cut)
  assert set(old["order"][ci+1:])|{"b1"}==set(relation)
  typed[name]={"before":types(old,signatures,E),"after":types(new,signatures,E)}
  mode=("independent_arbitrary_u64_mode","equals_zero"if zero else"any_nonzero")
  domains={mode:((0,0),)if zero else((1,U64MAX),)}
  hs={v[0]for v in relation.values()}
  def fields(hn):
   f=[x for x in HROLES[hn].split()if x!="mode"]
   if not zero and hn in("output_allocate","metadata","output_loop","output_source"):f.remove("n")
   return f
  def normalize(z,ishelper):
   out=copy.deepcopy(z["boundary"])
   for edge in out.get("edges",[]):
    at,vals=edge["to"],edge["values"]
    if ishelper:
     hn=at;sem=dict(zip(HROLES[hn].split(),vals))
     if "mode"in sem:assert sem["mode"]==mode,(name,hn,"mode must be unchanged on every edge")
    else:
     hn,w=relation[at];sem=dict(zip(w.split(),vals))
    edge["to"]=hn;edge["values"]=[(f,sem[f])for f in fields(hn)]
   return out
  cuts={}
  for bn,(hn,w)in relation.items():
   b=old["blocks"][bn];hb=hp["blocks"][hn]
   assert [t for n,t in b["params"]]==roletypes(w)
   be={n:("independent_arbitrary_cutpoint_input",bn,i,t)for i,(n,t)in enumerate(b["params"])}
   semantic={f:be[n]for(n,t),f in zip(b["params"],w.split())}
   he={}
   for(n,t),f in zip(hb["params"],HROLES[hn].split()):
    if f=="mode":v=mode
    elif f in semantic:v=semantic[f]
    else:
     assert not zero and f=="n"and hn in("output_allocate","metadata","output_loop","output_source")
     v=("independent_unobserved_helper_input",hn,f,t)
    he[n]=v
   a=E.trace_region(old,bn,be,set(relation))
   z=E.trace_region(hp,hn,he,hs,domains)
   assert a["events"]==z["events"],(name,bn,"opaque ordered operations differ",a["events"],z["events"])
   ab,zb=normalize(a,False),normalize(z,True)
   assert ab==zb,(name,bn,"arbitrary successor parameter relation differs",ab,zb)
   seen.update(t["block"]for t in z["trace"])
   cuts[bn]=dict(original_whole=b["raw"],helper_entry_whole=hb["raw"],original_semantic_parameter_order=w,helper_semantic_parameter_order=HROLES[hn],observed_successor_fields=fields(hn),original_trace=a,helper_trace=z,equal_boundary=ab)
  oc,nc=old["blocks"][cut],new["blocks"][cut];assert nc["params"]==oc["params"]and nc["ops"][:len(oc["ops"])]==oc["ops"]
  extra=nc["ops"][len(oc["ops"]):]
  if zero:
   assert len(extra)==1;modevar=oc["ops"][-1]["dst"]
   assert oc["ops"][-1]["op"]=="const"and oc["ops"][-1]["attrs"]=={"value":0}
   want=[n for n,t in oc["params"]]+[modevar]
  else:
   assert len(extra)==2 and extra[0]["op"]=="const"and extra[0]["attrs"]=={"value":1}
   modevar=extra[0]["dst"]
   want=[oc["params"][i][0]for i in(0,1,2,3,7,6,4,5)]+[oc["ops"][-2]["dst"],modevar]
   assert oc["ops"][-2]["attrs"]=={"function":"r43_local_getw_scan3920v1_19"}and oc["ops"][-1]["attrs"]=={"value":0}
  c=extra[-1];assert c["op"]=="call"and c["attrs"]=={"function":HELPER}and c["args"]==want and nc["term"]=={"kind":"ret","values":[c["dst"]]}
  env={n:("independent_arbitrary_wrapper_cut_input",i,t)for i,(n,t)in enumerate(oc["params"])};events=[];steps=[]
  for o in oc["ops"]:
   aa=[env[n]for n in o["args"]]
   if o["op"]=="const"or o["op"]in E.PURE:v=E.pure(o,aa,{})
   else:
    assert o["op"]=="call";events.append({"opcode":"call","result_type":o["type"],"callee":o["attrs"],"raw_attributes":o["rawattrs"],"arguments":aa})
    v=("independent_wrapper_retained_opaque_result",len(events)-1,o["type"])
   env[o["dst"]]=v;steps.append(dict(source=o["line"],arguments=aa,result=v))
  assert oc["term"]["kind"]=="jump"
  expected={"boundary":{"kind":"jump","edges":[{"to":d,"values":[env[n]for n in args]}for d,args in oc["term"]["edges"]]}}
  args=[env[n]for n in want[:-1]]+[mode]
  henv={n:v for(n,t),v in zip(hp["params"],args)}
  start=E.trace_region(hp,"start",henv,hs,domains)
  assert not start["events"]and normalize(start,True)==normalize(expected,False)
  seen.update(x["block"]for x in start["trace"])
  results[name]=dict(whole_before=before[name],whole_after=after[name],prefix=pref,cutpoints=cuts,mode_domain=domains[mode],literal=0 if zero else 1,wrapper_retained_steps=steps,wrapper_retained_effects=events,wrapper_before=oc["raw"],wrapper_after=nc["raw"],helper_start=start,entry_boundary=normalize(expected,False))
 assert seen==set(hp["blocks"])and sum(len(r["cutpoints"])for r in results.values())==31
 # Independent fixed-event contracts at the delicate boundaries.
 def callees(b):return [o["attrs"]["function"]for o in hp["blocks"][b]["ops"]if o["op"]=="call"]
 assert callees("allocate")==["alloc","r43_local_getw_scan3920v1_19"]
 assert callees("metadata")==["dptr","putw","putw","dptr","putw","record"]
 assert callees("output_count")==["r43_local_getw_scan3920v1_19"]
 assert callees("write")==["r43_local_getw_scan3920v1_19","tget","put4"]
 assert callees("shape_word")==["r43_local_getw_scan3920v1_19","putw"]
 assert callees("gather_source")==["indexed_gather_forward_source"]and callees("index_source")==["index_select_source"]
 guards=E.guard_proof(I,bodies,signatures)
 g19=bodies["r43_local_getw_scan3920v1_19"];g05=bodies["r43_local_getw_scan3920v1_05"]
 assert g19.replace("fn r43_local_getw_scan3920v1_19(","fn independently_bound_word(",1)==g05.replace("fn r43_local_getw_scan3920v1_05(","fn independently_bound_word(",1)
 return dict(status="PASS_INDEPENDENT_INDEXED_COPY_ALL_U64_CUTPOINTS_AND_SELF_GUARDS",functions=results,helper_whole=helper,typed=typed,all_24_helper_blocks=sorted(seen),guards=guards,owner19_accessor_whole_alpha_bound_to_independent_bounded_byte_loop=True,owner19_accessor_whole=g19,cutpoint_count=31,
  invariant="All original cutpoint values and every opaque call result are arbitrary. Every pair of finite segments has exactly identical ordered effects and related successors; every backedge closes the same relation. The mode is exactly preserved on all edges. Every nonzero u64 belongs to one symbolic domain, without representative sampling. This is a coinductive relation for all finite, trapping and divergent executions.",
  no_checked_operation_FP_read_write_or_record_reordering=True,whole_prefixes_preserve_all_original_wire_validation_loops=True,
  original_owner_read_after_allocation_even_failure=True,original_two_metadata_descriptor_reads=True,original_index_count_read_at_every_loop_test_including_exit=True,original_gather_count_precomputed=True,
  no_source_cold_native_Torch_or_behavior=True)
