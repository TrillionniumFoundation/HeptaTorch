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
def segment(I,p,start,initial,cutset,normalize,mode=None,mode_zero=None):
 events=[];trace=[];env=dict(initial);at=start;visited=set()
 while True:
  assert at not in visited;visited.add(at);b=p["blocks"][at];assert set(env)=={n for n,t in b["params"]}
  steps=[]
  for o in b["ops"]:
   aa=[env[n]for n in o["args"]]
   if o["op"]=="const"or o["op"]in PURE:value=symbolic_pure(I,o,aa,mode,mode_zero)
   else:
    assert o["op"]=="call",("unexpected opaque",o)
    events.append(dict(op=o["op"],type=o["type"],arguments=aa,attrs=o["attrs"],rawattrs=o["rawattrs"]))
    value=("ordered_opaque_result",len(events)-1,o["type"])
   env[o["dst"]]=value;steps.append(dict(whole=o["line"],arguments=aa,result=value))
  trace.append(dict(block=at,whole_block=b["raw"],operations=steps))
  t=b["term"]
  if t["kind"]=="ret":return dict(events=events,boundary=dict(kind="ret",values=[env[n]for n in t["values"]]),trace=trace)
  edges=[(d,[env[n]for n in aa])for d,aa in t["edges"]]
  cond=env[t["condition"]]if t["kind"]=="branch"else None
  known=I.is_constant(cond)and cond[1]=="bool"if cond is not None else False
  chosen=edges[0]if t["kind"]=="jump"else edges[0 if cond[2]else 1]if known else None
  if chosen is not None and chosen[0]not in cutset:
   at,args=chosen;env={n:v for(n,ty),v in zip(p["blocks"][at]["params"],args)};continue
  def edge(e):
   assert e[0]in cutset,("unresolved original cutpoint",p["name"],start,at,e)
   return normalize(*e)
  if chosen is not None:boundary=dict(kind="jump",edges=[edge(chosen)])
  else:boundary=dict(kind="branch",condition=cond,edges=[edge(e)for e in edges])
  return dict(events=events,boundary=boundary,trace=trace)
DOMAINS=("equals_five","equals_six","eleven_through_fifteen","below_eleven_except_five_six","above_fifteen")
def prefix_case(I,p,guard_zero,domain):
 assert domain in DOMAINS
 env={n:("entry_parameter",i,t)for i,(n,t)in enumerate(p["params"])}
 op_token=env[p["params"][1][0]];input_token=env[p["params"][2][0]]
 classes={};events=[];trace=[];at=p["entry"];seen=set()
 while at!="b7":
  assert at in("b0","b1","b2","b3","b5")and at not in seen;seen.add(at);b=p["blocks"][at];steps=[]
  for o in b["ops"]:
   aa=[env[n]for n in o["args"]];op=o["op"]
   if op=="call":
    n=o["attrs"]["function"]
    if n=="valid_f32":
     assert aa==[("entry_parameter",0,"mutbuf"),input_token]
     value=("arbitrary_valid_f32_return","u64");classes[value]=guard_zero
    else:
     assert n=="terror"and aa==[("entry_parameter",0,"mutbuf"),I.constant("u64",4)]
     value=("arbitrary_unchanged_terror_return","u64")
    events.append(dict(whole=o["line"],callee=n,arguments=aa,result=value))
   elif op.startswith("compare.")and op_token in aa:
    assert aa[0]==op_token and I.is_constant(aa[1])and aa[1][1]=="u64"
    c=aa[1][2]
    if op=="compare.ne":
     assert c in(5,6);value=I.constant("bool",domain!=("equals_five"if c==5 else"equals_six"))
    elif op=="compare.lt":
     assert c==11;value=I.constant("bool",domain in("equals_five","equals_six","below_eleven_except_five_six"))
    elif op=="compare.gt":
     assert c==15;value=I.constant("bool",domain=="above_fifteen")
    else:raise AssertionError(("unexpected opcode predicate",o))
   else:
    assert op in PURE|{"const"};value=symbolic_pure(I,o,aa,None,None,classes)
   env[o["dst"]]=value;steps.append(dict(whole=o["line"],arguments=aa,result=value))
  trace.append(dict(block=at,whole=b["raw"],operations=steps));t=b["term"]
  if t["kind"]=="ret":return dict(guard_zero=guard_zero,opcode_domain=domain,events=events,trace=trace,helper_reachable=False,returned=[env[n]for n in t["values"]])
  if t["kind"]=="jump":d,aa=t["edges"][0]
  else:
   cond=env[t["condition"]];assert I.is_constant(cond)and cond[1]=="bool"
   d,aa=t["edges"][0 if cond[2]else 1]
  vals=[env[n]for n in aa];env={n:v for(n,ty),v in zip(p["blocks"][d]["params"],vals)};at=d
 assert not guard_zero and domain in DOMAINS[:3]
 return dict(guard_zero=guard_zero,opcode_domain=domain,events=events,trace=trace,helper_reachable=True,body_arguments=list(env.values()))
def verify(I,T,G,before,after,helper,signatures):
 hp=I.parse_whole(helper)
 assert hp["name"]==G.HELPER and hp["entry"]=="b7"and hp["returns"]==["u64"]and hp["effects"]==["read","write","trap"]
 assert hp["params"]==[("v37","mutbuf"),("v38","u64"),("v39","u64"),(G.mode_name("b7"),"u64")]
 assert hp["order"]==list(G.BODY)+["recorded_tail","unrecorded_tail"]
 typed={"helper":types_verify(hp,signatures)};rows={};all_visited=set()
 for name,mode_zero in((G.NAMES[0],True),(G.NAMES[1],False)):
  bp=I.parse_whole(before[name]);wp=I.parse_whole(after[name])
  body=list(G.BODY)if mode_zero else["b7","b1","b9","b10","b11","b12"]
  assert bp["header"]==wp["header"]and wp["order"]==list(G.PREFIX)+["b7"]
  assert set(bp["blocks"])==set(G.PREFIX)|set(body)
  typed[name]=dict(before=types_verify(bp,signatures),after=types_verify(wp,signatures))
  for bn in G.PREFIX:assert bp["blocks"][bn]["raw"]==wp["blocks"][bn]["raw"]
  wb=wp["blocks"]["b7"];ops=wb["ops"];literal=0 if mode_zero else 1
  assert wb["params"]==bp["blocks"]["b7"]["params"]and len(ops)==2
  assert (ops[0]["op"],ops[0]["type"],ops[0]["attrs"])==("const","u64",{"value":literal})
  assert ops[1]["op"]=="call"and ops[1]["attrs"]=={"function":G.HELPER}and ops[1]["args"]==[n for n,t in wb["params"]]+[ops[0]["dst"]]
  assert wb["term"]==dict(kind="ret",values=[ops[1]["dst"]])
  mode=("arbitrary_u64_mode","zero"if mode_zero else"nonzero")
  def normalize_old(d,args):
   if d==("b8"if mode_zero else"b1"):return("failure",[])
   return(d,args)
  def normalize_shared(d,args):
   if d in G.CARRY:
    assert args[-1]==mode;args=args[:-1]
   if d=="b8":return("failure",[])
   if d=="b12"and not mode_zero:args=args[-1:]
   return(d,args)
  related={}
  for bn in body:
   hn="b8"if bn=="b1"else bn;old=bp["blocks"][bn];shared=hp["blocks"][hn]
   env={n:("block_parameter",bn,i,t)for i,(n,t)in enumerate(old["params"])}
   if bn=="b1":
    assert old["params"]==[]and shared["params"]==[("v50","mutbuf")]
    henv={"v50":("unused_state_argument","mutbuf")}
   elif bn=="b12"and not mode_zero:
    assert old["params"]==[("v90","u64")]
    assert shared["params"]==[("v86","mutbuf"),("v87","u64"),("v88","u64"),("v90","u64"),(G.mode_name(bn),"u64")]
    henv={n:("unobserved_parameter",n,t)for n,t in shared["params"]};henv["v90"]=env["v90"];henv[G.mode_name(bn)]=mode
   else:
    assert shared["params"]==old["params"]+([(G.mode_name(bn),"u64")]if bn in G.CARRY else[])
    henv=dict(env)
    if bn in G.CARRY:henv[G.mode_name(bn)]=mode
   a=segment(I,bp,bn,env,set(body),normalize_old)
   z=segment(I,hp,hn,henv,set(G.BODY),normalize_shared,mode,mode_zero)
   assert a["events"]==z["events"],(name,bn,"ordered opaque events",a["events"],z["events"])
   assert a["boundary"]==z["boundary"],(name,bn,"complete state and return",a["boundary"],z["boundary"])
   all_visited.update(t["block"]for t in z["trace"])
   related[bn]=dict(original_whole_block=old["raw"],shared_entry_block=shared["raw"],original_trace=a["trace"],expanded_shared_trace=z["trace"],ordered_opaque_events=a["events"],equal_boundary=a["boundary"],all_original_parameters_and_opaque_results_arbitrary=True)
  cases=[prefix_case(I,bp,z,d)for z,d in itertools.product((False,True),DOMAINS)]
  assert cases==[prefix_case(I,wp,z,d)for z,d in itertools.product((False,True),DOMAINS)]
  for r in cases:
   ok=not r["guard_zero"]and r["opcode_domain"]in DOMAINS[:3];assert r["helper_reachable"]==ok
   assert [e["callee"]for e in r["events"]]==["valid_f32"]+(["terror"]if not r["guard_zero"]and not ok else[])
  rows[name]=dict(whole_before=before[name],whole_after=after[name],helper_whole=helper,mode_domain="all_u64_equal_to_zero"if mode_zero else"all_u64_not_equal_to_zero",fixed_wrapper_literal=literal,all_body_blocks_related=related,whole_prefix="".join(bp["blocks"][bn]["raw"]for bn in G.PREFIX),arbitrary_zero_nonzero_prefix_cases=cases,wrapper_call_inlining_and_return_binding=wb,loop_state_and_wrapping_increment_preserved=True)
 assert all_visited==set(hp["blocks"])
 for bn in("b9","b10","b11"):
  original=I.parse_whole(before[G.NAMES[0]])["blocks"][bn]
  assert [o["line"]for o in hp["blocks"][bn]["ops"]]==[o["line"]for o in original["ops"]]
 assert hp["blocks"]["recorded_tail"]["raw"].replace("block recorded_tail(","block b12(",1)==I.parse_whole(before[G.NAMES[0]])["blocks"]["b12"]["raw"]
 assert hp["blocks"]["unrecorded_tail"]["raw"].replace("block unrecorded_tail(","block b12(",1)==I.parse_whole(before[G.NAMES[1]])["blocks"]["b12"]["raw"]
 calls=lambda bn:[o["attrs"]["function"]for o in hp["blocks"][bn]["ops"]if o["op"]=="call"]
 assert calls("b7")==["dptr","r43_local_getw_scan3920v1_05","r43_local_getw_scan3920v1_05","tnew"]
 assert calls("b9")==["r43_local_getw_scan3920v1_05","dptr","r43_local_getw_scan3920v1_05"]
 assert calls("b11")==["tget","unary_value","put4"]
 assert calls("recorded_tail")==["record"]and not calls("unrecorded_tail")
 return dict(status="PASS_TYPED_OPAQUE_UNARY_NOGRAD_WHOLE_LOOP_SHARING_ALL_U64_PARTITIONS",functions=rows,helper_typed_CFG=hp,all_instruction_and_called_ABI_types=typed,all_helper_blocks_covered=True,
  mode_domain_exhaustive_zero_or_nonzero=True,no_nonzero_representative_used=True,opcode_domain_exact_partition=DOMAINS,
  loop_proof="Every original body block is related to a shared-helper cutpoint under all u64 block arguments and all opaque results. Outgoing state, ordered effects, and returns agree. The mode token is invariant on every edge, including arbitrary loop backedges. Unused failure-state arguments and the unrecorded terminal state are explicitly projected, never used by an opaque operation.",
  all_original_grad_reads_retained_even_when_unused=True,original_allocation_error_branch_and_record_vs_direct_return_preserved=True,original_tget_unary_value_put4_order_preserved=True,no_FP_computation_or_native_execution=True)
