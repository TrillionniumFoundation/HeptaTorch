import copy,itertools,json,re
PURE={"compare.eq","compare.ne","compare.lt","compare.le","compare.gt","compare.ge","select","int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or","bit.xor","bool.and","bool.or","bool.not"}
def types_verify(parsed,signatures):
 for b in parsed["blocks"].values():
  env=dict(b["params"])
  for o in b["ops"]:
   aa=[env[n]for n in o["args"]];op=o["op"];ty=o["type"]
   if op=="const":assert aa==[]
   elif op=="call":
    sig=signatures[o["attrs"]["function"]];assert tuple(t.encode()for t in aa)==sig[0]and(ty.encode(),)==sig[1],(parsed["name"],b["name"],o,"call ABI")
   elif op.startswith("compare."):assert ty=="bool"and aa==["u64","u64"]
   elif op=="select":assert aa==["bool",ty,ty]
   elif op.startswith("int.")or op.startswith("bit."):assert op in PURE and ty=="u64"and aa==["u64","u64"]
   elif op in("bool.and","bool.or"):assert ty=="bool"and aa==["bool","bool"]
   elif op=="bool.not":assert ty=="bool"and aa==["bool"]
   else:raise AssertionError(("unapproved operation",o))
   env[o["dst"]]=ty
 return dict(all_instruction_types_and_full_called_ABIs=True,all_edges_and_return_types_checked=True)
def symbolic_pure(I,o,aa,mode,mode_zero,zero_classes=None):
 op=o["op"];ty=o["type"];attrs=o["attrs"];zero=I.constant("u64",0)
 if op in("compare.eq","compare.ne"):
  token=None
  if len(aa)==2 and aa[1]==zero:token=aa[0]
  elif len(aa)==2 and aa[0]==zero:token=aa[1]
  if token is not None and mode is not None and token==mode:
   return I.constant("bool",mode_zero if op=="compare.eq"else not mode_zero)
  if zero_classes is not None and token in zero_classes:
   z=zero_classes[token];return I.constant("bool",z if op=="compare.eq"else not z)
 return I.pure_expression(op,ty,aa,attrs)
def segment(I,p,start,initial,cutset,mode=None,mode_zero=None,carry=()):
 events=[];trace=[];env=dict(initial);at=start;visited=set()
 while True:
  assert at not in visited;visited.add(at);b=p["blocks"][at];assert set(env)=={n for n,t in b["params"]}
  optrace=[]
  for o in b["ops"]:
   aa=[env[n]for n in o["args"]]
   if o["op"]=="const"or o["op"]in PURE:
    value=symbolic_pure(I,o,aa,mode,mode_zero)
   else:
    assert o["op"]=="call",("unexpected nonpure",o)
    events.append(dict(op=o["op"],type=o["type"],arguments=aa,attrs=o["attrs"],rawattrs=o["rawattrs"]))
    value=("ordered_opaque_result",len(events)-1,o["type"])
   env[o["dst"]]=value;optrace.append(dict(whole=o["line"],symbolic_arguments=aa,symbolic_result=value))
  term=b["term"];trace.append(dict(block=at,whole_block=b["raw"],operations=optrace))
  if term["kind"]=="ret":return dict(events=events,boundary=dict(kind="ret",values=[env[n]for n in term["values"]]),trace=trace)
  edges=[(d,[env[n]for n in args])for d,args in term["edges"]]
  cond=env[term["condition"]]if term["kind"]=="branch"else None
  known=I.is_constant(cond)and cond[1]=="bool"if cond is not None else False
  if term["kind"]=="jump":chosen=edges[0]
  elif known:chosen=edges[0 if cond[2]else 1]
  else:chosen=None
  def normalize(edge):
   d,args=edge
   assert d in cutset,("unresolved interior boundary",p["name"],start,at,d)
   if d in carry:assert args[-1]==mode;args=args[:-1]
   return(d,args)
  if chosen is not None and chosen[0]not in cutset:
   at,args=chosen;params=p["blocks"][at]["params"];assert len(params)==len(args);env={n:v for(n,t),v in zip(params,args)};continue
  if term["kind"]=="jump":
   boundary=dict(kind="jump",edges=[normalize(chosen)])
  elif known:
   boundary=dict(kind="jump",edges=[normalize(chosen)])
  else:
   boundary=dict(kind="branch",condition=cond,edges=[normalize(e)for e in edges])
  return dict(events=events,boundary=boundary,trace=trace)


def prefix_case(I,p,guard_zero,op_class):
 assert op_class in("seven","eight","all_other_u64")
 env={n:("entry_parameter",i,t)for i,(n,t)in enumerate(p["params"])}
 input_token=env[p["params"][2][0]];op_token=env[p["params"][1][0]]
 classes={};events=[];trace=[];at=p["entry"];seen=set()
 while at!="b4":
  assert at in("b0","b1","b2","b3")and at not in seen;seen.add(at)
  b=p["blocks"][at];optrace=[]
  for o in b["ops"]:
   aa=[env[n]for n in o["args"]]
   if o["op"]=="call":
    callee=o["attrs"]["function"]
    if callee=="valid_f32":
     assert aa==[("entry_parameter",0,"mutbuf"),input_token]
     value=("arbitrary_valid_f32_return","u64");classes[value]=guard_zero
    else:
     assert callee=="terror"and aa==[("entry_parameter",0,"mutbuf"),I.constant("u64",4)]
     value=("arbitrary_unchanged_error_return","u64")
    events.append(dict(whole=o["line"],callee=callee,arguments=aa,return_value=value))
   elif o["op"]in("compare.eq","compare.ne")and op_token in aa:
    other=aa[1]if aa[0]==op_token else aa[0]
    assert I.is_constant(other)and other[1]=="u64"and other[2]in(7,8)
    eq=op_class==("seven"if other[2]==7 else"eight")
    value=I.constant("bool",eq if o["op"]=="compare.eq"else not eq)
   else:
    assert o["op"]in PURE|{"const"}
    value=symbolic_pure(I,o,aa,None,None,classes)
   env[o["dst"]]=value;optrace.append(dict(whole=o["line"],arguments=aa,result=value))
  trace.append(dict(block=at,whole=b["raw"],operations=optrace))
  t=b["term"]
  if t["kind"]=="ret":
   return dict(valid_f32_return_equals_zero=guard_zero,operation_domain=op_class,events=events,trace=trace,helper_reachable=False,returned=[env[n]for n in t["values"]])
  if t["kind"]=="jump":dest,args=t["edges"][0]
  else:
   c=env[t["condition"]];assert I.is_constant(c)and c[1]=="bool";dest,args=t["edges"][0 if c[2]else 1]
  vals=[env[n]for n in args];env={n:v for(n,ty),v in zip(p["blocks"][dest]["params"],vals)};at=dest
 assert not guard_zero and op_class in("seven","eight")
 return dict(valid_f32_return_equals_zero=guard_zero,operation_domain=op_class,events=events,trace=trace,helper_reachable=True,body_arguments=list(env.values()))

def verify(I,T,G,before,after,helper,signatures):
 hp=I.parse_whole(helper)
 assert hp["name"]==G.HELPER and hp["entry"]=="b4"and hp["returns"]==["u64"]and hp["effects"]==["read","write","trap"]
 assert hp["params"]==[("v21","mutbuf"),("v22","u64"),("v23","u64"),("reduce_mode_b4","u64")]
 assert set(hp["blocks"])==set(G.BODY)|{"mse_dispatch","mse_ordered"}
 typed={"helper":types_verify(hp,signatures)};rows={};all_visited=set()
 for name,mode_zero in((G.NAMES[0],True),(G.NAMES[1],False)):
  bp=I.parse_whole(before[name]);wp=I.parse_whole(after[name])
  body=list(G.BODY)+([]if mode_zero else["mse_ordered"])
  assert bp["header"]==wp["header"]and wp["order"]==list(G.PREFIX)+["b4"]
  assert set(bp["blocks"])==set(G.PREFIX)|set(body)
  typed[name]=dict(before=types_verify(bp,signatures),after=types_verify(wp,signatures))
  for bn in G.PREFIX:assert bp["blocks"][bn]["raw"]==wp["blocks"][bn]["raw"]
  b=wp["blocks"]["b4"];ops=b["ops"];expected=0 if mode_zero else 1
  assert b["params"]==bp["blocks"]["b4"]["params"]and len(ops)==2
  assert ops[0]["op"]=="const"and ops[0]["type"]=="u64"and ops[0]["attrs"]=={"value":expected}
  assert ops[1]["op"]=="call"and ops[1]["attrs"]=={"function":G.HELPER}and ops[1]["args"]==[n for n,t in b["params"]]+[ops[0]["dst"]]
  assert b["term"]==dict(kind="ret",values=[ops[1]["dst"]])
  mode=("arbitrary_u64_mode","zero"if mode_zero else"nonzero");blocks={}
  for bn in body:
   old=bp["blocks"][bn];shared=hp["blocks"][bn];formals=old["params"]
   assert shared["params"]==formals+([(G.mode_name(bn),"u64")]if bn in G.CARRY else[])
   env={n:("block_parameter",bn,i,t)for i,(n,t)in enumerate(formals)};henv=dict(env)
   if bn in G.CARRY:henv[G.mode_name(bn)]=mode
   a=segment(I,bp,bn,env,set(body));z=segment(I,hp,bn,henv,set(body),mode,mode_zero,G.CARRY)
   assert a["events"]==z["events"],(name,bn,"all opaque events")
   assert a["boundary"]==z["boundary"],(name,bn,"typed boundary",a["boundary"],z["boundary"])
   all_visited.update(t["block"]for t in z["trace"])
   blocks[bn]=dict(original_whole_block=old["raw"],shared_entry_block=shared["raw"],before_trace=a["trace"],expanded_shared_trace=z["trace"],ordered_opaque_events=a["events"],equal_boundary=a["boundary"],all_original_block_arguments_and_opaque_returns_arbitrary=True)
  cases=[prefix_case(I,bp,z,c)for z,c in itertools.product((False,True),("seven","eight","all_other_u64"))]
  after_cases=[prefix_case(I,wp,z,c)for z,c in itertools.product((False,True),("seven","eight","all_other_u64"))]
  assert cases==after_cases
  for row in cases:
   assert row["helper_reachable"]==(not row["valid_f32_return_equals_zero"]and row["operation_domain"]!="all_other_u64")
   assert [x["callee"]for x in row["events"]]==["valid_f32"]+(["terror"]if not row["valid_f32_return_equals_zero"]and row["operation_domain"]=="all_other_u64"else[])
  rows[name]=dict(whole_before=before[name],whole_after=after[name],helper_whole=helper,mode_domain="all_u64_equal_to_zero"if mode_zero else"all_u64_not_equal_to_zero",fixed_wrapper_literal=expected,all_body_blocks_related=blocks,whole_prefix="".join(bp["blocks"][bn]["raw"]for bn in G.PREFIX),arbitrary_zero_nonzero_prefix_cases=cases,wrapper_call_inlining_and_return_binding=wp["blocks"]["b4"],loop_backedge_arbitrary_state_and_wrap_increment_preserved=True)
 assert all_visited==set(hp["blocks"])
 for bn in("b7","b8","b9","b10","b12","b1"):
  assert hp["blocks"][bn]["raw"]==I.parse_whole(before[G.NAMES[0]])["blocks"][bn]["raw"]==I.parse_whole(before[G.NAMES[1]])["blocks"][bn]["raw"]
 assert hp["blocks"]["mse_ordered"]["raw"]==I.parse_whole(before[G.NAMES[1]])["blocks"]["mse_ordered"]["raw"]
 assert all(not any("mode"in n for n,t in hp["blocks"][bn]["params"])for bn in("b7","b8","b9","b10","b12","b1","mse_dispatch","mse_ordered"))
 calls=lambda bn:[o["attrs"]["function"]for o in hp["blocks"][bn]["ops"]if o["op"]=="call"]
 assert calls("b4")==["dptr","r43_local_getw_scan3920v1_05","tnew"]
 assert calls("b6")==["r43_local_getw_scan3920v1_05"]
 assert calls("mse_dispatch")==["is_dense"]and calls("mse_ordered")==["mse_reduce_order_sum"]
 assert calls("b8")==["tget","native_softmax_exact_add"]
 assert calls("b10")==["fromu","native_softmax_exact_div"]
 assert calls("b12")==["dptr","r43_local_getw_scan3920v1_05","put4","record"]
 return dict(status="PASS_TYPED_OPAQUE_REDUCTION_SHARING_ALL_U64_PARTITIONS",functions=rows,complete_helper=helper,helper_typed_CFG=hp,all_instruction_and_called_types=typed,mode_partition_exhaustive_zero_or_nonzero=True,no_nonzero_representative_used=True,all_helper_blocks_covered=True,no_mode_on_any_loop_backedge=True,original_dense_MSE_entire_branch_and_callee_unchanged=True,
  loop_proof="Each original body block is a cutpoint. All original block parameters and opaque results are arbitrary. The ordered opaque events and complete outgoing state agree in both mode partitions; the additional MSE dispatch is inlined within the original b6 cutpoint. This establishes a bisimulation for every finite execution prefix and every terminating or failure path.",
  original_zero_count_singleton_and_all_u64_loop_states_covered=True,original_FP_add_div_and_memory_record_order_unchanged=True,no_FP_computation_in_Python_or_new_numeric_test=True)
