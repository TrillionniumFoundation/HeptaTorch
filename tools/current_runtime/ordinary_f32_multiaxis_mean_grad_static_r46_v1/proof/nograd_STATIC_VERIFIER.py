import ast,copy,itertools,json,re
def plain(v):return json.loads(json.dumps(v,sort_keys=True,separators=(",",":")))
def typed(P,text,signatures):
 p=P.parse_whole(text)
 for bn,b in p["blocks"].items():
  e=dict(b["params"]);assert len(e)<=16
  for o in b["ops"]:
   aa=[e[a]for a in o["args"]];op=o["op"];ty=o["type"]
   if op=="call":
    sig=signatures[o["attrs"]["function"]];assert aa==list(sig[0])and[ty]==list(sig[1]),(p["name"],bn,o["line"],sig)
   elif op=="const":pass
   elif op.startswith("compare."):assert len(aa)==2 and aa[0]==aa[1]and ty=="bool"
   elif op=="buffer.len":assert aa in(["readbuf"],["mutbuf"])and ty=="usize"and o["attrs"]=={}
   elif op=="int.cast":assert aa==["usize"]and ty=="u64"and o["attrs"]=={"mode":"wrap"}
   elif op.startswith(("int.","bit.")):assert aa==["u64"]*len(aa)and ty=="u64"
   elif op.startswith("bool."):assert aa==["bool"]*len(aa)and ty=="bool"
   elif op=="select":assert len(aa)==3 and aa[0]=="bool"and aa[1]==aa[2]==ty
   else:raise AssertionError(("unrecognized typed instruction",op))
   e[o["dst"]]=ty
 assert len(p["blocks"])<=256
 return p
def op_run(P,b,env,events):
 for o in b["ops"]:
  aa=[env[x]for x in o["args"]]
  if o["op"]=="const"or o["op"]in P.PURE:value=P.pure_expression(o["op"],o["type"],aa,o["attrs"])
  else:
   assert o["op"]=="call"or o["op"].startswith("int.")and o["op"].endswith(".checked")
   events.append({"op":o["op"],"type":o["type"],"args":aa,"attrs":o["attrs"]});value=("opaque",len(events)-1,o["type"])
  env[o["dst"]]=value
 return env
def terminal(b,env):
 t=b["term"];r={"kind":t["kind"]}
 if t["kind"]=="ret":r["values"]=[env[a]for a in t["values"]]
 else:
  r["edges"]=[{"destination":n,"values":[env[a]for a in aa]}for n,aa in t["edges"]]
  if t["kind"]=="branch":r["condition"]=env[t["condition"]]
 return r
def dispatch_inverse_and_legacy(P,before,after,helper_name,signatures):
 b=typed(P,before,signatures);a=typed(P,after,signatures)
 assert b["header"]==a["header"]and b["entry"]==a["entry"]
 assert set(a["blocks"])==set(b["blocks"])|{"r46_mean_axis_legacy","r46_mean_multi"}
 unchanged={n:P.pin(x["raw"].encode())for n,x in b["blocks"].items()if n!="b69"}
 for n in unchanged:assert b["blocks"][n]["raw"]==a["blocks"][n]["raw"]
 bb,ab=b["blocks"]["b69"],a["blocks"]["b69"]
 assert bb["params"]==ab["params"]and bb["ops"][:4]==ab["ops"][:4]
 assert len(bb["ops"])==5 and len(ab["ops"])==6
 assert ab["ops"][4]["op"]=="const"and ab["ops"][4]["attrs"]=={"value":1296384334}
 assert ab["ops"][5]["op"]=="compare.eq"and ab["ops"][5]["args"]==["v1093",ab["ops"][4]["dst"]]
 assert ab["term"]["kind"]=="branch"and[d for d,aa in ab["term"]["edges"]]==["r46_mean_multi","r46_mean_axis_legacy"]
 env={n:("arbitrary_block_input",i,t)for i,(n,t)in enumerate(bb["params"])}
 be,ae=[],[];benv=op_run(P,bb,dict(env),be);aenv=op_run(P,ab,dict(env),ae)
 legacy=a["blocks"]["r46_mean_axis_legacy"];edge=ab["term"]["edges"][1]
 lenv={n:aenv[v]for(n,t),v in zip(legacy["params"],edge[1])};op_run(P,legacy,lenv,ae)
 assert be==ae and terminal(bb,benv)==terminal(legacy,lenv)
 return {"all_original_blocks_except_b69_whole_equal":unchanged,"original_b69":bb["raw"],"new_b69":ab["raw"],"legacy":legacy["raw"],"nonselected_u64_domain":{"condition":"subop != 1296384334","all_u64_values_in_domain":True,"representative_status_not_used":True},"original_ordered_effects":be,"same_exit":terminal(bb,benv),"only_new_call":helper_name}
def fold(P,op,ty,args,attrs):
 if op=="int.shl.checked":
  assert len(args)==2 and all(P.is_constant(v)for v in args)
  a,b=[v[2]for v in args];assert 0<=b<64 and 0<=a<<b<2**64
  return P.constant("u64",a<<b)
 return P.pure_expression(op,ty,args,attrs)
def argument20(P,bodies):
 visited={};rows=[]
 state=("state","mutbuf");raw=("original_wire_u64","u64")
 for position,case in[(1,"arbitrary_raw"),(3,"arbitrary_raw"),(2,"absent"),(2,"nonzero_dirty"),(2,"nonzero_clean_F32")]:
  proof=[];nonzero=set()
  def run(name,values,depth=0):
   assert depth<80
   if name=="public_node":
    assert values==[state,raw]
    result=P.constant("u64",0)if case=="absent"else("original_public_resolution","public_node",tuple(values))
    if case!="absent":nonzero.add(result)
    proof.append({"opaque":name,"args":values,"result":result,"constraint":"zero"if case=="absent"else"arbitrary nonzero u64"});return result
   if name=="getw":
    assert values==[state,P.constant("u64",0)]and case in("nonzero_dirty","nonzero_clean_F32")
    result=("arbitrary_nonzero_error_word",)if case=="nonzero_dirty"else P.constant("u64",0)
    if case=="nonzero_dirty":nonzero.add(result)
    proof.append({"opaque":name,"args":values,"result":result,"constraint":"nonzero"if case=="nonzero_dirty"else"zero"});return result
   if name=="tensor_dtype":
    assert case=="nonzero_clean_F32"and values==[state,("original_public_resolution","public_node",(state,raw))]
    result=P.constant("u64",0);proof.append({"opaque":name,"args":values,"result":result,"constraint":"accepted ordinary F32 input dtype; other dtype paths untouched"});return result
   p=P.parse_whole(bodies[name]);visited[name]={"whole":bodies[name],"pin":P.pin(bodies[name].encode())}
   node=p["entry"];env=dict(zip([n for n,t in p["params"]],values))
   for steps in range(250):
    b=p["blocks"][node]
    for o in b["ops"]:
     aa=[env[x]for x in o["args"]]
     if o["op"]=="call":v=run(o["attrs"]["function"],aa,depth+1)
     elif o["op"]in("compare.eq","compare.ne")and len(aa)==2 and((aa[0]in nonzero and aa[1]==P.constant("u64",0))or(aa[1]in nonzero and aa[0]==P.constant("u64",0))):
      v=P.constant("bool",o["op"]=="compare.ne")
     else:v=fold(P,o["op"],o["type"],aa,o["attrs"])
     env[o["dst"]]=v
    t=b["term"]
    if t["kind"]=="ret":assert len(t["values"])==1;return env[t["values"][0]]
    if t["kind"]=="branch":
     condition=env[t["condition"]];assert P.is_constant(condition)and condition[1]=="bool",(name,node,condition)
     d,aa=t["edges"][0 if condition[2]else 1]
    else:d,aa=t["edges"][0]
    env=dict(zip([n for n,t in p["blocks"][d]["params"]],[env[x]for x in aa]));node=d
   raise AssertionError("unexpected command_argument cycle")
  result=run("command_argument",[state,P.constant("u64",20),P.constant("u64",position),raw])
  if position in(1,3):assert result==raw and not proof
  elif case=="absent":assert result==P.constant("u64",0)and[x["opaque"]for x in proof]==["public_node"]
  else:
   assert result==("original_public_resolution","public_node",(state,raw))
   assert[x["opaque"]for x in proof]==(["public_node","getw"]if case=="nonzero_dirty"else["public_node","getw","tensor_dtype"])
  rows.append({"position":position,"domain_partition":case,"result":result,"ordered_opaque":proof,"arbitrary_nonzero_not_replaced_with_sample":True})
 return {"top_opcode":20,"complete_selected_scope_partitions":rows,"whole_routing_bodies":visited,"raw_suboperation_and_mask_proved_for_all_u64":True,"internal_node_success_contract":"nonzero public resolution, clean error word, actual F32 dtype","unselected_typed_or_F64_branches_unchanged_not_evaluated":True}
def wire_origin(P,after,arg_proof,helper_name):
 p=P.parse_whole(after)
 state=("wire_state","mutbuf");request=("wire_request","readbuf");reply=("wire_reply","mutbuf");record=("wire_record_offset","u64")
 cursor=("wire_response_offset","u64");payload=("wire_payload_floor","u64")
 raw_handle=("wire_field_16_public_handle","u64");mask=("wire_field_24_mask","u64");keep=("wire_field_32_keep","u64")
 raw_node=("original_public_resolution","public_node",(state,raw_handle))
 env=dict(zip([n for n,t in p["blocks"]["b4"]["params"]],[request,reply,state,record,cursor,payload,P.constant("u64",20)]))
 addresses={P.pure_expression("int.add.wrap","u64",[record,P.constant("u64",off)],{}):value for off,value in((8,P.constant("u64",1296384334)),(16,raw_handle),(24,mask),(32,keep))}
 n="b4";seen=[];events=[];helper_actual=None
 for iteration in range(200):
  b=p["blocks"][n];seen.append(n)
  if n=="b69":assert env["v1093"]==P.constant("u64",1296384334)and env["v1094"]==raw_node and env["v1095"]==mask
  for o in b["ops"]:
   aa=[env[x]for x in o["args"]]
   if o["op"]=="call":
    fn=o["attrs"]["function"]
    if fn=="getr":assert aa[0]==request and aa[1]in addresses;v=addresses[aa[1]]
    elif fn=="command_argument":
     assert aa[0]==state and aa[1]==P.constant("u64",20);pos=aa[2][2]
     if pos==2:assert aa[3]==raw_handle;v=raw_node
     else:assert pos in(1,3);v=aa[3]
    elif fn==helper_name:
     assert aa==[state,P.constant("u64",8),raw_handle,mask,keep];helper_actual=aa;v=("new_mean_result","u64")
    else:assert fn in("getw","putw"),(n,fn);v=("old_opaque",len(events),"u64")
    events.append({"block":n,"callee":fn,"arguments":aa,"result":v})
   else:v=fold(P,o["op"],o["type"],aa,o["attrs"])
   env[o["dst"]]=v
  t=b["term"]
  if t["kind"]=="branch":
   v=env[t["condition"]];assert P.is_constant(v)and v[1]=="bool",(n,v);d,aa=t["edges"][0 if v[2]else 1]
  else:assert t["kind"]=="jump";d,aa=t["edges"][0]
  values=[env[x]for x in aa]
  if d=="b71":assert helper_actual is not None and values[10]==("new_mean_result","u64");break
  env=dict(zip([x for x,ty in p["blocks"][d]["params"]],values));n=d
 else:raise AssertionError("wire route did not finish")
 return {"actual_path":seen,"events":events,"raw_public_handle":raw_handle,"distinct_internal_node":raw_node,"helper_abi_arguments":helper_actual,"no_field_name_assumption":True}
def helper_contract(P,helper,sum_body,signatures):
 p=typed(P,helper,signatures);s=P.parse_whole(sum_body)
 assert p["params"]==[("mean_s","mutbuf"),("mean_operation","u64"),("mean_public","u64"),("mean_mask","u64"),("mean_keep","u64")]
 assert p["returns"]==["u64"]and p["effects"]==["read","write","trap"]and len(p["blocks"])==21
 B=p["blocks"];D=p["dominators"]
 expected={
 "mean_start":[("const",None),("compare.eq",None)],
 "mean_lookup":[("call","to_view_public"),("const",None),("compare.ne",None)],
 "mean_validate":[("call","valid_f32"),("const",None),("compare.ne",None)],
 "mean_rank":[("call","dptr"),("call","r43_local_getw_scan3920v1_27"),("const",None),("compare.le",None)],
 "mean_options":[("const",None),("int.shl.checked",None),("compare.lt",None),("compare.le",None),("bool.and",None)],
 "mean_nograd":[("const",None),("int.add.wrap",None),("call","r43_local_getw_scan3920v1_27"),("const",None),("compare.eq",None)],
 "mean_count":[("const",None),("int.add.wrap",None),("call","r43_local_getw_scan3920v1_27"),("const",None),("compare.le",None)],
 "mean_element":[("call","tget"),("call","divf"),("call","taddr"),("call","put4"),("const",None),("int.add.checked",None)],
 "mean_divisor":[("int.div.checked",None),("call","fromu"),("const",None)],
 "mean_unsupported":[("const",None),("call","terror")]}
 for name,ops in expected.items():assert[(o["op"],o["attrs"].get("function"))for o in B[name]["ops"]]==ops,name
 assert B["mean_start"]["ops"][0]["attrs"]=={"value":8}and B["mean_rank"]["ops"][2]["attrs"]=={"value":4}
 assert B["mean_nograd"]["ops"][0]["attrs"]=={"value":32}
 assert B["mean_count"]["ops"][0]["attrs"]=={"value":8}and B["mean_count"]["ops"][3]["attrs"]=={"value":262144}
 assert B["mean_unsupported"]["ops"][0]["attrs"]=={"value":7}
 for name in("mean_workspace","mean_sum","mean_output","mean_divisor","mean_divide","mean_element"):
  assert {"mean_lookup","mean_validate","mean_rank","mean_options","mean_nograd","mean_count"}<=set(D[name]),name
 for name in("mean_divisor","mean_divide","mean_element"):assert"mean_output"in D[name]
 assert B["mean_output"]["term"]["edges"][0][0]=="mean_done"
 assert B["mean_divisor"]["ops"][0]["args"]==["divisor_input_count","divisor_output_count"]
 sumcalls=[(n,o)for n,b in B.items()for o in b["ops"]if o["op"]=="call"and o["attrs"].get("function")=="sd_sum_tensor"]
 assert len(sumcalls)==1 and sumcalls[0][0]=="mean_sum"
 assert sumcalls[0][1]["args"]==["sum_s","sum_public","sum_axis_count","sum_work","sum_keep","sum_dtype","sum_work"]
 states,iterations=P.entry_origins(p)
 assert states["mean_sum"]["sum_public"]=={("entry",2)}and states["mean_lookup"]["lookup_public"]=={("entry",2)}
 sum_ops=[o for b in s["blocks"].values()for o in b["ops"]]
 for callee in("record","sd_execute_plan"):assert sum(o["op"]=="call"and o["attrs"].get("function")==callee for o in sum_ops)==1
 return {"whole_helper":helper,"whole_original_sum":sum_body,"typed_blocks":{n:{"whole":b["raw"],"terminator":b["term"],"ordered_calls":[o["line"]for o in b["ops"]if o["op"]=="call"],"dominators":D.get(n,[])}for n,b in B.items()},"operation_domain":{"accepted":8,"all_other_u64":"terror(7) before lookup"},"requires_grad_domain":{"accepted":0,"all_nonzero_u64":"terror(7) before workspace or sd_sum_tensor"},"rank_domain":{"accepted":"0..4","other":"terror(7) before checked shifts"},"mask_domain":"0 <= mask < (1 << rank); zero axis_count delegates original all-dim semantics","public_origin_iterations":iterations,"public_operand_preserved":True,"sum_dtype_zero_not_claimed_to_disable_grad":True,"zero_divisor":"passed to existing divf; no Python floating arithmetic","empty_output":"returns before fromu or divf","native_or_Torch_executed":False}
def integer_and_shape_proof():
 rows=[]
 for rank in range(5):
  for mask in range(1<<rank):
   selected=[i for i in range(rank)if mask>>i&1];effective=selected if selected else list(range(rank));other=[i for i in range(rank)if i not in effective]
   assert sorted(effective+other)==list(range(rank))
   all_exponents=[1]*rank;out_exponents=[int(i in other)for i in range(rank)]
   quotient=[a-b for a,b in zip(all_exponents,out_exponents)];assert quotient==[int(i in effective)for i in range(rank)]
   zeros=[]
   for zero_mask in range(1<<rank):
    output_zero=any(zero_mask>>i&1 for i in other);selected_zero=any(zero_mask>>i&1 for i in effective)
    if output_zero:policy="no output elements; no FP division"
    elif selected_zero:policy="input_count=0, output_count>0, divisor=0, existing F32 divf(0,0)"
    else:policy="positive output count; exact integer quotient equals selected extent product"
    zeros.append({"zero_axes":[i for i in range(rank)if zero_mask>>i&1],"policy":policy})
   offsets=[2048+8*k for k in range(len(selected))]
   assert all(2048<=v and v+8<=2080 for v in offsets)and rank<64 and all(i<64 for i in selected)
   rows.append({"rank":rank,"wire_mask":mask,"axes_written_in_order":selected,"effective_reduced_axes":effective,"unreduced_axes":other,"formal_quotient_exponents":quotient,"zero_extent_partitions":zeros,"scratch_offsets":offsets})
 return {"all_rank_mask_partitions":rows,"workspace":[2048,2432],"max_axes":4,"max_index":3,"input_numel_bound":262144,"divisor_when_nonempty_output":"0 <= input_count/output_count <= 262144; exactly representable in IEEE F32","mean_order":"entire original sd_sum_tensor; fromu(count) once; each element tget, divf once, taddr, put4","shape_postcondition":"original sd_plan/tnew keepdim result; no geometry implementation changed","not_a_memory_witness_or_numeric_execution":True}
def client_structure(before,after,addition):
 assert after.count(addition)==1 and after.replace(addition,"",1)==before
 B,A=ast.parse(before),ast.parse(after)
 def methods(t):
  c=[n for n in t.body if isinstance(n,ast.ClassDef)and n.name=="Tensor"];assert len(c)==1
  return {n.name:n for n in c[0].body if isinstance(n,ast.FunctionDef)}
 bm,am=methods(B),methods(A);assert set(bm)==set(am)
 for n in bm:
  if n!="_reduce":assert ast.dump(bm[n],include_attributes=False)==ast.dump(am[n],include_attributes=False),n
 for n in("mean","sum"):assert ast.dump(bm[n].args,include_attributes=False)==ast.dump(am[n].args,include_attributes=False)
 return {"whole_file_inverse":True,"only_method_changed":"Tensor._reduce","Tensor.mean_and_sum_signatures_and_bodies_unchanged":True,"dtype_keyword":"not added; current TypeError remains","existing_single_int_None_sum_F64_branches":"whole byte identical outside one guarded addition","new_supported":"F32 list/tuple dim; rank0..4; numel<=262144; requires_grad=False","new_unsupported":"rank>4, numel>262144 or requires_grad=True explicitly rejected","native_mean_computation_not_in_client":True}
def axis_model_proof():
 def normalized(rank,axes):
  out=[]
  for raw in axes:
   a=int(raw)if isinstance(raw,bool)else raw;assert type(a)is int;n=max(rank,1)
   if not -n<=a<n:return"axis-error"
   a=a+n if a<0 else a;out.append(a)
  if len(set(out))!=len(out):return"duplicate-error"
  return tuple(out)
 rows=[]
 for rank in range(5):
  cases=[()];domain=list(range(-max(rank,1)-1,max(rank,1)+1))+[False,True]
  for length in range(1,min(rank+1,4)+1):cases.extend(itertools.product(domain,repeat=length))
  accepted=duplicate=axis_error=0;scalar=[]
  for axes in cases:
   value=normalized(rank,axes)
   if value=="axis-error":axis_error+=1;continue
   if value=="duplicate-error":duplicate+=1;continue
   mask=sum(1<<a for a in value)if value and rank else(1<<rank)-1
   assert 0<=mask<1<<rank
   effective=[i for i in range(rank)if mask>>i&1]or list(range(rank))
   assert set(effective)==(set(value)if value and rank else set(range(rank)))
   accepted+=1
   if rank==0:scalar.append({"raw":axes,"normalized":value,"mask":mask})
  rows.append({"rank":rank,"finite_syntax_partitions":len(cases),"accepted":accepted,"duplicate_rejected":duplicate,"out_of_range_rejected":axis_error,"scalar_cases":scalar})
 assert normalized(0,(0,))==(0,)and normalized(0,(-1,))==(0,)
 assert normalized(0,(0,-1))=="duplicate-error"and normalized(3,(-1,2))=="duplicate-error"
 return {"normalization":rows,"empty_list_and_tuple":"all axes, not identity","negative_axes":"normalize before duplicate detection","axis_integer_objects":"original _axis/_integer used unchanged","keepdim":"original _flag called before new branch","these_are_pure_static_argument_models_not_runtime_qualification":True}
def verify(P,before,after,helper,client_before,client_after,addition,signatures,bodies):
 legacy=dispatch_inverse_and_legacy(P,before,after,"f32_multiaxis_reduce_nograd_r46_v1",signatures)
 arg=argument20(P,bodies);wire=wire_origin(P,after,arg,"f32_multiaxis_reduce_nograd_r46_v1")
 H=helper_contract(P,helper,bodies["sd_sum_tensor"],signatures)
 return {"legacy_dispatch":legacy,"command20_argument_contract":arg,"public_handle_vs_internal_node":wire,"new_helper_contract":H,"integer_and_shape":integer_and_shape_proof(),"client":client_structure(client_before,client_after,addition),"axes":axis_model_proof(),"no_native_Torch_compiler_or_admission_execution":True,"actual_mean_numeric_and_Owner_qualification":"not run"}
