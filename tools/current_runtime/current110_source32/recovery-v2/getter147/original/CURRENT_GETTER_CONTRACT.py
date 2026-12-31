"""Bind the current getter to the complete original bounded getter population.
The additional validators are completely read only.  The delegated legacy chain
keeps the original model's normal-return, no-mutation external contract.
No termination, valid-heap, full Owner or native qualification is inferred.
"""
import copy,hashlib,itertools,json,re,types
TARGET="gradient_get_public"
QUERY="gradient_query_state_r53_v1"
CHAIN="scanad3845_chain"
ROOTS=("gradient_leaf_state_r53_v1","tracked_gradient_value_r54_v1","scanad3845_gradient","dptr","getw")
PINS={
 "model":{"bytes":3200,"sha256":"74fea1377fd35d9456c481d3b25fcde0b17d09dbe39f683d808f822e5337b997"},
 "vm":{"bytes":13996,"sha256":"a3362c0bb668660a48f025b690178cc7066b24b3aa9476e01a0ac0a2842958aa"},
 "spec":{"bytes":12877,"sha256":"ef5d611da701081f14c561bcab3f05c69610577fd31737b3e2ef157c62e137b4"},
 "getter":{"bytes":5245,"sha256":"54a3aac8b033d910bedbc06e06a316812032ffb8718a4275d3fe2e90cc16c457"},
 "query":{"bytes":1686,"sha256":"7129d7a634b23846ac32ed0254e953118b8eac6ac9c1301ffb380988807abeca"},
 "chain":{"bytes":972,"sha256":"63485c529cfbb48bfcd819f1a4f0113459e54ec69d8d8a175b5f8ecd0590590c"}}
def need(v,m):
 if not v:raise AssertionError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def once(raw,before,after):
 need(raw.count(before)==1,"one entire getter derivation preimage")
 result=raw.replace(before,after,1)
 need(result.count(after)==1 and result.replace(after,before,1)==raw,"whole getter derivation inverse")
 return result
def module(name,raw):
 m=types.ModuleType(name);m.__file__=name+".py";exec(compile(raw,m.__file__,"exec"),m.__dict__);return m
def body_from_runtime(raw,name):
 token=b"fn "+name.encode()+b"("
 offsets=[m.start()for m in re.finditer(rb"(?m)^"+re.escape(token),raw)]
 need(len(offsets)==1,"one complete physical definition "+name)
 start=offsets[0];end=raw.find(b"\nend\n",start)
 need(end>=0 and b" external()"not in raw[start:raw.find(b"\n",start)],"complete physical function frame")
 return raw[start:end+5]
def parse_body(raw):
 text=raw.decode();need(text.endswith("\n"),"whole function final newline")
 lines=text[:-1].split("\n")
 h=re.fullmatch(r"fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)",lines[0])
 need(h is not None and lines[-1]=="end","complete HIA definition")
 def params(s):
  q=[tuple(x.split(":"))for x in s.split(",")]if s else[]
  need(all(len(x)==2 and re.fullmatch(r"\w+",x[0])and x[1]in("mutbuf","bool","u8","u64","usize")for x in q),"typed HIA parameters")
  return q
 blocks={};all_names=set();active=None
 for line in lines[1:-1]:
  b=re.fullmatch(r"block (\w+)\(([^)]*)\)",line)
  if b:
   need(b[1]not in blocks,"one complete block")
   p=params(b[2]);need(len(p)<=16,"original sixteen block parameters")
   for n,t in p:need(n not in all_names,"unique block SSA");all_names.add(n)
   active=dict(params=p,lines=[]);blocks[b[1]]=active
  else:
   need(active is not None and line.startswith("  "),"complete instruction line")
   active["lines"].append(line[2:])
 formal=params(h[2]);returns=h[3].split(",");effects=sorted(h[4].split(","))
 need(len(returns)==1 and returns[0]in("u64","u8","usize","bool"),"one typed return")
 need(h[5]in blocks and formal==blocks[h[5]]["params"],"entry ABI equals formal ABI")
 need(all(x in("read","write","trap")for x in effects),"known declared effects")
 return dict(name=h[1],formal=formal,returns=returns,effects=effects,entry=h[5],blocks=blocks,all_names=all_names,raw=raw)
def readonly_closure(definitions,roots):
 found={};todo=list(roots)
 while todo:
  n=todo.pop()
  if n in found:continue
  need(n in definitions,"all additional validator callees defined "+n)
  r=parse_body(definitions[n]);need(r["name"]==n,"one named complete definition");found[n]=r
  for b in r["blocks"].values():
   for line in b["lines"]:
    a=re.fullmatch(r"\w+:\w+ = call\([^)]*\) (\{.*\})",line)
    if a:
     attrs=json.loads(a[1]);need(set(attrs)=={"function"}and type(attrs["function"])is str,"one direct call")
     todo.append(attrs["function"])
 rows=[];graph={};buffer_loads=[];global_ops={}
 integer={"u8","u64","usize"}
 for name,d in found.items():
  calls=[];edges=[];ops={};assignments=0;max_params=0;all_names=set(d["all_names"])
  for block,q in d["blocks"].items():
   scope=dict(q["params"]);ended=False;max_params=max(max_params,len(q["params"]))
   def args(s):
    ns=s.split(",")if s else[]
    need(all(n in scope for n in ns),"all values locally declared")
    return[scope[n]for n in ns]
   def edge(n,s):
    need(n in d["blocks"]and args(s)==[t for k,t in d["blocks"][n]["params"]],"whole typed CFG edge")
    edges.append([block,n])
   for line in q["lines"]:
    need(not ended,"no instruction after terminator")
    a=re.fullmatch(r"(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?",line)
    if a:
     n,t,op,av,attrs=a.groups();ts=args(av)
     need(t in integer|{"bool"}and n not in all_names,"unique typed assignment")
     if op=="call":
      attr=json.loads(attrs);need(set(attr)=={"function"}and attr["function"]in found,"complete recursive callee")
      c=found[attr["function"]];need(ts==[ct for cn,ct in c["formal"]]and set(c["effects"])<=set(d["effects"]),"complete direct callee ABI")
      rt=c["returns"][0];calls.append(dict(block=block,function=attr["function"],argument_types=ts,result_type=rt))
     elif op=="const":
      need(not ts and t=="u64"and re.fullmatch(r'\{"value":(?:0|[1-9]\d*)\}',attrs or""),"pure u64 literal")
      v=json.loads(attrs)["value"];need(type(v)is int and 0<=v<(1<<64),"constant domain");rt="u64"
     elif op=="int.cast":
      need(attrs=='{"mode":"wrap"}'and len(ts)==1 and ts[0]in integer and t in integer,"pure integer cast");rt=t
     else:
      need(attrs is None,"no hidden pure operation attributes")
      if re.fullmatch(r"compare\.(eq|ne|lt|le|gt|ge)",op):
       need(len(ts)==2 and ts[0]==ts[1]and(ts[0]in integer or op in("compare.eq","compare.ne")and ts[0]=="bool"),"pure comparison");rt="bool"
      elif op in("bool.and","bool.or"):need(ts==["bool","bool"],"pure Boolean operation");rt="bool"
      elif op in("bit.and","bit.or","int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.rem.checked","int.shl.checked","int.shr.checked"):
       need(ts==["u64","u64"],"pure integer operation");rt="u64"
      elif op=="select":need(len(ts)==3 and ts[0]=="bool"and ts[1]==ts[2],"pure select");rt=ts[1]
      elif op=="buffer.load":
       need(ts==["mutbuf","usize"]and t=="u8","read byte intrinsic only");rt="u8"
       buffer_loads.append(dict(function=name,block=block,instruction=line))
      else:raise AssertionError("write or unreviewed intrinsic "+op)
     need(t==rt,"exact assignment type")
     scope[n]=t;all_names.add(n);assignments+=1;ops[op]=ops.get(op,0)+1;global_ops[op]=global_ops.get(op,0)+1;continue
    a=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
    if a:
     need(scope.get(a[1])=="bool","typed branch");edge(a[2],a[3]);edge(a[4],a[5]);ended=True;continue
    a=re.fullmatch(r"jump (\w+)\(([^)]*)\)",line)
    if a:edge(a[1],a[2]);ended=True;continue
    a=re.fullmatch(r"ret\(([^)]*)\)",line)
    need(a is not None and args(a[1])==d["returns"],"complete typed return");ended=True
   need(ended,"every block ends")
  graph[name]=sorted({c["function"]for c in calls})
  rows.append(dict(function=name,**pin(d["raw"]),whole_utf8=d["raw"].decode(),parameters=[t for n,t in d["formal"]],
    returns=d["returns"],declared_effects=d["effects"],blocks=len(d["blocks"]),assignments=assignments,
    ssa=len(all_names),max_parameters=max_params,operations=ops,complete_calls=calls,complete_typed_edges=edges))
 seen=set();active=set()
 def visit(n):
  need(n not in active,"acyclic added-call graph")
  if n in seen:return
  active.add(n)
  for c in graph[n]:visit(c)
  active.remove(n);seen.add(n)
 for n in roots:visit(n)
 need(seen==set(found),"entire added closure")
 return dict(roots=list(roots),function_count=len(found),total_function_bytes=sum(len(r["raw"])for r in found.values()),
   functions=sorted(rows,key=lambda r:r["function"]),all_operations=global_ops,only_buffer_accesses=buffer_loads,
   complete_recursive_calls_closed=True,function_callgraph_acyclic=True,unknown_intrinsics=0,write_intrinsics=0,
   declared_write_effect_not_used_as_proof=True)

def symbolic_query_paths(raw):
 d=parse_body(raw);need(d["name"]==QUERY and d["formal"]==[("s","mutbuf"),("node","u64")]and d["returns"]==["u64"],"complete current query ABI")
 S=["argument","s"];N=["argument","node"];P=["result","pointer"]
 labels={"gradient_leaf_state_r53_v1":"leaf","tracked_gradient_value_r54_v1":"tracked","scanad3845_gradient":"gradient",CHAIN:"chain"}
 pending=[(d["entry"],[S,N],[],[])];answers=[];visits=0
 while pending:
  block,values,conditions,calls=pending.pop();visits+=1;need(visits<32,"finite complete query CFG")
  row=d["blocks"][block];need(len(values)==len(row["params"]),"symbolic block ABI")
  env=dict(zip([n for n,t in row["params"]],values));transferred=False
  def values_of(s):return[env[n]for n in s.split(",")]if s else[]
  for line in row["lines"]:
   a=re.fullmatch(r"(\w+):(\w+) = ([\w.]+)\(([^)]*)\)(?: (.*))?",line)
   if a:
    n,t,op,av,attrs=a.groups();v=values_of(av)
    if op=="const":value=["constant",json.loads(attrs)["value"]]
    elif op=="call":
     target=json.loads(attrs)["function"];calls=calls+[[target,v]]
     if target in labels:
      expected=[S,N,["constant",0]]if target=="scanad3845_gradient"else[S,N]
      need(v==expected,"every current helper argument is preserved")
      value=["result",labels[target]]
     elif target=="dptr":need(v==[S,N],"same descriptor node");value=P
     elif target=="getw":
      need(v[0]==S,"same source buffer")
      if v[1]==P:value=["result","rank"]
      else:
       need(v[1]==["int.add.wrap",P,["constant",576]],"exact wrapped dtype address")
       value=["result","dtype"]
     else:raise AssertionError("unexpected current query callee")
    else:
     need(attrs is None and op in("compare.eq","compare.gt","bool.and","bool.or","int.add.wrap"),"only original pure query operations")
     value=[op,*v]
    env[n]=value;continue
   a=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
   if a:
    condition=env[a[1]]
    pending.append((a[4],values_of(a[5]),conditions+[[condition,False]],calls))
    pending.append((a[2],values_of(a[3]),conditions+[[condition,True]],calls));transferred=True;break
   a=re.fullmatch(r"jump (\w+)\(([^)]*)\)",line)
   if a:pending.append((a[1],values_of(a[2]),conditions,calls));transferred=True;break
   a=re.fullmatch(r"ret\(([^)]*)\)",line)
   need(a is not None,"complete query symbolic terminator")
   rv=values_of(a[1]);need(len(rv)==1,"one complete return")
   answers.append(dict(conditions=conditions,calls=calls,value=rv[0]));transferred=True;break
  need(transferred,"complete symbolic block exit")
 return sorted(answers,key=lambda r:enc(r))
def expected_query_paths():
 S=["argument","s"];N=["argument","node"];P=["result","pointer"];one=["constant",1]
 leaf=["compare.eq",["result","leaf"],one];tracked=["compare.eq",["result","tracked"],one];gradient=["compare.eq",["result","gradient"],one]
 family=["bool.or",["compare.eq",["result","dtype"],["constant",5]],["compare.eq",["result","dtype"],["constant",6]]]
 scope=["bool.and",["compare.gt",["result","rank"],["constant",4]],family]
 l=[["gradient_leaf_state_r53_v1",[S,N]]];t=l+[["tracked_gradient_value_r54_v1",[S,N]]]
 g=t+[["scanad3845_gradient",[S,N,["constant",0]]]]
 h=g+[["dptr",[S,N]],["getw",[S,P]],["getw",[S,["int.add.wrap",P,["constant",576]]]]]
 chain=[[CHAIN,[S,N]]]
 rows=[
  dict(conditions=[[leaf,True]],calls=l,value=one),
  dict(conditions=[[leaf,False],[tracked,True]],calls=t,value=one),
  dict(conditions=[[leaf,False],[tracked,False],[gradient,False]],calls=g+chain,value=["result","chain"]),
  dict(conditions=[[leaf,False],[tracked,False],[gradient,True],[scope,True]],calls=h,value=one),
  dict(conditions=[[leaf,False],[tracked,False],[gradient,True],[scope,False]],calls=h+chain,value=["result","chain"])]
 return sorted(rows,key=lambda r:enc(r))
def check_query_control(raw):
 actual=symbolic_query_paths(raw);need(actual==expected_query_paths(),"all five complete current query paths, guards, arguments and call order")
 return actual
def chain_return_contract(raw):
 d=parse_body(raw);need(d["name"]==CHAIN,"actual delegated chain")
 returned=[]
 for bn,row in d["blocks"].items():
  constants={}
  for line in row["lines"]:
   c=re.fullmatch(r"(\w+):u64 = const\(\) (\{.*\})",line)
   if c:constants[c[1]]=json.loads(c[2])["value"]
   r=re.fullmatch(r"ret\((\w+)\)",line)
   if r:
    need(r[1]in constants and constants[r[1]]in(0,1),"every terminating original chain path returns literal zero or one")
    returned.append(dict(block=bn,value=constants[r[1]]))
 need(returned==[dict(block="yes",value=1),dict(block="no",value=0)],"both whole delegated chain terminal blocks")
 return dict(whole_function=dict(pin(raw),whole_utf8=raw.decode()),all_normal_return_values=[0,1],terminal_blocks=returned,
             termination_not_claimed=True,legacy_external_no_mutation_and_normal_completion_assumption_retained=True)
def derive_binding(old_definitions,current_definitions,physical_raw,semantic_raw,model_raw,spec_raw,vm_raw):
 for key,raw in(("model",model_raw),("spec",spec_raw),("vm",vm_raw)):need(pin(raw)==PINS[key],"whole original getter "+key)
 spec=json.loads(spec_raw);old_getter=spec["after"]["whole_utf8"].encode()
 need(old_definitions[TARGET]==old_getter,"old complete getter is the original actual spec endpoint")
 old_call=b'{"function":"scanad3845_chain"}';new_call=b'{"function":"gradient_query_state_r53_v1"}'
 actual=once(old_getter,old_call,new_call)
 need(pin(actual)==PINS["getter"]and current_definitions[TARGET]==actual
      and body_from_runtime(physical_raw,TARGET)==actual,"entire actual current getter in semantic and physical source")
 for name,key in((QUERY,"query"),(CHAIN,"chain")):
  need(pin(current_definitions[name])==PINS[key]and body_from_runtime(physical_raw,name)==current_definitions[name],"complete actual query or chain source")
 need(old_definitions[CHAIN]==current_definitions[CHAIN],"original delegated chain complete body retained")
 physical={};todo=list(ROOTS)
 while todo:
  n=todo.pop()
  if n in physical:continue
  raw=body_from_runtime(physical_raw,n);physical[n]=raw
  todo.extend(re.findall(rb'"function":"(\w+)"',raw))
  todo=[x.decode()if type(x)is bytes else x for x in todo]
 physical_proof=readonly_closure(physical,ROOTS);semantic_proof=readonly_closure(current_definitions,ROOTS)
 need(physical_proof["function_count"]==36 and physical_proof["total_function_bytes"]==162604,"complete actual physical added-check closure")
 query_paths=check_query_control(current_definitions[QUERY]);chain=chain_return_contract(current_definitions[CHAIN])
 original_before=spec["before"]["whole_utf8"].encode();derived=copy.deepcopy(spec)
 derived["schema"]="r54.c8fd.current-getter-bounded-spec.v1"
 derived["historical_source_rows"]={k:derived.pop(k)for k in("source_index","runtime","owner")}
 derived["current_physical_runtime"]=pin(physical_raw);derived["current_semantic_runtime"]=pin(semantic_raw)
 derived["synthetic_before"]="Only reverse the original integer dtype-select edit; keep the current query helper call."
 body_edits=[]
 for key in("before","after"):
  before=spec[key]["whole_utf8"].encode();after=once(before,old_call,new_call)
  need(pin(before)=={k:spec[key][k]for k in("bytes","sha256")},"complete original getter spec endpoint")
  derived[key]=dict(pin(after),whole_utf8=after.decode())
  body_edits.append(dict(endpoint=key,before=dict(pin(before),whole_utf8=before.decode()),after=derived[key],
                        complete_forward_inverse=True))
 edit=spec["exact_edits"][0]
 need(len(spec["exact_edits"])==1 and once(derived["before"]["whole_utf8"].encode(),edit["before"].encode(),edit["after"].encode())==actual,
      "entire original select-block change retained under current dispatch")
 adapted_model=once(model_raw,b'"scanad3845_chain":int(m==1)',b'"gradient_query_state_r53_v1":int(m==1)')
 relation=dict(schema="r54.c8fd.complete-current-getter-source-contract.v1",
   original_verifier=dict(pin(model_raw),whole_utf8=model_raw.decode()),
   current_bounded_verifier=dict(pin(adapted_model),whole_utf8=adapted_model.decode()),
   complete_verifier_one_key_inverse=True,original_spec=dict(pin(spec_raw),whole_utf8=spec_raw.decode()),
   current_spec=dict(pin(enc(derived)),whole_utf8=enc(derived).decode()),whole_body_edits=body_edits,
   complete_current_getter=dict(pin(actual),whole_utf8=actual.decode()),
   current_query_helper=dict(pin(current_definitions[QUERY]),whole_utf8=current_definitions[QUERY].decode()),
   all_five_symbolic_query_paths=query_paths,delegated_original_chain=chain,
   physical_additional_readonly_closure=physical_proof,semantic_additional_readonly_closure=semantic_proof,
   current_physical_runtime=pin(physical_raw),current_semantic_runtime=pin(semantic_raw),
   scope=dict(original_4640_states_and3_mutants_preserved=True,
      new_successes_return_exact_one_without_writing=True,failed_new_checks_delegate_same_chain_arguments_and_state=True,
      inherited_chain_normal_completion_no_mutation_contract_explicit=True,new_reads_may_trap_and_are_not_hidden=True,
      whole_helper_equivalence_to_old_chain_claimed=False,normal_return_values=[0,1],
      opaque_mode_parameter_classifies_selected_route_not_full_heap=True,full_Owner_or_native_execution_claimed=False))
 return dict(model=adapted_model,spec=enc(derived),relation=relation,query=current_definitions[QUERY])

def helper_controls(binding,vm_raw):
 V=module("_current_getter_original_vm",vm_raw);raw=binding["query"];body=raw.decode();MASK=(1<<64)-1
 states=set(itertools.product((0,1,MASK),repeat=3))
 cases={(a,b,c,r,d,k,p)for a,b,c in states for r in(4,5)for d in(5,6,7)for k in(0,1)for p in(10000,MASK-575)}
 for r in(0,1,64,65,MASK):cases.add((0,0,1,r,5,0,10000))
 for d in(0,4,MASK):cases.add((0,0,1,5,d,0,10000))
 for i in range(3):
  s=[0,0,0,5,5,0,10000];s[i]=2;cases.add(tuple(s))
 class InjectedReadFailure(Exception):pass
 def run(st,at=None,program=body):
  leaf,tracked,gradient,rank,dtype,chain,pointer=st
  memory={pointer:rank,(pointer+576)&MASK:dtype};saved=dict(memory);callbacks=[]
  def ext(name,args):
   callbacks.append([name,list(args)])
   if at is not None and len(callbacks)==at:raise InjectedReadFailure()
   if name=="gradient_leaf_state_r53_v1":need(args==["s",11],"leaf arguments");return leaf
   if name=="tracked_gradient_value_r54_v1":need(args==["s",11],"tracked arguments");return tracked
   if name=="scanad3845_gradient":need(args==["s",11,0],"gradient arguments");return gradient
   if name=="dptr":need(args==["s",11],"descriptor arguments");return pointer
   if name=="getw":need(args[0]=="s"and args[1]in memory,"complete query read address");return memory[args[1]]
   need(name==CHAIN and args==["s",11],"original delegated chain arguments");return chain
  vm=V.VM(program,ext)
  try:
   answer=vm.run(["s",11]);need(at is None,"injected failure was reached")
   need(memory==saved and vm.calls==callbacks,"no synthetic memory changes and entire real VM call trace")
   return answer
  except InjectedReadFailure:
   need(at is not None and len(callbacks)==at and vm.calls==callbacks and memory==saved,"complete trap prefix and no hidden fallback")
   return dict(injected_failure_call=at,calls=callbacks,memory_unchanged=True)
 records=[];prefixes={}
 for st in sorted(cases):
  result=run(st);leaf,tracked,gradient,rank,dtype,chain,pointer=st
  selected=leaf==1 or tracked==1 or gradient==1 and rank>4 and dtype in(5,6)
  need(result["value"]==(1 if selected else chain)and result["value"]in(0,1),"complete current helper normal-return predicate")
  records.append(dict(state=list(st),result=result,extra_success=selected))
  for i in range(1,len(result["calls"])+1):
   key=enc(result["calls"][:i])
   if key not in prefixes:prefixes[key]=(st,i,result["calls"][:i])
 traps=[]
 for key,(st,index,prefix)in sorted(prefixes.items()):
  got=run(st,index);need(got["calls"]==prefix,"every actual call failure prefix unchanged")
  traps.append(dict(state=list(st),call=index,expected_calls=prefix,result=got))
 symbolic=check_query_control(raw)
 mutants=[
  ("returned_two",b'  result:u64 = const() {"value":1}',b'  result:u64 = const() {"value":2}'),
  ("non_one_leaf",b"  accepted:bool = compare.eq(leaf,one)",b"  accepted:bool = compare.gt(leaf,one)"),
  ("non_one_tracked",b"  value_valid:bool = compare.eq(value,value_one)",b"  value_valid:bool = compare.gt(value,value_one)"),
  ("non_one_gradient",b"  hqcomplete:bool = compare.eq(hqvalue,hqone)",b"  hqcomplete:bool = compare.gt(hqvalue,hqone)"),
  ("rank_four",b"  vqhigh:bool = compare.gt(vqrank,vqfour)",b"  vqhigh:bool = compare.ge(vqrank,vqfour)"),
  ("drop_bfloat",b"  vqfamily:bool = bool.or(vqhalf,vqbfloat)",b"  vqfamily:bool = bool.or(vqhalf,vqhalf)"),
  ("admit_complex",b'  vqsix:u64 = const() {"value":6}',b'  vqsix:u64 = const() {"value":7}'),
  ("dtype_address",b'  vqtypeoff:u64 = const() {"value":576}',b'  vqtypeoff:u64 = const() {"value":575}'),
  ("gradient_shortcut",b"  branch hqcomplete r54_half_query_scope(hqs,hqn) active(hqs,hqn)",b"  branch hqcomplete yes() active(hqs,hqn)"),
  ("lost_legacy_fallback",b"  ret(chain)",b"  ret(active_node)"),
 ]
 negative=[]
 for name,before,after in mutants:
  changed=once(raw,before,after);failure=None
  try:check_query_control(changed)
  except (AssertionError,KeyError)as e:failure=dict(type=type(e).__name__,message=str(e))
  need(failure is not None,"actual complete symbolic query mutant refused "+name)
  negative.append(dict(name=name,whole_original=pin(raw),whole_mutant=dict(pin(changed),whole_utf8=changed.decode()),exact_edit=dict(before=before.decode(),after=after.decode()),rejection=failure))
 chain=binding["relation"]["delegated_original_chain"]["whole_function"]["whole_utf8"].encode()
 bad_chain=once(chain,b'  a11:u64 = const() {"value":1}',b'  a11:u64 = const() {"value":2}')
 try:chain_return_contract(bad_chain)
 except AssertionError as e:negative.append(dict(name="legacy_terminal_not_boolean",whole_mutant=dict(pin(bad_chain),whole_utf8=bad_chain.decode()),rejection=str(e)))
 else:raise AssertionError("legacy return-domain mutant accepted")
 physical={r["function"]:r["whole_utf8"].encode()for r in binding["relation"]["physical_additional_readonly_closure"]["functions"]}
 load_row=binding["relation"]["physical_additional_readonly_closure"]["only_buffer_accesses"][0];name=load_row["function"]
 original=physical[name];changed=once(original,b" = buffer.load(",b" = buffer.store(");physical[name]=changed
 try:readonly_closure(physical,ROOTS)
 except AssertionError as e:negative.append(dict(name="new_memory_write",function=name,whole_mutant=dict(pin(changed),whole_utf8=changed.decode()),rejection=str(e)))
 else:raise AssertionError("new write intrinsic accepted")
 need(len(negative)==12,"all twelve current getter helper contract rejections")
 return dict(schema="r54.c8fd.current-getter-helper-contract-controls.v1",
   original_VM=pin(vm_raw),complete_five_path_symbolic_proof=symbolic,
   complete_current_helper_states=records,complete_actual_call_failure_prefixes=traps,
   negative_controls=negative,normal_state_count=len(records),failure_prefix_count=len(traps),
   helper_execution_uses_bounded_leaf_tracked_gradient_and_original_chain_returns=True,
   necessary_current_additional_callee_bodies_are_independently_closed_readonly=True,
   descriptor_scenarios_are_cut_inputs_not_actual_Owner_heaps=True,
   whole_current_helper_not_equated_to_old_chain=True,full_SOURCE_or_native_qualification=False)

def verify(binding,vm_raw,original_result):
 need(pin(vm_raw)==PINS["vm"],"same complete original VM")
 need(type(original_result)is dict and set(original_result)=={"states","mutations","external_callees_are_bounded_contracts","Owner_execution_claimed"},
      "entire original getter result schema")
 need(len(original_result["states"])==4640 and len(original_result["mutations"])==3
      and original_result["external_callees_are_bounded_contracts"]is True and original_result["Owner_execution_claimed"]is False,
      "complete original bounded getter population")
 Current=module("_current_getter_same_full_population",binding["model"])
 result=Current.verify(binding["spec"].decode(),vm_raw.decode())
 need(len(result["states"])==4640 and len(result["mutations"])==3,"same actual current bounded population")
 normalized=copy.deepcopy(result);changes=[]
 def relation(now,old,path=()):
  need(type(now)is type(old),"exact complete getter result type")
  if type(now)is dict:
   need(set(now)==set(old),"all getter result fields retained")
   for k in now:relation(now[k],old[k],path+(k,))
  elif type(now)is list:
   need(len(now)==len(old),"all getter records retained")
   for i in range(len(now)):
    if type(now[i])is str and now[i]==QUERY and old[i]==CHAIN:
     need(len(path)>=2 and path[-2]=="calls"and type(path[-1])is int and i==0 and len(now)==2 and now[1]==old[1]==["s",11],
          "only the exact current getter call target in its full trace changes")
     changes.append(dict(path=list(path+(i,)),before=old[i],after=now[i],arguments=copy.deepcopy(now[1])))
     now[i]=old[i]
    else:relation(now[i],old[i],path+(i,))
  else:need(now==old,"every other original return, state, count and mutation field is identical")
 relation(normalized,original_result)
 need(changes and enc(normalized)==enc(original_result),"entire new 4640/3 result reconstructs the original whole result")
 forward=copy.deepcopy(original_result)
 for change in changes:
  target=forward
  for key in change["path"][:-1]:target=target[key]
  key=change["path"][-1];need(target[key]==change["before"],"exact forward trace preimage");target[key]=change["after"]
 need(enc(forward)==enc(result),"complete reverse trace replay reconstructs every current record")
 controls=helper_controls(binding,vm_raw)
 return dict(schema="r54.c8fd.original-and-current-complete-getter-relation.v1",
   original_complete_result=original_result,current_complete_result=result,
   complete_current_source_and_contract=binding["relation"],all_record_call_target_changes=changes,
   current_helper_contract_controls=controls,original_result_pin=pin(enc(original_result)),
   current_result_pin=pin(enc(result)),normalized_original_pin=pin(enc(normalized)),
   all_original4640_states_and3_mutants_executed_again=True,
   current4640_states_and3_mutants_executed=True,
   complete_forward_and_inverse=True,no_original_result_record_or_threshold_changed=True,
   source_and_opaque_contract_relation_only=True,whole_helper_semantics_equal_claimed=False,
   full_Owner_or_native_execution_claimed=False)
