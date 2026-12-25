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
def normalize_boundary(result,tracked,helper,mode):
 b=copy.deepcopy(result["boundary"])
 for e in b.get("edges",[]):
  dest,values=e["to"],e["values"]
  if helper and dest in CARRY:assert values[-1]==mode,("mode identity lost",dest,values);values=values[:-1]
  if dest==("b8"if helper or tracked else"b1"):dest="allocation_failure";values=[]
  if helper and not tracked and dest=="b12":values=values[-1:]
  e["to"],e["values"]=dest,values
 return b
def prefix_partitions(I,B,A):
 classes=(("five",((5,5),)),("six",((6,6),)),("eleven_to_fifteen",((11,15),)),("other_below_eleven",((0,4),(7,10))),("above_fifteen",((16,U64MAX),)))
 rr=sorted(r for n,rs in classes for r in rs);pos=0
 for lo,hi in rr:assert lo==pos and lo<=hi;pos=hi+1
 assert pos==1<<64
 result=[]
 for zero,(label,rs)in itertools.product((False,True),classes):
  env={n:("independent_entry_argument",i,t)for i,(n,t)in enumerate(B["params"])}
  opcode=env[B["params"][1][0]];cd={"valid_f32":((0,0),)if zero else((1,U64MAX),)}
  a=trace_region(B,B["entry"],env,{"b7"},{opcode:rs},cd);z=trace_region(A,A["entry"],env,{"b7"},{opcode:rs},cd)
  assert a==z;success=a["boundary"]["kind"]=="jump"
  assert success==(not zero and label in("five","six","eleven_to_fifteen"))
  assert [e["callee"]["function"]for e in a["events"]]==["valid_f32"]+(["terror"]if not zero and not success else[])
  if success:assert a["boundary"]["edges"]==[{"to":"b7","values":list(env.values())}]
  result.append({"valid_return_domain":"zero"if zero else"all_nonzero_u64","opcode_class":label,"opcode_closed_intervals":rs,"success":success,"complete_trace":a})
 return {"case_count":len(result),"all_u64_opcode_intervals_without_gap":rr,"cases":result}
def body_proof(I,before,after,helper,signatures):
 H=I.parse_whole(helper);typed={"helper":typecheck(H,signatures)};rows={};visited=set()
 assert H["name"]==HELPER and H["entry"]=="b7"and H["effects"]==["read","write","trap"]
 assert H["order"]==list(BODY)+["recorded_tail","unrecorded_tail"]
 assert H["params"]==[("v37","mutbuf"),("v38","u64"),("v39","u64"),("unary_nograd_mode_b7","u64")]
 for tracked,name in((True,NAMES[0]),(False,NAMES[1])):
  B=I.parse_whole(before[name]);A=I.parse_whole(after[name])
  assert B["header"]==A["header"]and A["order"]==list(PREFIX)+["b7"]
  typed[name]={"before":typecheck(B,signatures),"after":typecheck(A,signatures)}
  for n in PREFIX:assert B["blocks"][n]["raw"]==A["blocks"][n]["raw"]
  w=A["blocks"]["b7"];assert w["params"]==B["blocks"]["b7"]["params"]and len(w["ops"])==2
  k,c=w["ops"];literal=0 if tracked else 1
  assert k["op"]=="const"and k["attrs"]=={"value":literal}and k["type"]=="u64"
  assert c["op"]=="call"and c["attrs"]=={"function":HELPER}and c["args"]==[n for n,t in w["params"]]+[k["dst"]]
  assert w["term"]=={"kind":"ret","values":[c["dst"]]}
  mode=("independent_arbitrary_mode","u64","zero"if tracked else"nonzero")
  domains={mode:((0,0),)if tracked else((1,U64MAX),)}
  old_body=list(BODY)if tracked else["b7","b1","b9","b10","b11","b12"]
  assert set(B["blocks"])==set(PREFIX)|set(old_body);cutpoints={}
  for n in old_body:
   h="b8"if n=="b1"else n
   old=B["blocks"][n];shared=H["blocks"][h];be=params(old,n)
   if n=="b1":
    assert old["params"]==[]and shared["params"]==[("v50","mutbuf")]
    he={"v50":("unobserved_failure_state","mutbuf")}
   elif not tracked and n=="b12":
    assert old["params"]==[("v90","u64")]
    he={x:("unobserved_terminal_argument",x,t)for x,t in shared["params"]}
    he["v90"]=be["v90"];he["unary_nograd_mode_b12"]=mode
   else:
    assert shared["params"]==old["params"]+([("unary_nograd_mode_"+h,"u64")]if h in CARRY else[])
    he=dict(be)
    if h in CARRY:he["unary_nograd_mode_"+h]=mode
   a=trace_region(B,n,be,set(old_body));z=trace_region(H,h,he,set(BODY),domains)
   assert a["events"]==z["events"],(name,n,"ordered calls, reads, writes or possible traps changed")
   ab=normalize_boundary(a,tracked,False,mode);zb=normalize_boundary(z,tracked,True,mode)
   assert ab==zb,(name,n,"outgoing arbitrary state differs",ab,zb)
   visited.update(x["block"]for x in z["trace"])
   cutpoints[n]={"original":a,"shared":z,"normalized_equal_boundary":ab,"all_block_arguments_and_call_results_unrestricted":True}
  prefix=prefix_partitions(I,B,A)
  rows[name]={"mode_domain":domains[mode],"fixed_literal":literal,"cutpoints":cutpoints,"prefix":prefix,"whole_before":before[name],"whole_after":after[name]}
 assert visited==set(H["blocks"])and sum(len(r["cutpoints"])for r in rows.values())==12
 expect={"b7":["dptr","r43_local_getw_scan3920v1_05","r43_local_getw_scan3920v1_05","tnew"],"b9":["r43_local_getw_scan3920v1_05","dptr","r43_local_getw_scan3920v1_05"],"b11":["tget","unary_value","put4"],"recorded_tail":["record"],"unrecorded_tail":[]}
 for b,seq in expect.items():assert [o["attrs"]["function"]for o in H["blocks"][b]["ops"]if o["op"]=="call"]==seq
 return {"status":"PASS_INDEPENDENT_ALL_U64_UNARY_NOGRAD_CUTPOINT_EQUIVALENCE","functions":rows,"helper_whole":helper,"typed_operations":typed,"all_eight_helper_blocks_covered":sorted(visited),"loop_argument_invariant":"Each arbitrary original block state is related pointwise; both backedges preserve it and carry exactly the same mode token. This establishes every finite execution prefix, including trapping prefixes, and matching loop divergence without sampling any memory or float value.","no_source_cold_or_behavior":True}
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
def verify(I,before,after,helper,bodies,signatures):
 return {"body":body_proof(I,before,after,helper,signatures),"guards":guard_proof(I,bodies,signatures)}
