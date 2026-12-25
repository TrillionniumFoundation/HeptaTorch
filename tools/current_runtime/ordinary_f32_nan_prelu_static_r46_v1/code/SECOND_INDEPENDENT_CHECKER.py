import copy,itertools,json
U64MAX=(1<<64)-1
PURE={"compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge","bool.and","bool.or","bool.not","select","int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or","bit.xor"}
NAMES=("half_neg_previous_unary","native_softmin_protocol_nograd_neg")
HELPER="capacity_f32_unary_nograd_body_r46_v1"
PREFIX=("b0","b1","b2","b3","b5")
BODY=("b7","b8","b9","b10","b11","b12")
CARRY={"b7","b9","b10","b11","b12"}
def lit(ty,v):return ("literal",ty,v)
def islit(v):return isinstance(v,tuple)and len(v)==3 and v[0]=="literal"
def params(block,label):return {n:("independent_arbitrary_block_argument",label,i,ty)for i,(n,ty)in enumerate(block["params"])}
def ranges(value,domains):
 if islit(value)and value[1]=="u64":return ((value[2],value[2]),)
 return domains.get(value)
def compare_ranges(op,a,b,domains):
 ar,br=ranges(a,domains),ranges(b,domains)
 if ar is None or br is None:return None
 outcomes=set()
 for lo,hi in ar:
  for bl,bh in br:
   if op=="compare.eq":v=True if lo==hi==bl==bh else False if hi<bl or bh<lo else None
   elif op=="compare.ne":v=False if lo==hi==bl==bh else True if hi<bl or bh<lo else None
   elif op=="compare.lt":v=True if hi<bl else False if lo>=bh else None
   elif op=="compare.le":v=True if hi<=bl else False if lo>bh else None
   elif op=="compare.gt":v=True if lo>bh else False if hi<=bl else None
   elif op=="compare.ge":v=True if lo>=bh else False if hi<bl else None
   else:raise AssertionError(op)
   if v is None:return None
   outcomes.add(v)
 return lit("bool",outcomes.pop())if len(outcomes)==1 else None
def pure(o,aa,domains):
 op,ty,attrs=o["op"],o["type"],o["attrs"]
 if op=="const":assert not aa and set(attrs)=={"value"};return lit(ty,attrs["value"])
 assert op in PURE and not attrs,(op,attrs)
 if op.startswith("compare."):
  r=compare_ranges(op,*aa,domains)
  if r is not None:return r
 if op=="select"and islit(aa[0]):assert aa[0][1]=="bool";return aa[1 if aa[0][2]else 2]
 if all(islit(v)for v in aa):
  vv=[v[2]for v in aa]
  if op=="bool.and":return lit("bool",vv[0]and vv[1])
  if op=="bool.or":return lit("bool",vv[0]or vv[1])
  if op=="bool.not":return lit("bool",not vv[0])
  if op=="int.add.wrap":return lit(ty,(vv[0]+vv[1])&U64MAX)
  if op=="int.sub.wrap":return lit(ty,(vv[0]-vv[1])&U64MAX)
  if op=="int.mul.wrap":return lit(ty,(vv[0]*vv[1])&U64MAX)
  if op=="bit.and":return lit(ty,vv[0]&vv[1])
  if op=="bit.or":return lit(ty,vv[0]|vv[1])
  if op=="bit.xor":return lit(ty,vv[0]^vv[1])
 return ("independent_pure_expression",ty,op,tuple(aa))
def typecheck(p,signatures):
 rows={}
 for bn,b in p["blocks"].items():
  env=dict(b["params"])
  for o in b["ops"]:
   aa=[env[x]for x in o["args"]];ty=o["type"];op=o["op"]
   if op=="const":assert aa==[]and ty in("u64","bool")
   elif op=="call":
    sig=signatures[o["attrs"]["function"]];assert tuple(t.encode()for t in aa)==sig[0]and(ty.encode(),)==sig[1],(p["name"],bn,o)
   elif op.startswith("compare."):assert aa==["u64","u64"]and ty=="bool"
   elif op in("bool.and","bool.or"):assert aa==["bool","bool"]and ty=="bool"
   elif op=="bool.not":assert aa==["bool"]and ty=="bool"
   elif op=="select":assert aa==["bool",ty,ty]
   else:assert op in PURE and aa==["u64","u64"]and ty=="u64",(p["name"],bn,o)
   env[o["dst"]]=ty
  rows[bn]={"parameters":b["params"],"complete_operations":len(b["ops"]),"terminator":b["term"]}
 return rows
def trace_region(p,start,initial,stops,domains=None,call_domains=None,terror_is_zero=False):
 env=dict(initial);domains=dict(domains or{});call_domains=call_domains or{}
 events=[];traces=[];at=start;seen=set()
 while True:
  assert at not in seen,("not a transparent finite segment",p["name"],start,at)
  seen.add(at);b=p["blocks"][at];assert set(env)=={x for x,t in b["params"]}
  steps=[]
  for o in b["ops"]:
   aa=[env[x]for x in o["args"]]
   if o["op"]=="const"or o["op"]in PURE:v=pure(o,aa,domains)
   else:
    assert o["op"]=="call",("opaque operation must be an original call",o)
    events.append({"opcode":"call","result_type":o["type"],"callee":o["attrs"],"raw_attributes":o["rawattrs"],"arguments":aa})
    v=("independent_ordered_opaque_result",len(events)-1,o["type"]);fn=o["attrs"]["function"]
    if fn=="terror"and terror_is_zero:v=lit("u64",0)
    elif fn in call_domains:domains[v]=tuple(call_domains[fn])
   env[o["dst"]]=v;steps.append({"source_instruction":o["line"],"arguments":aa,"result":v})
  traces.append({"block":at,"complete_block":b["raw"],"steps":steps})
  t=b["term"]
  if t["kind"]=="ret":return {"events":events,"boundary":{"kind":"ret","values":[env[x]for x in t["values"]]},"trace":traces,"domains":domains}
  edges=[{"to":d,"values":[env[x]for x in vals]}for d,vals in t["edges"]]
  pred=env[t["condition"]]if t["kind"]=="branch"else None
  chosen=edges[0]if t["kind"]=="jump"else edges[0 if pred[2]else 1]if islit(pred)and pred[1]=="bool"else None
  if chosen and chosen["to"]not in stops:
   at=chosen["to"];env={n:v for(n,t),v in zip(p["blocks"][at]["params"],chosen["values"])};continue
  if chosen:boundary={"kind":"jump","edges":[chosen]}
  else:
   assert all(e["to"]in stops for e in edges),(p["name"],start,edges)
   boundary={"kind":"branch","condition":pred,"edges":edges}
  return {"events":events,"boundary":boundary,"trace":traces,"domains":domains}
def zero_return(result):
 v=result["boundary"]["values"][0];rs=ranges(v,result["domains"])
 assert rs is not None and len(rs)==1 and(rs[0]==(0,0)or rs[0][0]>=1),(v,rs)
 return rs==((0,0),)
def guard_proof(I,bodies,signatures):
 p={n:I.parse_whole(bodies[n])for n in("terror","valid","valid_f32","tensor_dtype","rankn_previous_valid")}
 typed={n:typecheck(v,signatures)for n,v in p.items()};error_rows=[]
 for zero in(False,True):
  b=p["terror"];env={n:("independent_guard_argument",i,t)for i,(n,t)in enumerate(b["params"])}
  z=trace_region(b,b["entry"],env,set(),call_domains={"f64selection_low_state_word_r43_v1":((0,0),)if zero else((1,U64MAX),)})
  assert z["boundary"]=={"kind":"ret","values":[lit("u64",0)]}
  assert [e["callee"]["function"]for e in z["events"]]==["f64selection_low_state_word_r43_v1"]+(["putw"]if zero else[])
  error_rows.append({"status_zero":zero,"trace":z})
 valid_rows=[]
 for prior_zero,over_four,geometry_zero in itertools.product((False,True),repeat=3):
  b=p["valid"];env={n:("independent_guard_argument",i,t)for i,(n,t)in enumerate(b["params"])}
  cd={"rankn_previous_valid":((0,0),)if prior_zero else((1,U64MAX),),"f64selection_state_word_v1":((5,U64MAX),)if over_four else((0,4),),"resize_inplace_geometry_admit_v1":((0,0),)if geometry_zero else((1,U64MAX),)}
  z=trace_region(b,b["entry"],env,set(),call_domains=cd,terror_is_zero=True)
  assert zero_return(z)==(prior_zero or over_four or geometry_zero)
  assert [e["callee"]["function"]for e in z["events"]]==["rankn_previous_valid"]+([]if prior_zero else["dptr","f64selection_state_word_v1"]+(["terror"]if over_four else["resize_inplace_geometry_admit_v1"]))
  if not prior_zero:
   assert z["events"][1]["arguments"]==list(env.values())
   assert z["events"][2]["arguments"]==[env[b["params"][0][0]],("independent_ordered_opaque_result",1,"u64")]
  valid_rows.append({"prior_zero":prior_zero,"rank_interval":cd["f64selection_state_word_v1"],"opaque_geometry_zero":geometry_zero,"trace":z})
 f32_rows=[]
 for valid_zero,dtype_zero in itertools.product((False,True),repeat=2):
  b=p["valid_f32"];env={n:("independent_guard_argument",i,t)for i,(n,t)in enumerate(b["params"])}
  cd={"valid":((0,0),)if valid_zero else((1,U64MAX),),"tensor_dtype":((0,0),)if dtype_zero else((1,U64MAX),)}
  z=trace_region(b,b["entry"],env,set(),call_domains=cd,terror_is_zero=True)
  failure=valid_zero or not dtype_zero
  assert z["boundary"]=={"kind":"ret","values":[lit("u64",0 if failure else 1)]}
  assert [e["callee"]["function"]for e in z["events"]]==["valid"]+([]if valid_zero else["tensor_dtype"]+([]if dtype_zero else["terror"]))
  if not valid_zero:assert z["events"][0]["arguments"]==z["events"][1]["arguments"]==list(env.values())
  f32_rows.append({"valid_zero":valid_zero,"dtype_interval":cd["tensor_dtype"],"trace":z})
 d=p["tensor_dtype"];env={n:("independent_guard_argument",i,t)for i,(n,t)in enumerate(d["params"])}
 dz=trace_region(d,d["entry"],env,set())
 assert [e["callee"]["function"]for e in dz["events"]]==["dptr","r43_local_getw_alpha_f64_partition_r39_v1"]
 assert dz["events"][0]["arguments"]==list(env.values())
 assert dz["events"][1]["arguments"]==[env[d["params"][0][0]],("independent_pure_expression","u64","int.add.wrap",(("independent_ordered_opaque_result",0,"u64"),lit("u64",576)))]
 assert dz["boundary"]=={"kind":"ret","values":[("independent_ordered_opaque_result",1,"u64")]}
 names=("f64selection_state_word_v1","r43_local_getw_alpha_f64_partition_r39_v1","r43_local_getw_scan3920v1_05")
 assert len({bodies[n].replace("fn "+n+"(","fn independent_unsigned_word(",1)for n in names})==1
 raw=I.parse_whole(bodies[names[0]]);assert raw["order"]==["b0","b1","b2","b3"]
 def ops(b):return [(o["type"],o["op"],o["args"],o["attrs"])for o in raw["blocks"][b]["ops"]]
 assert ops("b0")==[("u64","call",["v0","v1"],{"function":"object_address"}),("u64","const",[],{"value":0})]
 assert raw["blocks"]["b0"]["term"]=={"kind":"jump","edges":[("b1",["v0","v2","v3","v3"])]}
 assert ops("b1")==[("u64","const",[],{"value":8}),("bool","compare.lt",["v7","v8"],{})]
 assert raw["blocks"]["b1"]["term"]=={"kind":"branch","condition":"v9","edges":[("b2",["v4","v5","v6","v7"]),("b3",["v4","v6"])]}
 assert ops("b2")==[("u64","int.add.wrap",["v11","v13"],{}),("usize","int.cast",["v18"],{"mode":"wrap"}),("u8","buffer.load",["v10","v19"],{}),("u64","int.cast",["v20"],{"mode":"wrap"}),("u64","const",[],{"value":8}),("u64","int.mul.wrap",["v13","v22"],{}),("u64","int.shl.checked",["v21","v23"],{}),("u64","bit.or",["v12","v24"],{}),("u64","const",[],{"value":1}),("u64","int.add.wrap",["v13","v26"],{})]
 assert raw["blocks"]["b2"]["term"]=={"kind":"jump","edges":[("b1",["v10","v11","v25","v27"])]}
 assert raw["blocks"]["b3"]["ops"]==[]and raw["blocks"]["b3"]["term"]=={"kind":"ret","values":["v16"]}
 positions=[{"index":i,"offset":i,"checked_shift":8*i,"result_bit_interval":[8*i,8*i+7]}for i in range(8)]
 assert all(r["checked_shift"]<64 for r in positions)
 return {"status":"PASS_INDEPENDENT_F32_RANK_AT_MOST_FOUR_SELF_GUARD_PARTITIONS","types":typed,"terror_two_partitions":error_rows,"valid_eight_partitions":valid_rows,"valid_f32_four_partitions":f32_rows,"dtype_descriptor_mapping":dz,"three_unsigned_accessors_whole_declaration_alpha_equal":{n:bodies[n]for n in names},"raw_word_loop_bounded_induction":positions,"conclusion":"A nonzero valid_f32 result requires the same node to pass the original valid call; its rank word is in [0,4] and its dtype word at descriptor+576 is zero. Original status, invalid-node and opaque geometry failure behavior remains unchanged.","geometry":"resize_inplace_geometry_admit_v1 is an unchanged opaque call. Only its arbitrary zero/nonzero return is classified; no geometry body is expanded.","no_float_computation_or_sample_execution":True}

NAN_NAMES=("native_f32_nan_to_num","native_f32_prelu")
NAN_HELPER="capacity_f32_nan_prelu_output_body_r46_v1"
FIELD_NAMES={"s":"state","x":"input","y":"output","r":"tracking","p0":"weight_or_nan","p1":"positive","p2":"negative","yp":"output_descriptor","xp":"input_descriptor","n":"count","i":"index","m":"mode","value":"word"}
OLD_NAN={"layout":"s x y r p0 p1 p2","prepare":"s x y r p0 p1 p2","loop":"s x y r p0 p1 p2 n i","element":"s x y r p0 p1 p2 n i","complete":"s x y r","result":"y","record_node":"s x y","failure":""}
OLD_PRELU={"layout":"s x p0 y r","prepare":"s x p0 y r","loop":"s x p0 y r yp xp n i","element":"s x p0 y r yp xp n i","complete":"s x p0 y r","result":"y","record_node":"s x p0 y","failure":""}
SHARED_FIELDS={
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
"complete":"s x y r p0 m","result":"y","record_select":"s x y p0 m","record_nan":"s x y","record_prelu":"s x y p0"}
def typed_complete(p,signatures):
 out=typecheck(p,signatures)
 for bn,b in p["blocks"].items():
  env=dict(b["params"])
  for o in b["ops"]:env[o["dst"]]=o["type"]
  t=b["term"]
  if t["kind"]=="ret":assert [env[x]for x in t["values"]]==p["returns"]
  else:
   if t["kind"]=="branch":assert env[t["condition"]]=="bool"
   for d,vs in t["edges"]:assert [env[x]for x in vs]==[ty for x,ty in p["blocks"][d]["params"]]
 return out
def self_prefix(I,b,w):
 specs=[("admit",1,"refresh")]if b["name"]==NAN_NAMES[0]else[("admit_input",1,"admit_weight"),("admit_weight",2,"shape")]
 states,iterations=I.entry_origins(b);records=[]
 for bn,arg,nextblock in specs:
  p=b["blocks"][bn];assert w["blocks"][bn]["raw"]==p["raw"]and len(p["ops"])==3
  call,z,c=p["ops"];assert call["op"]=="call"and call["attrs"]=={"function":"valid_f32"}
  assert states[bn][call["args"][0]]=={("entry",0)}and states[bn][call["args"][1]]=={("entry",arg)}
  assert z["op"]=="const"and z["attrs"]=={"value":0}and c["op"]=="compare.eq"and c["args"]==[call["dst"],z["dst"]]
  assert p["term"]["condition"]==c["dst"]and [x[0]for x in p["term"]["edges"]]==["failure",nextblock]
  assert bn in b["dominators"]["layout"]and nextblock in b["dominators"]["layout"]and"layout"not in I.reachable_omitting(b,(bn,1))
  for zero in(False,True):
   env=params(p,"prefix_"+bn)
   a=trace_region(b,bn,env,{"failure",nextblock},call_domains={"valid_f32":((0,0),)if zero else((1,U64MAX),)})
   zt=trace_region(w,bn,env,{"failure",nextblock},call_domains={"valid_f32":((0,0),)if zero else((1,U64MAX),)})
   assert a==zt and a["boundary"]["kind"]=="jump"and a["boundary"]["edges"][0]["to"]==("failure"if zero else nextblock)
   assert len(a["events"])==1 and a["events"][0]["callee"]=={"function":"valid_f32"}
   records.append({"guard":bn,"entire_guard_return_domain":((0,0),)if zero else((1,U64MAX),),"trace":a})
 failure=b["blocks"]["failure"];env=params(failure,"failure");ret=trace_region(b,"failure",env,set())
 assert ret["events"]==[]and ret["boundary"]=={"kind":"ret","values":[lit("u64",0)]}
 combos=[]
 for zeros in itertools.product((False,True),repeat=len(specs)):
  seq=[];success=True
  for (bn,arg,nxt),zero in zip(specs,zeros):
   if success:seq.append((bn,zero));success=success and not zero
  combos.append({"all_return_domains_zero_flags":zeros,"ordered_actual_guard_calls":seq,"success_possible":success})
 rankproof=None
 if b["name"]==NAN_NAMES[1]:
  rb=b["blocks"]["weight_rank"];rd,one,c=rb["ops"]
  assert rd["op"]=="call"and rd["attrs"]=={"function":"r43_local_getw_scan3920v1_16"}
  assert one["op"]=="const"and one["attrs"]=={"value":1}and c["op"]=="compare.le"and c["args"]==[rd["dst"],one["dst"]]
  assert rb["term"]=={"kind":"branch","condition":c["dst"],"edges":[("refresh_input",["rs","rx","rw"]),("shape_failure",["rs"])]}
  assert states["weight_rank"][rd["args"][0]]=={("entry",0)}and states["weight_rank"][rd["args"][1]]=={("local","shape","wp")}
  d=next(o for o in b["blocks"]["shape"]["ops"]if o["dst"]=="wp");assert d["attrs"]=={"function":"dptr"}
  assert states["shape"][d["args"][0]]=={("entry",0)}and states["shape"][d["args"][1]]=={("entry",2)}
  assert"weight_rank"in b["dominators"]["layout"]and"layout"not in I.reachable_omitting(b,("weight_rank",0))
  rankproof=[]
  for domain,success in((((0,1),),True),(((2,U64MAX),),False)):
   env=params(rb,"weight_rank")
   a=trace_region(b,"weight_rank",env,{"refresh_input","shape_failure"},call_domains={"r43_local_getw_scan3920v1_16":domain})
   z=trace_region(w,"weight_rank",env,{"refresh_input","shape_failure"},call_domains={"r43_local_getw_scan3920v1_16":domain})
   assert a==z and a["boundary"]["edges"][0]["to"]==("refresh_input"if success else"shape_failure")
   rankproof.append({"domain":domain,"trace":a})
  er=b["blocks"]["shape_failure"];ev=trace_region(b,"shape_failure",params(er,"shape_failure"),set())
  assert len(ev["events"])==1 and ev["events"][0]["callee"]=={"function":"terror"}and ev["events"][0]["arguments"][-1]==lit("u64",2)
  assert ev["boundary"]=={"kind":"ret","values":[("independent_ordered_opaque_result",0,"u64")]}
 return {"entry_origins_iterations":iterations,"guard_traces":records,"whole_guard_combinations":combos,"weight_rank_two_intervals":rankproof,"all_prefix_blocks_whole_unchanged":True}
def nan_body(I,before,after,helper,signatures):
 H=I.parse_whole(helper);assert H["name"]==NAN_HELPER and H["order"]==list(SHARED_FIELDS)and H["entry"]=="layout"
 assert H["effects"]==["read","write","trap"]
 for bn,words in SHARED_FIELDS.items():assert H["blocks"][bn]["params"]==[(bn+"_"+n,"mutbuf"if n=="s"else"u64")for n in words.split()]
 typed={"helper":typed_complete(H,signatures)};allrows={};covered=set()
 for name,oldfields,modezero in((NAN_NAMES[0],OLD_NAN,True),(NAN_NAMES[1],OLD_PRELU,False)):
  B=I.parse_whole(before[name]);A=I.parse_whole(after[name]);index=B["order"].index("layout")
  pre=B["order"][:index];assert A["header"]==B["header"]and A["order"]==pre+["layout"]
  assert set(B["order"][index:])|{"failure"}==set(oldfields)
  for bn in pre:assert A["blocks"][bn]["raw"]==B["blocks"][bn]["raw"]
  typed[name]={"before":typed_complete(B,signatures),"after":typed_complete(A,signatures)}
  toshared=lambda bn:"record_select"if bn=="record_node"else bn
  fromshared={toshared(bn):bn for bn in oldfields}
  mode=("independent_unrestricted_u64_mode",0 if modezero else"all_nonzero")
  domains={mode:((0,0),)if modezero else((1,U64MAX),)}
  rows={}
  def boundary(z,old_side):
   r=copy.deepcopy(z["boundary"])
   for ed in r.get("edges",[]):
    bn=ed["to"];dest=toshared(bn)if old_side else bn;ob=fromshared[dest]
    fields=oldfields[bn].split()if old_side else SHARED_FIELDS[dest].split()
    assert len(fields)==len(ed["values"]);d=dict(zip(fields,ed["values"]))
    if not old_side and"m"in d:assert d["m"]==mode
    ed["to"]=dest;ed["values"]=[(FIELD_NAMES[k],d[k])for k in oldfields[ob].split()]
   return r
  for bn,words in oldfields.items():
   hb=toshared(bn);ob=B["blocks"][bn];he=H["blocks"][hb]
   assert [t for n,t in ob["params"]]==["mutbuf"if k=="s"else"u64"for k in words.split()]
   env=params(ob,"nan_prelu_"+name+"_"+bn);sem={k:env[n]for (n,t),k in zip(ob["params"],words.split())};henv={}
   for (n,t),k in zip(he["params"],SHARED_FIELDS[hb].split()):
    henv[n]=mode if k=="m"else sem[k]if k in sem else("arbitrary_unobserved_helper_field",hb,k,t)
   a=trace_region(B,bn,env,set(oldfields));z=trace_region(H,hb,henv,set(fromshared),domains)
   assert a["events"]==z["events"],(name,bn,"opaque ordered events")
   assert boundary(a,True)==boundary(z,False),(name,bn,"observable arbitrary successor")
   covered.update(t["block"]for t in z["trace"]);rows[bn]={"old":a,"new":z,"equal_observable_boundary":boundary(a,True),"all_original_and_hidden_arguments_arbitrary":True}
  wc=A["blocks"]["layout"];bc=B["blocks"]["layout"];assert wc["params"]==bc["params"]
  expected=["ls","lx","ly","lr","lnan","lpos","lneg"]if modezero else["ls","lx","ly","lr","lw"]
  ops=wc["ops"]
  if modezero:
   assert len(ops)==2 and ops[0]["op"]=="const"and ops[0]["attrs"]=={"value":0};expected+=[ops[0]["dst"]]
  else:
   assert len(ops)==3 and ops[0]["op"]==ops[1]["op"]=="const"and ops[0]["attrs"]=={"value":0}and ops[1]["attrs"]=={"value":1};expected+=[ops[0]["dst"],ops[0]["dst"],ops[1]["dst"]]
  c=ops[-1];assert c["op"]=="call"and c["attrs"]=={"function":NAN_HELPER}and c["args"]==expected and wc["term"]=={"kind":"ret","values":[c["dst"]]}
  env=params(wc,"wrapper_"+name)
  for o in ops[:-1]:env[o["dst"]]=lit("u64",o["attrs"]["value"])
  values=[env[n]for n in c["args"]];assert values[-1]==lit("u64",0 if modezero else 1)
  hargs=dict(zip(SHARED_FIELDS["layout"].split(),values));oargs=dict(zip(oldfields["layout"].split(),[env[n]for n,t in bc["params"]]))
  assert all(hargs[k]==v for k,v in oargs.items())
  allrows[name]={"mode_domain":domains[mode],"cutpoints":rows,"prefix":self_prefix(I,B,A),"fixed_wrapper_literal":0 if modezero else 1,"complete_before":before[name],"complete_after":after[name]}
 assert covered==set(H["blocks"])and sum(len(x["cutpoints"])for x in allrows.values())==16
 expected_calls={"layout":["native_clamp_empty_layout"],"prepare":["dptr"],"nan_prepare":[],"prelu_prepare":["dptr"],"count":["r43_local_getw_scan3920v1_16"],"nan_element":["tget","native_f32_nan_to_num_word"],"prelu_element":["native_prelu_weight_index","tget","tget","native_prelu_forward_phase","native_f32_prelu_word"],"write":["taddr","put4"],"record_nan":["record"],"record_prelu":["record"]}
 for bn,names in expected_calls.items():assert [o["attrs"]["function"]for o in H["blocks"][bn]["ops"]if o["op"]=="call"]==names
 return {"status":"PASS_INDEPENDENT_NAN_PRELU_ALL_U64_CUTPOINT_EQUIVALENCE","functions":allrows,"helper_whole":helper,"all16_blocks":sorted(covered),"all16_old_cutpoints":16,"typed":typed,"induction":"Each arbitrary original cutpoint relates pointwise to shared parameters. Hidden fields remain arbitrary and cannot appear in events or observable successors. Equal events, return values, branch predicates, and mode-carrying backedges prove all finite prefixes, trapping prefixes, and divergence without sampling.","no_scalar_math_geometry_or_memory_execution":True}
def verify(I,before,after,helper,bodies,signatures):
 raw16=bodies["r43_local_getw_scan3920v1_16"].replace("fn r43_local_getw_scan3920v1_16(","fn raw_read_alias(",1)
 raw05=bodies["r43_local_getw_scan3920v1_05"].replace("fn r43_local_getw_scan3920v1_05(","fn raw_read_alias(",1)
 assert raw16==raw05
 return {"body":nan_body(I,before,after,helper,signatures),"guards":guard_proof(I,bodies,signatures),"owner16_accessor_whole_alpha_equal_owner05":True}
