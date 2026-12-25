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
 names=("f64selection_state_word_v1","r43_local_getw_alpha_f64_partition_r39_v1","r43_local_getw_scan3920v1_19")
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

NORM_NAMES=("layernorm","batchnorm_eval")
NORM_HELPER="capacity_f32_normalization_affine_tail_r46_v1"
CUTS={
 "layernorm":{"b20":("normalize","s input w b eps rank one x variance"),
              "b21":("weight_mode","s w b x"),"b23":("bias_test","s b x"),
              "b24":("bias_mode","s b x"),"b26":("layout_mode","s x")},
 "batchnorm_eval":{"b28":("normalize","s input mean raw_variance w b eps rank variance x"),
                   "b29":("weight_mode","s w b rank x"),"b31":("bias_test","s b rank x"),
                   "b32":("bias_mode","s b rank x"),"b34":("layout_mode","s x")}}
HF={
 "normalize":"s x variance eps w b rank mode","weight_mode":"s x w b rank mode",
 "weight_view":"s x w b rank mode","multiply":"s x w b rank mode",
 "bias_test":"s x b rank mode","bias_mode":"s x b rank mode",
 "bias_view":"s x b rank mode","add":"s x b mode","layout_mode":"s x mode",
 "batch_layout":"s x","layout":"s x layout"}
ACTUAL_HF={
 "normalize":"s x v eps w b r m","weight_mode":"s x w b r m",
 "weight_view":"s x w b r m","multiply":"s x w b r m",
 "bias_test":"s x b r m","bias_mode":"s x b r m","bias_view":"s x b r m",
 "add":"s x b m","layout_mode":"s x m","batch_layout":"s x","layout":"s x l"}
def norm_prefix(I,B,A,cut):
 origins,iterations=I.entry_origins(B);entry=B["blocks"]["b0"];assert B["entry"]=="b0"
 c,k,t=entry["ops"];assert c["op"]=="call"and c["attrs"]=={"function":"valid_f32"}
 assert origins["b0"][c["args"][0]]=={("entry",0)}and origins["b0"][c["args"][1]]=={("entry",1)}
 assert k["op"]=="const"and k["attrs"]=={"value":0}and t["op"]=="compare.eq"and t["args"]==[c["dst"],k["dst"]]
 assert entry["term"]["condition"]==t["dst"]and[d for d,a in entry["term"]["edges"]]==["b1","b2"]
 assert cut not in I.reachable_omitting(B,("b0",1))and{"b0","b2"}<=set(B["dominators"][cut])
 entry_cases=[]
 for domain,failed in((((0,0),),True),(((1,U64MAX),),False)):
  env=params(entry,"normalization_input_guard")
  z=trace_region(B,"b0",env,{"b1","b2"},call_domains={"valid_f32":domain})
  a=trace_region(A,"b0",env,{"b1","b2"},call_domains={"valid_f32":domain})
  assert a==z and z["boundary"]["kind"]=="jump"and z["boundary"]["edges"][0]["to"]==("b1"if failed else"b2")
  assert z["events"][0]["arguments"]==[env[B["params"][0][0]],env[B["params"][1][0]]]
  entry_cases.append({"domain":domain,"trace":z})
 f=trace_region(B,"b1",params(B["blocks"]["b1"],"input_failure"),set())
 assert f["events"]==[]and f["boundary"]=={"kind":"ret","values":[lit("u64",0)]}
 batch=B["name"]=="batchnorm_eval";rank=B["blocks"]["b2"];dptr,rd,kk,cmp=rank["ops"]
 assert dptr["attrs"]=={"function":"dptr"}and rd["attrs"]=={"function":"r43_local_getw_scan3920v1_19"}and rd["args"]==[dptr["args"][0],dptr["dst"]]
 assert origins["b2"][dptr["args"][1]]=={("entry",1)}
 assert kk["op"]=="const"and kk["attrs"]=={"value":2 if batch else 0}
 assert cmp["op"]==("compare.lt"if batch else"compare.eq")and cmp["args"]==[rd["dst"],kk["dst"]]
 assert cut not in I.reachable_omitting(B,("b2",1))
 rank_cases=[]
 intervals=[(((0,1),),True),(((2,U64MAX),),False)]if batch else[(((0,0),),True),(((1,U64MAX),),False)]
 for domain,failed in intervals:
  env=params(rank,"normalization_rank")
  z=trace_region(B,"b2",env,{"b3","b4"},call_domains={"r43_local_getw_scan3920v1_19":domain})
  a=trace_region(A,"b2",env,{"b3","b4"},call_domains={"r43_local_getw_scan3920v1_19":domain})
  assert a==z and z["boundary"]["kind"]=="jump"and z["boundary"]["edges"][0]["to"]==("b3"if failed else"b4")
  rank_cases.append({"full_re_read_rank_domain":domain,"trace":z})
 er=trace_region(B,"b3",params(B["blocks"]["b3"],"rank_error"),set())
 assert len(er["events"])==1 and er["events"][0]["callee"]=={"function":"terror"}and er["events"][0]["arguments"][-1]==lit("u64",2)
 assert er["boundary"]=={"kind":"ret","values":[("independent_ordered_opaque_result",0,"u64")]}
 specs=[("b10",2),("b11",3),("b19",4),("b24",5)]if batch else[("b11",2),("b16",3)]
 vector_rows=[]
 for bn,argpos in specs:
  block=B["blocks"][bn];assert block["raw"]==A["blocks"][bn]["raw"]
  call=[o for o in block["ops"]if o["op"]=="call"and o["attrs"]=={"function":"vector_shape"}];assert len(call)==1;call=call[0]
  assert origins[bn][call["args"][0]]=={("entry",0)}and origins[bn][call["args"][1]]=={("entry",argpos)}
  zero=[o for o in block["ops"]if o["op"]=="const"and o["attrs"]=={"value":0}]
  pred=[o for o in block["ops"]if o["op"]=="compare.eq"];assert len(zero)==len(pred)==1 and pred[0]["args"]==[call["dst"],zero[0]["dst"]]
  assert block["term"]["condition"]==pred[0]["dst"];destinations={d for d,a in block["term"]["edges"]}
  cases=[]
  for domain,failed in((((0,0),),True),(((1,U64MAX),),False)):
   z=trace_region(B,bn,params(block,"vector_"+bn),destinations,call_domains={"vector_shape":domain})
   a=trace_region(A,bn,params(block,"vector_"+bn),destinations,call_domains={"vector_shape":domain})
   assert a==z and z["boundary"]["kind"]=="jump"and z["boundary"]["edges"][0]["to"]==block["term"]["edges"][0 if failed else 1][0]
   cases.append({"whole_return_domain":domain,"trace":z})
  failblock=B["blocks"][block["term"]["edges"][0][0]]
  f=trace_region(B,failblock["name"],params(failblock,"vector_failure_"+bn),set())
  assert f["events"]==[]and f["boundary"]=={"kind":"ret","values":[lit("u64",0)]}
  vector_rows.append({"input_parameter":argpos,"whole_block":block["raw"],"cases":cases})
 assert B["blocks"]["b9"]["raw"]==A["blocks"]["b9"]["raw"]
 eps=trace_region(B,"b9",params(B["blocks"]["b9"],"epsilon_failure"),set())
 assert len(eps["events"])==1 and eps["events"][0]["callee"]=={"function":"terror"}and eps["events"][0]["arguments"][-1]==lit("u64",7)
 if batch:
  state=trace_region(B,"b17",params(B["blocks"]["b17"],"state_failure"),set())
  assert len(state["events"])==1 and state["events"][0]["callee"]=={"function":"terror"}and state["events"][0]["arguments"][-1]==lit("u64",5)
 else:state=None
 return {"input_self_guard_cases":entry_cases,"rank_re_read_cases":rank_cases,"vector_calls":vector_rows,"rank_error":er,"epsilon_error":eps,"batch_state_error":state,
         "entry_origins_iterations":iterations,"whole_prefix_unchanged":True,
         "scope":"Input admission reads are bounded by the independent valid_f32 proof. Subsequent rank reads and private-tail parameters remain arbitrary u64 in equivalence; no equality of separate memory reads is assumed."}
def body_proof(I,before,after,helper,signatures):
 H=I.parse_whole(helper);assert H["name"]==NORM_HELPER and H["entry"]=="normalize"and H["order"]==list(HF)
 assert H["effects"]==["read","write","trap"]and H["returns"]==["u64"]and set(H["reachable"])==set(HF)
 for bn,words in ACTUAL_HF.items():assert H["blocks"][bn]["params"]==[(bn+"_"+f,"mutbuf"if f=="s"else"u64")for f in words.split()]
 typed={"helper":typed_complete(H,signatures)};records={};covered=set();total=0
 for idx,name in enumerate(NORM_NAMES):
  B,A=I.parse_whole(before[name]),I.parse_whole(after[name]);mp=CUTS[name];cut=next(iter(mp));marker="v204"if idx==0 else"v341"
  pos=B["order"].index(cut);assert B["header"]==A["header"]and A["order"]==B["order"][:pos+1]and B["order"][pos:]==list(mp)
  for bn in B["order"][:pos]:assert B["blocks"][bn]["raw"]==A["blocks"][bn]["raw"]
  typed[name]={"before":typed_complete(B,signatures),"after":typed_complete(A,signatures)}
  oldcut=B["blocks"][cut];newcut=A["blocks"][cut];assert oldcut["params"]==newcut["params"]
  ix=[i for i,o in enumerate(oldcut["ops"])if o["dst"]==marker];assert len(ix)==1;k=ix[0]
  assert oldcut["ops"][k]["attrs"]=={"function":"constant_tensor"}
  assert len(newcut["ops"])==k+2 and newcut["ops"][:k]==oldcut["ops"][:k]
  modeop,call=newcut["ops"][k:];assert modeop["op"]=="const"and modeop["attrs"]=={"value":idx}and not modeop["args"]
  args=["v187","v200","v203","v191","v189","v190","v193"]if idx==0 else["v327","v340","v338","v333","v331","v332","v335"]
  assert call["op"]=="call"and call["attrs"]=={"function":NORM_HELPER}and call["args"]==args+[modeop["dst"]]
  assert newcut["term"]=={"kind":"ret","values":[call["dst"]]}
  prefix=B["header"]+"\n"+"".join(B["blocks"][b]["raw"]for b in B["order"][:pos])+oldcut["raw"].split(oldcut["ops"][k]["line"],1)[0]
  suffix=oldcut["raw"][len(oldcut["raw"].split(oldcut["ops"][k]["line"],1)[0]):]+"".join(B["blocks"][b]["raw"]for b in B["order"][pos+1:])
  nsuffix="\n".join(o["line"]for o in newcut["ops"][k:])+"\n  ret("+call["dst"]+")\n"
  assert prefix+suffix+"end\n"==before[name]and prefix+nsuffix+"end\n"==after[name]
  tail=copy.deepcopy(B);tail["blocks"][cut]["ops"]=tail["blocks"][cut]["ops"][k:]
  additions=[("v196","u64"),("v200","u64"),("v203","u64")]if idx==0 else[("v338","u64"),("v340","u64")]
  tail["blocks"][cut]["params"]+=additions
  if idx==0:assert [o for o in oldcut["ops"][:k]if o["dst"]=="v196"]==[dict(dst="v196",type="u64",op="const",args=[],attrs={"value":1},rawattrs='{"value":1}',line='  v196:u64 = const() {"value":1}')]
  md=("independent_arbitrary_normalization_mode","zero"if idx==0 else"all_nonzero")
  domains={md:((0,0),)if idx==0 else((1,U64MAX),)}
  inverse_mapping={hn:bn for bn,(hn,words)in mp.items()};rows={}
  def observables(hn):
   return [f for f in HF[hn].split()if f!="mode"and not(idx==0 and hn!="normalize"and f=="rank")]
  def normal_boundary(z,isold):
   out=copy.deepcopy(z["boundary"])
   for ed in out.get("edges",[]):
    dest=mp[ed["to"]][0]if isold else ed["to"]
    words=mp[ed["to"]][1].split()if isold else HF[dest].split()
    assert len(words)==len(ed["values"]);values=dict(zip(words,ed["values"]))
    if not isold and"mode"in values:assert values["mode"]==md
    ed["to"]=dest;ed["values"]=[(f,values[f])for f in observables(dest)]
   return out
  for bn,(hb,words)in mp.items():
   old=tail["blocks"][bn];assert [t for n,t in old["params"]]==["mutbuf"if f=="s"else"u64"for f in words.split()]
   env=params(old,name+"_"+bn)
   if idx==0 and bn==cut:env["v196"]=lit("u64",1)
   sem=dict(zip(words.split(),[env[n]for n,t in old["params"]]))
   henv={n:md if f=="mode"else sem[f]if f in sem else("unobserved_arbitrary_parameter",name,hb,f,t)for(n,t),f in zip(H["blocks"][hb]["params"],HF[hb].split())}
   a=trace_region(tail,bn,env,set(mp));z=trace_region(H,hb,henv,set(inverse_mapping),domains)
   assert a["events"]==z["events"],(name,bn,"all opaque calls, attributes and arguments")
   assert normal_boundary(a,True)==normal_boundary(z,False),(name,bn,"full branch and successor relation")
   covered.update(t["block"]for t in z["trace"]);total+=1
   if bn==cut:
    assert [env[n]for n in args]==[sem[f]for f in HF["normalize"].split()if f!="mode"]
   rows[bn]={"old_trace":a,"helper_trace":z,"equal_boundary":normal_boundary(a,True),"all_original_and_hidden_parameters_arbitrary":True}
  records[name]={"mode_domain":domains[md],"cutpoints":rows,"prefix":norm_prefix(I,B,A,cut),"literal_wrapper_mode":idx,"whole_prefix":prefix,"whole_original_suffix":suffix,"whole_new_suffix":nsuffix,
                 "whole_before":before[name],"whole_after":after[name],"whole_inverse_verified":True}
 assert total==10 and covered==set(H["blocks"])
 expected={"normalize":["constant_tensor","binary","unary","binary"],"weight_view":["channel_view"],"multiply":["binary"],"bias_view":["channel_view"],"add":["binary"],"layout":["normalization_output_layout"]}
 for bn,b in H["blocks"].items():
  assert [o["attrs"]["function"]for o in b["ops"]if o["op"]=="call"]==expected.get(bn,[])
  assert all(o["op"]in("const","compare.eq","compare.ne","call")for o in b["ops"])
 return {"status":"PASS_INDEPENDENT_ALL_U64_NORMALIZATION_TAIL_BISIMULATION","typed":typed,"functions":records,"whole_helper":helper,"cutpoints":10,"helper_blocks":11,"helper_blocks_covered":sorted(covered),
         "proof":"Every original suffix block is related at arbitrary typed inputs to its helper cutpoint. Every ordered opaque result is fresh and unrestricted, including zero. Identical event sequences and symbolic branch/return relations preserve finite, trapped, and continuing behaviors. The sole mode fact is zero versus the entire nonzero u64 interval; no concrete nonzero value is sampled.",
         "no_FP_reassociation_geometry_or_native_evaluation":True}

def vector_proof(I,body,signatures):
 P=I.parse_whole(body);typed=typed_complete(P,signatures)
 assert P["name"]=="vector_shape"and P["entry"]=="b0"and P["order"]==["b0","b1","b2","b3","b5","b6"]
 assert P["params"]==[("v0","mutbuf"),("v1","u64"),("v2","u64")]and P["returns"]==["u64"]and P["effects"]==["read","write","trap"]
 all_calls=[o["attrs"]["function"]for bn in P["order"]for o in P["blocks"][bn]["ops"]if o["op"]=="call"]
 assert all_calls==["valid_f32","dptr","r43_local_getw_scan3920v1_19","r43_local_getw_scan3920v1_19","terror"]
 rows=[]
 for valid_zero,rank_one,equal_length in itertools.product((False,True),repeat=3):
  env=params(P["blocks"]["b0"],"vector_entry");state,node,want=[env[n]for n,t in P["params"]];events=[];traces=[];at="b0";seen=set()
  rank_value=None;length_value=None;descriptor=None;domains={}
  while True:
   assert at not in seen;seen.add(at);block=P["blocks"][at];steps=[]
   for o in block["ops"]:
    aa=[env[n]for n in o["args"]]
    if o["op"]=="call":
     fn=o["attrs"]["function"];v=("independent_vector_opaque_result",len(events),o["type"])
     events.append({"callee":fn,"attributes":o["rawattrs"],"arguments":aa,"arbitrary_result":v})
     if fn=="valid_f32":
      assert len(events)==1 and aa==[state,node];domains[v]=((0,0),)if valid_zero else((1,U64MAX),)
     elif fn=="dptr":assert aa==[state,node];descriptor=v
     elif fn=="r43_local_getw_scan3920v1_19":
      if rank_value is None:
       assert aa==[state,descriptor];rank_value=v
       domains[v]=((1,1),)if rank_one else((0,0),(2,U64MAX))
      else:
       expected=("independent_pure_expression","u64","int.add.wrap",(descriptor,lit("u64",96)))
       assert length_value is None and aa==[state,expected];length_value=v
     elif fn=="terror":
      assert aa==[state,lit("u64",2)];v=lit("u64",0)
     else:raise AssertionError(fn)
    elif o["op"]in("compare.eq","compare.ne")and length_value is not None and aa==[length_value,want]:
     assert o["op"]=="compare.ne";v=lit("bool",not equal_length)
    else:v=pure(o,aa,domains)
    env[o["dst"]]=v;steps.append({"line":o["line"],"arguments":aa,"result":v})
   traces.append({"block":at,"whole":block["raw"],"steps":steps})
   term=block["term"]
   if term["kind"]=="ret":
    result=[env[n]for n in term["values"]];break
   if term["kind"]=="jump":edge=term["edges"][0]
   else:
    cond=env[term["condition"]];assert islit(cond)and cond[1]=="bool";edge=term["edges"][0 if cond[2]else 1]
   dest,vs=edge;args=[env[n]for n in vs];env={n:v for(n,t),v in zip(P["blocks"][dest]["params"],args)};at=dest
  accepted=not valid_zero and rank_one and equal_length
  assert result==[lit("u64",1 if accepted else 0)]
  expected=["valid_f32"]+([]if valid_zero else["dptr","r43_local_getw_scan3920v1_19"]+(["terror"]if not rank_one else["r43_local_getw_scan3920v1_19"]+([]if equal_length else["terror"])))
  assert [e["callee"]for e in events]==expected
  rows.append({"valid_return_domain":((0,0),)if valid_zero else((1,U64MAX),),"rank_domain":((1,1),)if rank_one else((0,0),(2,U64MAX)),
               "length_relation":"equal_to_arbitrary_requested"if equal_length else"not_equal_to_arbitrary_requested","events":events,"trace":traces,"returned":result,
               "terror_zero_uses_full_independent_guard_proof":True})
 return {"status":"PASS_INDEPENDENT_VECTOR_SHAPE_EIGHT_ALL_U64_PARTITIONS","whole_body":body,"typed":typed,"cases":rows,
         "no_concrete_nonzero_rank_length_or_node_samples":True,"separate_rank_and_length_opaque_return_tokens_preserved":True}
def verify(I,before,after,helper,bodies,signatures):
 assert set(before)==set(after)==set(NORM_NAMES)
 return {"body":body_proof(I,before,after,helper,signatures),"guards":guard_proof(I,bodies,signatures),
         "vector":vector_proof(I,bodies["vector_shape"],signatures)}
