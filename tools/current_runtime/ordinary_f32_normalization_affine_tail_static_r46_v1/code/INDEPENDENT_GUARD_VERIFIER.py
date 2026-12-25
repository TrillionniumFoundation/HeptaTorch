import itertools
def zero_of(I,value,properties):
 if I.is_constant(value):assert value[1]=="u64";return value[2]==0
 assert value in properties and "zero"in properties[value],value
 return properties[value]["zero"]
def run_partition(I,p,choices,terror_returns_zero):
 env={n:("entry",p["name"],i,t)for i,(n,t)in enumerate(p["params"])}
 properties={};events=[];trace=[];at=p["entry"];seen=set()
 while True:
  assert at not in seen;seen.add(at);b=p["blocks"][at];steps=[]
  for o in b["ops"]:
   aa=[env[n]for n in o["args"]];op=o["op"]
   if op=="call":
    name=o["attrs"]["function"];value=("opaque_call_return",name,len(events),o["type"])
    if name=="terror"and terror_returns_zero:value=I.constant("u64",0)
    elif name in choices:properties[value]=dict(choices[name])
    events.append(dict(whole=o["line"],callee=name,arguments=aa,value=value,partition=properties.get(value)))
   elif op in("compare.eq","compare.ne")and any(I.is_constant(x)and x==I.constant("u64",0)for x in aa):
    token=aa[1]if aa[0]==I.constant("u64",0)else aa[0]
    if token in properties and "zero"in properties[token]:
     z=properties[token]["zero"];value=I.constant("bool",z if op=="compare.eq"else not z)
    else:value=I.pure_expression(op,o["type"],aa,o["attrs"])
   elif op=="compare.gt"and aa[1]==I.constant("u64",4)and aa[0]in properties:
    assert "gt4"in properties[aa[0]];value=I.constant("bool",properties[aa[0]]["gt4"])
   else:value=I.pure_expression(op,o["type"],aa,o["attrs"])
   env[o["dst"]]=value;steps.append(dict(whole=o["line"],arguments=aa,result=value))
  trace.append(dict(block=at,whole=b["raw"],operations=steps))
  term=b["term"]
  if term["kind"]=="ret":
   values=[env[n]for n in term["values"]];assert len(values)==1
   return dict(partitions=choices,ordered_calls=events,trace=trace,returned=values[0],return_is_zero=zero_of(I,values[0],properties))
  if term["kind"]=="jump":dest,args=term["edges"][0]
  else:
   cond=env[term["condition"]];assert I.is_constant(cond)and cond[1]=="bool",(p["name"],at,cond)
   dest,args=term["edges"][0 if cond[2]else 1]
  values=[env[n]for n in args];env={n:v for(n,t),v in zip(p["blocks"][dest]["params"],values)};at=dest
def accessor(I,bodies):
 names=("f64selection_state_word_v1","r43_local_getw_alpha_f64_partition_r39_v1","r43_local_getw_scan3920v1_19")
 raw=[bodies[n]for n in names]
 for n,t in zip(names,raw):assert t.replace("fn "+n+"(","fn common_raw_word(",1)==raw[0].replace("fn "+names[0]+"(","fn common_raw_word(",1)
 p=I.parse_whole(raw[0]);assert p["order"]==["b0","b1","b2","b3"]
 b0=p["blocks"]["b0"];b1=p["blocks"]["b1"];b2=p["blocks"]["b2"];b3=p["blocks"]["b3"]
 assert [(o["op"],o["args"],o["attrs"])for o in b0["ops"]]==[("call",["v0","v1"],{"function":"object_address"}),("const",[],{"value":0})]
 assert b0["term"]==dict(kind="jump",edges=[("b1",["v0","v2","v3","v3"])])
 assert [(o["op"],o["args"],o["attrs"])for o in b1["ops"]]==[("const",[],{"value":8}),("compare.lt",["v7","v8"],{})]
 assert b1["term"]==dict(kind="branch",condition="v9",edges=[("b2",["v4","v5","v6","v7"]),("b3",["v4","v6"])])
 assert [(o["type"],o["op"],o["args"],o["attrs"])for o in b2["ops"]]==[
  ("u64","int.add.wrap",["v11","v13"],{}),("usize","int.cast",["v18"],{"mode":"wrap"}),
  ("u8","buffer.load",["v10","v19"],{}),("u64","int.cast",["v20"],{"mode":"wrap"}),
  ("u64","const",[],{"value":8}),("u64","int.mul.wrap",["v13","v22"],{}),
  ("u64","int.shl.checked",["v21","v23"],{}),("u64","bit.or",["v12","v24"],{}),
  ("u64","const",[],{"value":1}),("u64","int.add.wrap",["v13","v26"],{})]
 assert b2["term"]==dict(kind="jump",edges=[("b1",["v10","v11","v25","v27"])])
 assert not b3["ops"]and b3["term"]==dict(kind="ret",values=["v16"])
 return dict(whole_bodies={n:bodies[n]for n in names},alpha_equal_only_declaration_name=True,
  entry_object_address_call_unchanged=True,byte_read_offsets=list(range(8)),little_endian_shift_amounts=[8*i for i in range(8)],
  all_checked_shifts_less_than64=True,contract="The whole loop starts at index 0 and increments by 1 while index < 8. It loads exactly eight bytes at object_address(s,p)+index, casts each u8 to u64, and ORs the word with byte << (8*index). All caller words and all byte values remain arbitrary.",no_memory_observation_or_native_execution=True)
def verify(I,V,bodies,signatures):
 needed={"valid","valid_f32","terror","tensor_dtype","rankn_previous_valid","dptr","f64selection_state_word_v1","r43_local_getw_alpha_f64_partition_r39_v1","r43_local_getw_scan3920v1_19"}
 assert needed<=set(bodies)
 parsed={n:I.parse_whole(bodies[n])for n in needed}
 typed={n:V.types_verify(parsed[n],signatures)for n in("valid","valid_f32","terror","tensor_dtype","rankn_previous_valid")}
 errors=[run_partition(I,parsed["terror"],{"f64selection_low_state_word_r43_v1":{"zero":z}},False)for z in(False,True)]
 assert all(r["returned"]==I.constant("u64",0)for r in errors)
 assert [[x["callee"]for x in r["ordered_calls"]]for r in errors]==[["f64selection_low_state_word_r43_v1"],["f64selection_low_state_word_r43_v1","putw"]]
 valid=[]
 for prior_zero,rank_gt4,geometry_zero in itertools.product((False,True),repeat=3):
  choices={"rankn_previous_valid":{"zero":prior_zero},"f64selection_state_word_v1":{"gt4":rank_gt4},"resize_inplace_geometry_admit_v1":{"zero":geometry_zero}}
  r=run_partition(I,parsed["valid"],choices,True)
  assert r["return_is_zero"]==(prior_zero or rank_gt4 or geometry_zero)
  names=[x["callee"]for x in r["ordered_calls"]]
  assert names==["rankn_previous_valid"]+([]if prior_zero else["dptr","f64selection_state_word_v1"]+(["terror"]if rank_gt4 else["resize_inplace_geometry_admit_v1"]))
  if not prior_zero:
   dp=r["ordered_calls"][1];rk=r["ordered_calls"][2]
   assert dp["arguments"]==[("entry","valid",0,"mutbuf"),("entry","valid",1,"u64")]
   assert rk["arguments"]==[dp["arguments"][0],dp["value"]]
  if not r["return_is_zero"]:assert not rank_gt4 and not prior_zero and not geometry_zero
  valid.append(r)
 f32=[]
 for valid_zero,dtype_zero in itertools.product((False,True),repeat=2):
  r=run_partition(I,parsed["valid_f32"],{"valid":{"zero":valid_zero},"tensor_dtype":{"zero":dtype_zero}},True)
  assert r["return_is_zero"]==(valid_zero or not dtype_zero)
  assert r["returned"]==I.constant("u64",0 if r["return_is_zero"]else 1)
  assert [x["callee"]for x in r["ordered_calls"]]==["valid"]+([]if valid_zero else["tensor_dtype"]+([]if dtype_zero else["terror"]))
  if not valid_zero:
   assert r["ordered_calls"][0]["arguments"]==r["ordered_calls"][1]["arguments"]==[("entry","valid_f32",0,"mutbuf"),("entry","valid_f32",1,"u64")]
  f32.append(r)
 dt=parsed["tensor_dtype"];assert dt["order"]==["b0"]
 ds=dt["blocks"]["b0"]["ops"]
 assert [(o["op"],o["args"],o["attrs"])for o in ds]==[
  ("call",["v0","v1"],{"function":"dptr"}),("const",[],{"value":576}),
  ("int.add.wrap",["v2","v3"],{}),("call",["v0","v4"],{"function":"r43_local_getw_alpha_f64_partition_r39_v1"})]
 assert dt["blocks"]["b0"]["term"]==dict(kind="ret",values=["v5"])
 raw=accessor(I,bodies)
 return dict(status="PASS_EXACT_SELF_F32_RANK0_TO4_GUARD_CLOSURE",whole_guards={n:bodies[n]for n in sorted(needed)},
  types=typed,terror_all_status_zero_nonzero_cases=errors,valid_full_eight_return_partitions=valid,
  valid_f32_full_four_return_partitions=f32,raw_unsigned_word_accessors=raw,
  dtype_descriptor_byte_offset=576,rank_descriptor_byte_offset=0,
  conclusion="A nonzero valid_f32 return requires the same node to pass valid, whose only possible nonzero-return route has rank <= 4, and its dtype word at offset 576 to equal 0. Both LayerNorm and BatchNorm wrappers test their actual input by this F32 guard before the unchanged prefix and private affine suffix. Every required or present affine vector uses the unchanged vector_shape routine, whose own input F32/rank-one and exact-length checks are separately proved. The original scalar epsilon and BatchNorm state checks remain in full unchanged prefixes. All rejected routes and possible opaque traps retain the original whole bodies.",
  opaque_geometry_boundary="resize_inplace_geometry_admit_v1 remains unchanged and opaque. Its arbitrary return is classified only as zero or nonzero. No geometry implementation is expanded or executed.",
  no_nonzero_representative_or_dtype_name_inference=True,no_native_Torch_memory_witness_or_F64_behavior=True)
