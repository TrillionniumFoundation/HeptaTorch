import json,re
HELPER="capacity_f32_elu_celu_gelu_forward_r46_v1"
SHRINK="native_f32_shrink"
OLD_KINDS=(66,79,80)
def row(name,params,body,term):
 return (name,[list(p)for p in params],["block "+name+"("+",".join(n+":"+t for n,t in params)+")",*body,term])
def render(header,rows):
 return header+"\n"+"".join("\n".join(lines)+"\n"for name,params,lines in rows)+"end\n"
def renamed_row(T,source,name,prefix,shrink_layout=False):
 old,params,lines=source;mapping={n:prefix+n for n,t in params}
 mapping.update({T.instruction(line)[0]:prefix+T.instruction(line)[0]for line in lines[1:-1]})
 made=[]
 for line in lines[1:-1]:
  dst,ty,op,args,attrs,text=T.instruction(line)
  if shrink_layout and attrs=={"function":"integer_pointwise_layout"}:
   assert op=="call"and len(args)==4 and args[2]==args[3]
   made.append("  "+mapping[dst]+":"+ty+" = call("+",".join(mapping[a]for a in args[:3])+') {"function":"native_shrink_output_layout"}')
  else:made.append(T._rename(line,mapping))
 return row(name,[(mapping[n],t)for n,t in params],made,T.replace_term(lines[-1],mapping))
def build(helper,shrink,T):
 hh,hr=T.split_function(helper);sh,sr=T.split_function(shrink);H={n:(n,p,l)for n,p,l in hr};S={n:(n,p,l)for n,p,l in sr}
 out=[]
 for name,params,lines in hr:
  if name=="cap_layout":
   ps=[("route_"+n,t)for n,t in params];ns=[n for n,t in ps];k=ns[-1];args=",".join(ns)
   out.append(row(name,ps,['  route_shrink_base:u64 = const() {"value":67}','  route_shrink_one:u64 = const() {"value":1}',"  route_shrink_delta:u64 = int.sub.wrap("+k+",route_shrink_base)","  route_shrink_selected:bool = compare.le(route_shrink_delta,route_shrink_one)"],"  branch route_shrink_selected cap_shrink_layout("+args+") cap_normal_layout("+args+")"))
   out.append(row("cap_normal_layout",params,lines[1:-1],lines[-1]))
   out.append(renamed_row(T,H[name],"cap_shrink_layout","shl_",True))
  elif name=="cap_element":
   names=[n for n,t in params];assert len(params)==12
   assert T.instruction(lines[1])[2:4]==("call",["element_s","element_x","element_i"])
   assert T.instruction(lines[1])[4]=={"function":"tget"}
   assert T.instruction(lines[2])[4]=={"function":"capacity_f32_elu_celu_gelu_forward_word_r46_v1"}
   fullargs=",".join(names+["element_word"])
   out.append(row(name,params,[lines[1],'  element_shrink_base:u64 = const() {"value":67}','  element_shrink_one:u64 = const() {"value":1}',"  element_shrink_delta:u64 = int.sub.wrap(element_kind,element_shrink_base)","  element_shrink_selected:bool = compare.le(element_shrink_delta,element_shrink_one)"],"  branch element_shrink_selected cap_shrink_math("+fullargs+") cap_normal_math("+fullargs+")"))
   normal={n:"normal_"+n for n in names};normal.update(element_word="normal_word",element_value="normal_value")
   nparams=[(normal[n],t)for n,t in params]+[("normal_word","u64")]
   nline=T._rename(lines[2],normal)
   out.append(row("cap_normal_math",nparams,[nline],"  jump cap_store("+",".join(normal[n]for n in names)+",normal_value)"))
   small={n:"shr_"+n for n in names};sparams=[(small[n],t)for n,t in params]+[("shr_word","u64")]
   ss,sx,sy,si,sk,sa=[small[n]for n in("element_s","element_x","element_y","element_i","element_kind","element_alpha")]
   sbody=[
    "  shr_input_descriptor:u64 = call("+ss+","+sx+') {"function":"dptr"}',
    "  shr_output_descriptor:u64 = call("+ss+","+sy+') {"function":"dptr"}',
    '  shr_stride_offset:u64 = const() {"value":128}',
    "  shr_input_strides:u64 = int.add.wrap(shr_input_descriptor,shr_stride_offset)",
    "  shr_output_strides:u64 = int.add.wrap(shr_output_descriptor,shr_stride_offset)",
    "  shr_phase:u64 = call("+ss+",shr_output_descriptor,"+si+',shr_output_strides,shr_input_strides) {"function":"native_parameterized_leaky_phase"}',
    '  shr_graph_base:u64 = const() {"value":67}',
    "  shr_original_kind:u64 = int.sub.wrap("+sk+",shr_graph_base)",
    "  shr_value:u64 = call(shr_word,shr_original_kind,"+sa+',shr_phase) {"function":"native_f32_shrink_word"}']
   out.append(row("cap_shrink_math",sparams,sbody,"  jump cap_store("+",".join(small[n]for n in names)+",shr_value)"))
   stored={n:"store_"+n for n in names};stored["element_value"]="store_value"
   for line in lines[3:-1]:stored[T.instruction(line)[0]]="store_"+T.instruction(line)[0]
   out.append(row("cap_store",[(stored[n],t)for n,t in params]+[("store_value","u64")],[T._rename(line,stored)for line in lines[3:-1]],T.replace_term(lines[-1],stored)))
  else:out.append((name,params,lines))
 after_helper=render(hh,out)
 assert [n for n,p,l in sr[:2]]==["early_parameter_check","early_refresh"]
 start=S["start"];assert start[1]==[["s","mutbuf"],["x","u64"],["kind","u64"],["lambda_raw","u64"]]
 start_after=row("start",start[1],['  capacity_shrink_base:u64 = const() {"value":67}',"  capacity_shrink_operation:u64 = int.add.wrap(kind,capacity_shrink_base)",'  capacity_shrink_result:u64 = call(s,x,lambda_raw,capacity_shrink_operation) {"function":"'+HELPER+'"}'],"  ret(capacity_shrink_result)")
 after_shrink=render(sh,[sr[0],sr[1],start_after,S["failure"]])
 for text in(after_helper,after_shrink):
  header,blocks=T.split_function(text);seen=set()
  for name,params,lines in blocks:
   for n,t in params:assert n not in seen,(name,n);seen.add(n)
   for line in lines[1:-1]:
    n=T.instruction(line)[0];assert n not in seen,(name,n);seen.add(n)
 return after_helper,after_shrink
def normalized_stop(model,term,project):
 if term[0]=="ret":return term
 if term[0]=="branch":
  constant=model.constants.get(term[1])
  if constant is not None:
   assert constant[0]=="bool";return ["jump",[project(term[2][0 if constant[1]else 1])]]
  return ["branch",term[1],[project(edge)for edge in term[2]]]
 assert term[0]=="jump";return ["jump",[project(edge)for edge in term[1]]]
def walk(T,model,H,start,args,stops,project,coverage):
 events=[];visited=set();path=[];current=start
 while True:
  assert current not in visited,(start,current);visited.add(current);coverage.add(current);path.append(current)
  params,lines=H[current];term=model.execute(params,lines,args,events)
  if term[0]=="ret":return events,term,path
  if term[0]=="branch":
   value=model.constants.get(term[1])
   if value is None:
    assert all(edge[0]in stops for edge in term[2]),("nonconstant branch outside original checkpoints",start,current,term)
    return events,normalized_stop(model,term,project),path
   assert value[0]=="bool";edge=term[2][0 if value[1]else 1]
  else:assert term[0]=="jump"and len(term[1])==1;edge=term[1][0]
  if edge[0]in stops:return events,["jump",[project(edge)]],path
  current,args=edge
def verify(helper,shrink,after_helper,after_shrink,T):
 hh,old=T.split_function(helper);ah,new=T.split_function(after_helper);assert hh==ah
 H={n:(p,l)for n,p,l in new};coverage=set();old_proofs={}
 for kind in OLD_KINDS:
  proofs={}
  for name,params,lines in old:
   model=T.FlowModel();tag=model.const("u64",kind)
   values=[tag if n.endswith("_kind")else model.node(["arbitrary_original_parameter",name,i,t])for i,(n,t)in enumerate(params)]
   before_events=[];term=model.execute(params,lines,values,before_events)
   term=normalized_stop(model,term,lambda edge:edge)
   events,actual,path=walk(T,model,H,name,values,{n for n,p,l in old},lambda edge:edge,coverage)
   assert before_events==events and term==actual,("existing three-family effect mismatch",kind,name,before_events,events,term,actual)
   proofs[name]={"complete_original_block":"\n".join(lines)+"\n","after_path":path,"ordered_opaque_events":events,"terminator":actual,"symbolic_nodes":model.nodes}
  old_proofs[str(kind)]=proofs
 sh,srows=T.split_function(shrink);ash,arows=T.split_function(after_shrink);assert sh==ash
 original={n:(p,l)for n,p,l in srows};after={n:(p,l)for n,p,l in arows}
 for name in("early_parameter_check","early_refresh","failure"):assert original[name]==after[name]
 mapping={"start":"cap_start","failure":"cap_failure","layout":"cap_layout","convert":"cap_convert","loop":"cap_loop","element":"cap_element","complete":"cap_complete","result":"cap_result","record_node":"cap_record_node"}
 shrink_proofs={}
 for original_kind in(0,1):
  proofs={}
  for name,target in mapping.items():
   params,lines=original[name];model=T.FlowModel();k=model.const("u64",original_kind);tag=model.const("u64",67+original_kind);zero=model.const("u64",0)
   values=[model.node(["arbitrary_original_parameter",name,i,t])for i,(n,t)in enumerate(params)]
   if name not in("failure","result"):values[2]=k
   phantom_p=model.node(["unused_private_carry",name,"p","u64"]);phantom_strides=model.node(["unused_private_carry",name,"strides","u64"])
   if name=="start":new_values=[values[0],values[1],values[3],tag]
   elif name in("layout","convert"):new_values=[values[0],values[1],values[3],values[4],values[5],values[6],phantom_p,tag]
   elif name in("loop","element"):new_values=[values[0],values[1],values[3],values[4],values[5],values[6],phantom_p,phantom_strides,values[7],zero,values[8],tag]
   elif name in("complete","record_node"):new_values=[values[0],values[1],values[3],values[4],values[5],tag]
   else:new_values=values
   def project(edge):
    dest,v=edge
    if dest=="cap_failure":assert not v;return ["failure",[]]
    if dest=="cap_result":assert len(v)==1;return ["result",v]
    assert v[-1]==tag,("operation lost",name,dest)
    if dest=="cap_start":return ["start",[v[0],v[1],k,v[2]]]
    if dest in("cap_layout","cap_convert"):
     assert len(v)==8;return ["layout"if dest=="cap_layout"else"convert",[v[0],v[1],k,v[2],v[3],v[4],v[5]]]
    if dest in("cap_loop","cap_element"):
     assert len(v)==12 and v[9]==zero;return ["loop"if dest=="cap_loop"else"element",[v[0],v[1],k,v[2],v[3],v[4],v[5],v[8],v[10]]]
    assert dest in("cap_complete","cap_record_node")and len(v)==6
    return ["complete"if dest=="cap_complete"else"record_node",[v[0],v[1],k,v[2],v[3],v[4]]]
   before_events=[];term=model.execute(params,lines,values,before_events);term=normalized_stop(model,term,lambda edge:edge)
   events,actual,path=walk(T,model,H,target,new_values,set(mapping.values()),project,coverage)
   assert before_events==events and term==actual,("shrink effect mismatch",original_kind,name,before_events,events,term,actual)
   proofs[name]={"complete_original_block":"\n".join(lines)+"\n","after_path":path,"ordered_opaque_events":events,"terminator":actual,"symbolic_nodes":model.nodes,"all_original_parameters_and_opaque_results_arbitrary_except_guarded_kind":True,"unused_carry_values_unconstrained":True}
  shrink_proofs[str(original_kind)]=proofs
 assert coverage==set(H),("new helper block without proof",set(H)-coverage)
 entry=after["start"];instructions=[T.instruction(line)for line in entry[1][1:-1]]
 assert len(instructions)==3 and instructions[0][2:] == ("const",[],{"value":67},'{"value":67}')
 assert instructions[1][2:5]==("int.add.wrap",["kind","capacity_shrink_base"],{})
 assert instructions[2][2:5]==("call",["s","x","lambda_raw","capacity_shrink_operation"],{"function":HELPER})
 assert entry[1][-1]=="  ret(capacity_shrink_result)"
 return {"schema":"heptatorch.unit16-four-family-forward.effect.r46.v1","complete_helper_before":helper,"complete_helper_after":after_helper,"complete_shrink_before":shrink,"complete_shrink_after":after_shrink,"old_supported_private_kinds":list(OLD_KINDS),"new_shrink_private_kinds":[67,68],"existing_three_family_block_proofs":old_proofs,"shrink_two_kind_block_proofs":shrink_proofs,"all_new_helper_blocks_covered":sorted(coverage),"old_shrink_prefix_and_failure_exact":True,"whole_ABIs_and_owners_retained":True,"ordered_FP_memory_calls_traps_and_branch_results_preserved":True,"runtime_test_or_memory_witness_used":False}
def transform(helper,shrink,T):
 ah,ass=build(helper,shrink,T);proof=verify(helper,shrink,ah,ass,T);return ah,ass,proof
