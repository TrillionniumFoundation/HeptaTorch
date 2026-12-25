"""Replay the original bounded F32/Long scope checks without filesystem effects."""
import copy,hashlib,re
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def verify_scope(T,definitions,callers,names):
 src={n:b.decode()for n,b in definitions.items()}
 q={"names":names}
 I={"targets":{n:{"whole":pin(definitions[n]),"all_actual_callers":sorted(callers[n])}for n in names}}
 def rows(text):
  h,r=T.split_function(text);return h,{n:{"params":ps,"lines":ls}for n,ps,ls in r}
 def reachable(blocks,start,forced=None):
  reached=set();todo=[start]
  while todo:
   n=todo.pop()
   if n in reached:continue
   reached.add(n);term=T.parse_terminator(blocks[n]["lines"][-1])
   es=term.get("edges",[])
   if forced and n==forced[0]:es=[es[forced[1]]]
   todo.extend(d for d,a in es)
  return reached
 def constant_zero_return(block):
  ls=block["lines"];assert len(ls)==3
  dst,ty,op,args,attrs,_=T.instruction(ls[1])
  assert ty=="u64"and op=="const"and args==[]and attrs=={"value":0}and ls[-1]=="  ret("+dst+")"
  return {"complete_block":"\n".join(ls)+"\n","constant_zero_return":True}
 def prefix_contract(text,callee,node_index):
  h,blocks=rows(text);entry=re.search(r" entry\((\w+)\)$",h)[1];B=blocks[entry];ps=B["params"];ls=B["lines"];assert len(ls)==5
  call=T.instruction(ls[1]);zero=T.instruction(ls[2]);comp=T.instruction(ls[3]);term=T.parse_terminator(ls[-1])
  assert call[1:5]==("u64","call",[ps[0][0],ps[node_index][0]],{"function":callee})
  assert zero[1:5]==("u64","const",[],{"value":0})
  assert comp[1]=="bool"and comp[2]in("compare.eq","compare.ne")and comp[3]==[call[0],zero[0]]and comp[4]=={}
  assert term["kind"]=="branch"and term["condition"]==comp[0]
  fail_edge=0 if comp[2]=="compare.eq"else 1;success_edge=1-fail_edge
  failure=term["edges"][fail_edge][0];success=term["edges"][success_edge][0]
  zero_proof=constant_zero_return(blocks[failure])
  assert reachable(blocks,entry,(entry,fail_edge))=={entry,failure}
  assert success!=failure and entry not in [d for n,b in blocks.items()for d,a in T.parse_terminator(b["lines"][-1]).get("edges",[])]
  partitions=[]
  for zero_result in(True,False):
   truth=zero_result if comp[2]=="compare.eq"else not zero_result
   edge=0 if truth else 1
   assert edge==(fail_edge if zero_result else success_edge)
   partitions.append({"callee_result_partition":"zero"if zero_result else"all_u64_nonzero","condition":truth,"edge":edge,"destination":term["edges"][edge][0]})
  return {"header":h,"entry":entry,"whole_prefix_block":"\n".join(ls)+"\n","callee":callee,"node_parameter_index":node_index,"node_parameter":ps[node_index],"zero_result":zero_proof,"nonzero_success":success,"partitions":partitions,"all_other_reachable_operations_require_nonzero_gate":True}
 vf=src["valid_f32"];vg=src["valid"];te=src["terror"];op=src["opt_parameter"]
 vf_contract=prefix_contract(vf,"valid",1);op_contract=prefix_contract(op,"valid_f32",1)
 _,vb=rows(vf);assert vb["b2"]["lines"]==['block b2(v7:mutbuf,v8:u64)','  v10:u64 = call(v7,v8) {"function":"tensor_dtype"}','  v11:u64 = const() {"value":0}','  v12:bool = compare.ne(v10,v11)','  branch v12 b3(v7) b4(v7)']
 assert vb["b3"]["lines"]==['block b3(v13:mutbuf)','  v17:u64 = const() {"value":7}','  v18:u64 = call(v13,v17) {"function":"terror"}','  ret(v18)']
 assert vb["b4"]["lines"]==['block b4(v15:mutbuf)','  v19:u64 = const() {"value":1}','  ret(v19)']
 th,tb=rows(te)
 assert [T.parse_terminator(b["lines"][-1])["kind"]for b in tb.values()]==["branch","jump","ret"]
 constant_zero_return(next(reversed(tb.values())))
 assert 'v6:u64 = const() {"value":4}'in vg and 'v7:bool = compare.gt(v5,v6)'in vg
 assert 'branch v7 refuse(s_inspect) resize_valid_geometry(s_inspect,v4,r_inspect)'in vg
 assert 'v9:u64 = call(s_refuse,v8) {"function":"terror"}'in vg and 'ret(v9)'in vg
 assert 'v3:bool = compare.eq(v1,v2)'in vg and 'branch v3 done(v1) inspect(s,x,v1)'in vg
 assert 'v2:u64 = const() {"value":0}'in vg and 'ret(r_done)'in vg
 readers=["f64selection_state_word_v1","f64selection_low_state_word_r43_v1","r43_local_getw_alpha_f64_partition_r39_v1","r43_local_getw_scan3920v1_05","r43_local_getw_scan3920v1_15","r43_local_getw_scan3920v1_27","getw"]
 reader_body=src[readers[0]].split("(",1)[1]
 assert all(src[n].split("(",1)[1]==reader_body for n in readers)
 contracts={}
 for n in q["names"]:
  callee="opt_parameter"if n in("adam","sgd_momentum")else"valid_f32"
  ni=1 if n in("adam","sgd_momentum","classnd3595_admit","classnd3595_previous_classnll3410_admit","native_f32_rrelu")else 2
  contracts[n]=prefix_contract(src[n],callee,ni)
 # Dataflow proves that the parameter passed to every opt_state call is the
 # exact original parameter admitted by the caller's opt_parameter entry.
 provenance={}
 for name in("adam","sgd_momentum"):
  h,blocks=rows(src[name]);entry=re.search(r" entry\((\w+)\)$",h)[1]
  state={n:[{("entry",i)}if n==entry else set()for i,p in enumerate(b["params"])]for n,b in blocks.items()}
  iterations=0
  def value_env(n):
   b=blocks[n];env={p:set(v)for(p,t),v in zip(b["params"],state[n])}
   for line in b["lines"][1:-1]:
    dst,ty,operation,args,attrs,_=T.instruction(line);env[dst]={("local",n,dst)}
   return env
  while True:
   iterations+=1;assert iterations<1000
   old=copy.deepcopy(state)
   for n,b in blocks.items():
    env=value_env(n)
    for d,args in T.parse_terminator(b["lines"][-1]).get("edges",[]):
     assert len(args)==len(state[d])
     for i,arg in enumerate(args):state[d][i]|=env[arg]
   if state==old:break
  sites=[]
  for n,b in blocks.items():
   env=value_env(n)
   for line in b["lines"][1:-1]:
    dst,ty,operation,args,attrs,_=T.instruction(line)
    if operation=="call"and attrs=={"function":"opt_state"}:
     assert len(args)==3 and env[args[0]]=={("entry",0)}and env[args[1]]=={("entry",1)}
     assert n not in reachable(blocks,entry,(entry,0))
     sites.append({"block":n,"line":line,"state_buffer_origin":sorted(env[args[0]]),"admitted_parameter_origin":sorted(env[args[1]]),"state_node_origin":sorted(env[args[2]])})
  assert len(sites)==(2 if name=="adam"else 1)
  provenance[name]={"complete_before":I["targets"][name]["whole"],"iterations":iterations,"sites":sites,"all_three_parameters_exact_SSA_edge_propagation":True}
 assert I["targets"]["opt_state"]["all_actual_callers"]==["adam","sgd_momentum"]
 long_contract={}
 for name in("classnd3595_admit","classnd3595_previous_classnll3410_admit"):
  h,b=rows(src[name])
  assert b["target"]["lines"]==['block target(target_s:mutbuf,target_input:u64,target_target:u64,target_reduction:u64,target_ignore:u64)','  v4:u64 = call(target_s,target_target) {"function":"valid"}','  v5:u64 = const() {"value":0}','  v6:bool = compare.ne(v4,v5)','  branch v6 dtype(target_s,target_input,target_target,target_reduction,target_ignore) zero()']
  dl=b["dtype"]["lines"]
  assert dl[1:]==['  v7:u64 = call(dtype_s,dtype_target) {"function":"dptr"}','  v8:u64 = call(dtype_s,dtype_target) {"function":"tensor_dtype"}','  v9:u64 = const() {"value":2}','  v10:bool = compare.eq(v8,v9)','  v11:u64 = const() {"value":32}','  v12:u64 = int.add.wrap(v7,v11)','  v13:u64 = call(dtype_s,v12) {"function":"r43_local_getw_scan3920v1_15"}','  v14:u64 = const() {"value":0}','  v15:bool = compare.eq(v13,v14)','  v16:bool = bool.and(v10,v15)','  v17:u64 = const() {"value":2}','  v18:bool = compare.le(dtype_reduction,v17)','  v19:bool = bool.and(v16,v18)',dl[-1]]
  assert dl[-1]in('  branch v19 rank(dtype_s,dtype_input,dtype_target,dtype_ignore) unsupported(dtype_s)','  branch v19 ranks(dtype_s,dtype_input,dtype_target,dtype_ignore) unsupported(dtype_s)')
  long_contract[name]={"full_target_and_dtype_blocks":"\n".join(b["target"]["lines"]+dl)+"\n","accepted_target_dtype":2,"accepted_requires":0,"reduction_upper_bound":2,"ordered_reads_before_type_gate_preserved":True,"all_rejected_target_types_preserved":True,"input_gate_is_F32_and_target_gate_is_existing_bounded_Long":True}
 return dict(contracts=contracts,opt_parameter_gate=op_contract,valid_f32_prefix=vf_contract,eight_byte_reader_aliases_exact_body_equal=readers,opt_state_actual_callers_and_parameter_provenance=provenance,NLL_target_contracts=long_contract)
