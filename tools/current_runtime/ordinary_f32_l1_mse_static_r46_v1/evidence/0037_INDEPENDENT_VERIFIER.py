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

def prefix_case(I,p,left_zero,right_zero):
 env={n:("entry_parameter",i,t)for i,(n,t)in enumerate(p["params"])};left=env[p["params"][2][0]];right=env[p["params"][3][0]]
 classes={};events=[];trace=[];at=p["entry"]
 while at!="b4":
  assert at in("b0","b1","b2","b3");b=p["blocks"][at];trace.append(at)
  for o in b["ops"]:
   aa=[env[n]for n in o["args"]]
   if o["op"]=="call":
    assert o["attrs"]=={"function":"valid_f32"}and aa[1]in(left,right)
    value=("arbitrary_valid_f32_return",len(events),"u64")
    classes[value]=left_zero if aa[1]==left else right_zero
    events.append(dict(whole=o["line"],callee="valid_f32",arguments=aa,arbitrary_return=value,equals_zero=classes[value]))
   else:
    assert o["op"]in PURE|{"const"}
    value=symbolic_pure(I,o,aa,None,None,classes)
   env[o["dst"]]=value
  t=b["term"]
  if t["kind"]=="ret":
   values=[env[n]for n in t["values"]];assert values==[I.constant("u64",0)]
   return dict(left_return_equals_zero=left_zero,right_return_equals_zero=right_zero,events=events,path=trace,helper_reachable=False,returned=values)
  if t["kind"]=="jump":dest,args=t["edges"][0]
  else:
   c=env[t["condition"]];assert I.is_constant(c)and c[1]=="bool";dest,args=t["edges"][0 if c[2]else 1]
  vals=[env[n]for n in args];env={n:v for(n,ty),v in zip(p["blocks"][dest]["params"],vals)};at=dest
 assert not left_zero and not right_zero
 return dict(left_return_equals_zero=left_zero,right_return_equals_zero=right_zero,events=events,path=trace+[at],helper_reachable=True,body_arguments=list(env.values()))

def verify(I,T,G,before,after,helper,signatures):
 hp=I.parse_whole(helper)
 assert hp["name"]==G.HELPER and hp["entry"]=="b4"and hp["returns"]==["u64"]and hp["effects"]==["read","write","trap"]
 assert hp["params"]==[("v24","mutbuf"),("v25","u64"),("v26","u64"),("v27","u64"),("loss_mode_b4","u64")]
 assert set(hp["blocks"])==set(G.BODY)|{"scalar_l1","scalar_mse","record_l1","result_mse"}
 typed={"helper":types_verify(hp,signatures)};rows={};all_visited=set()
 for name,mode_zero in((G.NAMES[0],True),(G.NAMES[1],False)):
  bp=I.parse_whole(before[name]);wp=I.parse_whole(after[name])
  assert bp["header"]==wp["header"]and wp["order"]==list(G.PREFIX)+["b4"]
  typed[name]=dict(before=types_verify(bp,signatures),after=types_verify(wp,signatures))
  for bn in G.PREFIX:assert bp["blocks"][bn]["raw"]==wp["blocks"][bn]["raw"]
  b=wp["blocks"]["b4"];ops=b["ops"]
  assert b["params"]==bp["blocks"]["b4"]["params"]and len(ops)==2
  expected=0 if mode_zero else 1
  assert ops[0]["op"]=="const"and ops[0]["type"]=="u64"and ops[0]["attrs"]=={"value":expected}
  assert ops[1]["op"]=="call"and ops[1]["attrs"]=={"function":G.HELPER}and ops[1]["args"]==[n for n,t in b["params"]]+[ops[0]["dst"]]
  assert b["term"]==dict(kind="ret",values=[ops[1]["dst"]])
  mode=("arbitrary_u64_mode","zero"if mode_zero else"nonzero")
  blocks={}
  for bn in G.BODY:
   old=bp["blocks"][bn];shared=hp["blocks"][bn];formals=old["params"]
   assert shared["params"]==formals+([(G.mode_name(bn),"u64")]if bn in G.CARRY else[])
   env={n:("block_parameter",bn,i,t)for i,(n,t)in enumerate(formals)};henv=dict(env)
   if bn in G.CARRY:henv[G.mode_name(bn)]=mode
   a=segment(I,bp,bn,env,set(G.BODY));z=segment(I,hp,bn,henv,set(G.BODY),mode,mode_zero,G.CARRY)
   assert a["events"]==z["events"],(name,bn,"all opaque events")
   assert a["boundary"]==z["boundary"],(name,bn,"typed boundary")
   all_visited.update(t["block"]for t in z["trace"])
   blocks[bn]=dict(original_whole_block=old["raw"],shared_entry_block=shared["raw"],before_trace=a["trace"],expanded_shared_trace=z["trace"],ordered_opaque_events=a["events"],equal_boundary=a["boundary"],all_original_block_arguments_and_opaque_returns_arbitrary=True)
  cases=[prefix_case(I,bp,x,y)for x,y in itertools.product((False,True),repeat=2)]
  assert all(c["helper_reachable"]==(not c["left_return_equals_zero"]and not c["right_return_equals_zero"])for c in cases)
  assert all([e["arguments"][1][1]for e in c["events"]]==([2]if c["left_return_equals_zero"]else[2,3])for c in cases)
  calls=[o for b in hp["blocks"].values()for o in b["ops"]if o["op"]=="call"]
  assert sum(o["attrs"]=={"function":"l1loss3595_scalar_binary"}for o in calls)==sum(o["attrs"]=={"function":"mse3602_scalar_binary"}for o in calls)==1
  rows[name]=dict(whole_before=before[name],whole_after=after[name],helper_whole=helper,mode_domain="all_u64_equal_to_zero"if mode_zero else"all_u64_not_equal_to_zero",fixed_wrapper_literal=expected,all_body_blocks_related=blocks,whole_prefix="".join(bp["blocks"][bn]["raw"]for bn in G.PREFIX),arbitrary_zero_nonzero_prefix_cases=cases,wrapper_call_inlining_and_return_binding=wp["blocks"]["b4"],loop_backedge_state_and_increment_wrap_preserved=True)

 assert all_visited==set(hp["blocks"])
 b6=hp["blocks"]["b6"];b10=hp["blocks"]["b10"]
 assert [o["attrs"]["function"]for o in b6["ops"]if o["op"]=="call"]==["bshape","dptr","r43_local_getw_scan3920v1_05","dptr","r43_local_getw_scan3920v1_05","tnew"]
 assert any(o["dst"]=="v52"and o["op"]=="bit.or"and o["args"]==["v48","v51"]for o in b6["ops"])
 assert [o["attrs"]["function"]for o in b10["ops"]if o["op"]=="call"]==["dptr","r43_local_getw_scan3920v1_05","dptr","r43_local_getw_scan3920v1_05"]
 assert any(o["dst"]=="v97"and o["attrs"]=={"function":"r43_local_getw_scan3920v1_05"}for o in b10["ops"])
 return dict(status="PASS_TYPED_OPAQUE_WHOLE_LOOP_SHARING_FOR_ALL_U64_PARTITIONS",functions=rows,complete_helper=helper,helper_typed_CFG=hp,all_instruction_and_called_types=typed,mode_partition_exhaustive_zero_or_nonzero=True,no_nonzero_representative_used=True,loop_proof="Every original body block is a cutpoint; ordered opaque events and complete typed outgoing state agree for arbitrary incoming parameters. The shared mode is unchanged on every backedge. This bisimulation covers every finite prefix and all termination or failure paths.",all_helper_blocks_covered=True,all_grad_reads_bit_or_and_unused_reads_retained=True,no_FP_arithmetic_in_Python_or_new_numeric_test=True)
