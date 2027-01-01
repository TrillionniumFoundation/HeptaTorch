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

def ci_readonly_closure(definitions,roots):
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
      need(not ts and t in("u64","bool")and re.fullmatch(r'\{"value":(?:0|[1-9]\d*|true|false)\}',attrs or""),"pure typed u64 or bool literal")
      v=json.loads(attrs)["value"];need((t=="u64"and type(v)is int and 0<=v<(1<<64))or(t=="bool"and type(v)is bool),"exact typed constant domain");rt=t
     elif op=="int.cast":
      need(attrs=='{"mode":"wrap"}'and len(ts)==1 and ts[0]in integer and t in integer,"pure integer cast");rt=t
     else:
      need(attrs is None,"no hidden pure operation attributes")
      if re.fullmatch(r"compare\.(eq|ne|lt|le|gt|ge)",op):
       need(len(ts)==2 and ts[0]==ts[1]and(ts[0]in integer or op in("compare.eq","compare.ne")and ts[0]=="bool"),"pure comparison");rt="bool"
      elif op in("bool.and","bool.or"):need(ts==["bool","bool"],"pure Boolean operation");rt="bool"
      elif op in("bit.and","bit.or","int.add.wrap","int.sub.wrap","int.mul.wrap","int.add.checked","int.mul.checked","int.div.checked","int.rem.checked","int.shl.checked","int.shr.checked"):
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

# Current147 binding extends the complete original contract above.
# A selected copy54 path can publish/acquire a public reference.  It is not
# included in the read-only closure and is not equated with the old fallback.
CI147_PINS={
 "original_contract":{"bytes":26969,"sha256":"552c3fe36bd3c98a17e308b5e9b163191030206e1f49df043a719670d5b60d30"},
 "previous_physical":{"bytes":15711275,"sha256":"1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755"},
 "previous_semantic":{"bytes":15727498,"sha256":"d69640eab3b96bce0aa8ccb3cf5982c297485d90b451de8384590b298fcf4f12"},
 "physical":{"bytes":15697409,"sha256":"38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6"},
 "semantic":{"bytes":15713632,"sha256":"45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c"},
 "source_relation":{"bytes":5854320,"sha256":"9e9343ad024be2db2105ccaef2f1b25040852469e2e059dca33c47801babdc5f"},
 "getter":{"bytes":9749,"sha256":"b914dc529b59f5136609c2be27e534ac6b9928cbd472c5840eabad9db768e368"}}

def ci_complete_definitions(raw):
 starts=list(re.finditer(rb"(?m)^fn (\w+)\(",raw));result={}
 for i,m in enumerate(starts):
  start=m.start();line_end=raw.find(b"\n",start);need(line_end>=0,"complete function header")
  if b" external()"in raw[start:line_end]:continue
  end=raw.find(b"\nend\n",line_end)
  need(end>=0 and(i+1==len(starts)or end<starts[i+1].start()),"entire framed HIA function")
  name=m[1].decode();need(name not in result,"unique complete definition");result[name]=raw[start:end+5]
 return result

def ci_whole_step(raw,before,after,label):
 result=once(raw,before,after)
 return result,dict(label=label,before=dict(pin(raw),whole_utf8=raw.decode()),
  after=dict(pin(result),whole_utf8=result.decode()),edit=dict(before=before.decode(),after=after.decode()),
  complete_forward_inverse=True)

def derive_binding_current147(old_definitions,current_definitions,physical_raw,semantic_raw,model_raw,spec_raw,vm_raw,bridge):
 need(type(bridge)is dict and set(bridge)=={"previous_current_definitions","previous_physical_raw","previous_semantic_raw","current_source_relation_raw","original_contract_raw"},"complete explicit Getter147 bridge")
 for key,raw in(("original_contract",bridge["original_contract_raw"]),("previous_physical",bridge["previous_physical_raw"]),
   ("previous_semantic",bridge["previous_semantic_raw"]),("physical",physical_raw),("semantic",semantic_raw),
   ("source_relation",bridge["current_source_relation_raw"])):
  need(type(raw)is bytes and pin(raw)==CI147_PINS[key],"whole current Getter147 input "+key)
 prior_defs=bridge["previous_current_definitions"]
 need(prior_defs==ci_complete_definitions(bridge["previous_semantic_raw"]),"all previous semantic definitions")
 need(current_definitions==ci_complete_definitions(semantic_raw)and len(current_definitions)==4470,"all current4470 semantic definitions")
 previous=derive_binding(old_definitions,prior_defs,bridge["previous_physical_raw"],bridge["previous_semantic_raw"],model_raw,spec_raw,vm_raw)
 actual=current_definitions[TARGET];prior=prior_defs[TARGET]
 need(pin(actual)==CI147_PINS["getter"]and actual==body_from_runtime(physical_raw,TARGET),"whole current9749 getter in both source domains")
 need(prior==previous["relation"]["complete_current_getter"]["whole_utf8"].encode(),"exact original5245 current endpoint")
 edge_before=b"  branch strided_ok strided_get(ss,sn) previous(ss,sh)"
 edge_after=b"  branch strided_ok strided_get(ss,sn) copy54_select(ss,sh,sn)"
 x,edge_inverse=ci_whole_step(prior,edge_before,edge_after,"only original strided false edge selects copy54")
 marker=b"block copy54_select(";need(actual.count(marker)==1 and actual.endswith(b"end\n"),"whole unique copy54 extension")
 extension=actual[actual.index(marker):-4]
 x,append_inverse=ci_whole_step(x,b"end\n",extension+b"end\n","entire copy54 CFG appended")
 need(x==actual,"all original getter instructions retained outside the one explicit edge")
 for name,key in((QUERY,"query"),(CHAIN,"chain")):
  need(current_definitions[name]==prior_defs[name]and pin(current_definitions[name])==PINS[key]
   and body_from_runtime(physical_raw,name)==current_definitions[name],"unchanged whole query/chain "+name)
 physical_defs=ci_complete_definitions(physical_raw)
 current_proofs={"physical":ci_readonly_closure(physical_defs,ROOTS),"semantic":ci_readonly_closure(current_definitions,ROOTS)}
 changed={}
 for domain,total in(("physical",161893),("semantic",162534)):
  proof=current_proofs[domain];old=previous["relation"][domain+"_additional_readonly_closure"]
  need(proof["function_count"]==36 and proof["total_function_bytes"]==total,"whole current36 "+domain+" readonly closure")
  a={r["function"]:r for r in old["functions"]};b={r["function"]:r for r in proof["functions"]}
  need(set(a)==set(b),"same complete36 readonly callee population")
  names=sorted(n for n in a if a[n]["whole_utf8"]!=b[n]["whole_utf8"])
  need(names==["ranknf64suffix_geometry","scanad3845_basic"],"only two exact current readonly bodies changed")
  changed[domain]=[dict(function=n,before=a[n],after=b[n])for n in names]
  need(proof["all_operations"].get("int.add.checked")==1 and proof["all_operations"].get("int.mul.checked")==1,"exact checked arithmetic occurrence counts")
 derived=json.loads(previous["spec"]);derived["schema"]="heptatorch.current110.getter147.bounded-spec.v1"
 derived["current_physical_runtime"]=pin(physical_raw);derived["current_semantic_runtime"]=pin(semantic_raw)
 derived["explicit_kind_zero_embedding"]={"descriptor_offset":40,"value":0,"scope":"Original route-classification population only; copy-kind43 is checked separately."}
 edit=derived["exact_edits"][0]
 synthetic_before=once(actual,edit["after"].encode(),edit["before"].encode())
 need(once(synthetic_before,edit["before"].encode(),edit["after"].encode())==actual,"entire original integer dtype edit retained")
 derived["before"]=dict(pin(synthetic_before),whole_utf8=synthetic_before.decode())
 derived["after"]=dict(pin(actual),whole_utf8=actual.decode())
 model,model_inverse=ci_whole_step(previous["model"],b"10360:b,0:e};saved=dict(mem)",b"10360:b,10040:0,0:e};saved=dict(mem)","explicit zero kind in original4640 route-classification memory")
 need(once(model,b"10360:b,10040:0,0:e};saved=dict(mem)",b"10360:b,0:e};saved=dict(mem)")==previous["model"],"whole original matrix code remains")
 relation=dict(schema="heptatorch.current110.getter147.source-contract.v1",
  original_contract=CI147_PINS["original_contract"],previous_source_contract=previous["relation"],
  previous_physical=CI147_PINS["previous_physical"],previous_semantic=CI147_PINS["previous_semantic"],
  current_physical=pin(physical_raw),current_semantic=pin(semantic_raw),complete_source_relation=pin(bridge["current_source_relation_raw"]),
  complete_getter=dict(pin(actual),whole_utf8=actual.decode()),whole_getter_forward_inverse=[edge_inverse,append_inverse],
  current_model=dict(pin(model),whole_utf8=model.decode()),whole_model_forward_inverse=model_inverse,
  current_spec=dict(pin(enc(derived)),whole_utf8=enc(derived).decode()),current_readonly_closures=current_proofs,
  complete_readonly_body_changes=changed,query_paths=check_query_control(current_definitions[QUERY]),
  delegated_chain=chain_return_contract(current_definitions[CHAIN]),
  scope=dict(original4640_and3_retained=True,zero_kind_embedding_explicit=True,
   copy54_branch_may_publish_or_acquire=True,whole_getter_readonly_claimed=False,
   new_copy54_body_equated_with_old_fallback=False,full_heap_or_native_qualification=False))
 return dict(model=model,spec=enc(derived),relation=relation,query=current_definitions[QUERY],previous_binding=previous)

def ci_trace_relation(current,previous):
 need(set(current)==set(previous)=={"states","mutations","external_callees_are_bounded_contracts","Owner_execution_claimed"},"whole matrix result schema")
 need(len(current["states"])==len(previous["states"])==4640 and len(current["mutations"])==len(previous["mutations"])==3,"whole original populations")
 changes=[]
 def pair(now,old,state,path):
  need(type(now)is dict and set(now)==set(old)=={"value","calls"}and now["value"]==old["value"],"same complete route return")
  a=old["calls"];b=now["calls"];tail=["scanad3845_previous_gradient_get_public",["s",101]]
  expected=a
  if a and a[-1]==tail:
   extra=[["dptr",["s",11]],["getw",["s",10000]]]
   if 4<state[1]<=64:extra.append(["getw",["s",10040]])
   expected=a[:-1]+extra+[tail]
  need(b==expected,"exact current fallback read sequence and original call order")
  if a!=b:changes.append(dict(path=list(path+("calls",)),before=copy.deepcopy(a),after=copy.deepcopy(b),state=list(state)))
 for i,(now,old)in enumerate(zip(current["states"],previous["states"])):
  need(type(now)is list and len(now)==len(old)==4 and now[0]==old[0]and now[3]==old[3],"every exact original getter state and classification")
  pair(now[1],old[1],now[0],("states",i,1));pair(now[2],old[2],now[0],("states",i,2))
 for i,(now,old)in enumerate(zip(current["mutations"],previous["mutations"])):
  need(set(now)==set(old)=={"name","state","rejected","mutant","required"},"whole original mutation schema")
  need(all(now[k]==old[k]for k in("name","state","rejected")),"all original mutation witnesses retained")
  for k in("mutant","required"):pair(now[k],old[k],now["state"],("mutations",i,k))
 normalized=copy.deepcopy(current);forward=copy.deepcopy(previous)
 def assign(obj,path,expected,replacement):
  for k in path[:-1]:obj=obj[k]
  need(obj[path[-1]]==expected,"whole trace inverse exact preimage");obj[path[-1]]=copy.deepcopy(replacement)
 for r in changes:
  assign(normalized,r["path"],r["after"],r["before"]);assign(forward,r["path"],r["before"],r["after"])
 need(changes and enc(normalized)==enc(previous)and enc(forward)==enc(current),"every current result byte reconstructs the prior whole result and back")
 return dict(complete_trace_changes=changes,previous_result=pin(enc(previous)),current_result=pin(enc(current)),
  normalized_previous=pin(enc(normalized)),complete_forward_inverse=True,all_original_result_fields_compared=True)

def ci_copy54_controls(binding,vm_raw):
 V=module("_current147_original_vm",vm_raw);raw=binding["relation"]["complete_getter"]["whole_utf8"].encode();body=raw.decode();MAX=(1<<64)-1
 # Fields are explicit bounded external-contract inputs, never asserted to be
 # reachable full Owner heaps.  Every callback and memory effect is retained.
 fields=("dtype","rank","kind","error_before","graph_result","error_after_graph","gradient","gradient_result","gradient_error","requires","refs","public_count")
 base=(0,5,43,0,2,0,12,1,0,0,1,0)
 variations=[{}, {"public_count":1},{"public_count":MAX},{"error_before":1},{"error_before":MAX},
  {"graph_result":0},{"graph_result":1},{"graph_result":3},{"graph_result":MAX},
  {"error_after_graph":1},{"error_after_graph":MAX},{"gradient":0},
  {"gradient_result":0},{"gradient_result":2},{"gradient_result":MAX},
  {"requires":1},{"requires":MAX},{"refs":0},{"refs":2},{"refs":MAX},
  {"gradient_result":0,"gradient_error":7},{"error_before":7,"graph_result":0,"error_after_graph":9}]
 cases=set()
 for dtype,rank,kind,changes in itertools.product((0,4,5,6,13),(0,4,5,64,65,MAX),(0,42,43,44),variations):
  row=dict(zip(fields,base));row.update(changes);row.update(dtype=dtype,rank=rank,kind=kind);cases.add(tuple(row[k]for k in fields))
 def expected(st):
  q=dict(zip(fields,st));error=q["error_before"];result=401;route="legacy";calls=[]
  if 4<q["rank"]<=64 and q["kind"]==43 and q["dtype"]in(0,4):
   calls.append("normalization_cast_graph_r46_v1");error=q["error_after_graph"]
   if q["graph_result"]!=2 or q["error_before"]!=0 or error!=0:
    error=q["error_before"];calls.append("putw")
   elif q["gradient"]==0:result=0;route="empty"
   else:
    calls.append("ranknmmad3128_gradient");error=q["gradient_error"]
    if q["gradient_result"]!=1 or q["requires"]!=0 or q["refs"]!=1:error=0;calls.append("putw")
    else:
     calls.append("native_softmin_protocol_public_count")
     if q["public_count"]==0:route="publish";result=501;calls.append("ranknmmad3128_publish")
     else:route="acquire";result=502;calls.append("native_softmin_protocol_public_acquire")
  return dict(value=result,error=error,route=route,copy_calls=calls)
 def run(st,program=body):
  q=dict(zip(fields,st));memory={0:q["error_before"],10000:q["rank"],10576:q["dtype"],10040:q["kind"],10384:q["gradient"],20032:q["requires"],20400:q["refs"],20200:77};before=dict(memory)
  callbacks=[]
  def ext(name,a):
   callbacks.append([name,list(a)])
   if name=="rankn_previous_public_node":need(a==["s",101],"same public handle");return 11
   if name=="dptr":need(a[0]=="s"and a[1]in(11,12),"declared descriptor node");return{11:10000,12:20000}[a[1]]
   if name=="getw":need(a[0]=="s"and a[1]in memory,"complete explicit descriptor read");return memory[a[1]]
   if name in(QUERY,"r41_selfmul_valid","stridedretain60025_view_valid"):
    need(a==["s",11],"original classifiers arguments");return 0
   if name=="scanad3845_previous_gradient_get_public":need(a==["s",101],"original fallback handle");return 401
   if name=="normalization_cast_graph_r46_v1":
    need(a==["s",11],"entire copy graph validation arguments");memory[0]=q["error_after_graph"];return q["graph_result"]
   if name=="putw":need(len(a)==3 and a[:2]==["s",0],"only explicit error word restoration");memory[0]=a[2];return 0
   if name=="ranknmmad3128_gradient":
    need(a==["s",12,0],"complete gradient validation arguments");memory[0]=q["gradient_error"];return q["gradient_result"]
   if name=="native_softmin_protocol_public_count":need(a==[77],"same complete binding word");return q["public_count"]
   if name=="ranknmmad3128_publish":need(a==["s",12],"same gradient publication arguments");return 501
   if name=="native_softmin_protocol_public_acquire":need(a==["s",12,1],"same one-reference acquisition arguments");return 502
   raise AssertionError("unmodelled copy54 callee "+name)
  vm=V.VM(program,ext);answer=vm.run(["s",101]);need(answer["calls"]==callbacks==vm.calls,"all real original VM callback records")
  return dict(result=answer,memory_before=before,memory_after=dict(memory))
 def check(st,got):
  e=expected(st);need(got["result"]["value"]==e["value"]and got["memory_after"][0]==e["error"],"complete copy54 route and error restoration")
  need({k:v for k,v in got["memory_before"].items()if k!=0}=={k:v for k,v in got["memory_after"].items()if k!=0},"all other bounded descriptor cells retained")
  relevant={"normalization_cast_graph_r46_v1","putw","ranknmmad3128_gradient","native_softmin_protocol_public_count","ranknmmad3128_publish","native_softmin_protocol_public_acquire"}
  need([c[0]for c in got["result"]["calls"]if c[0]in relevant]==e["copy_calls"],"all selected branch calls in exact original order")
  fallback=[c for c in got["result"]["calls"]if c[0]=="scanad3845_previous_gradient_get_public"]
  need(fallback==([["scanad3845_previous_gradient_get_public",["s",101]]]if e["route"]=="legacy"else[]),"no unexpected fallback after selected copy54 branch")
  return e
 records=[];counts={}
 for st in sorted(cases):
  got=run(st);oracle=check(st,got);counts[oracle["route"]]=counts.get(oracle["route"],0)+1
  records.append(dict(state=dict(zip(fields,st)),expected=oracle,actual=got))
 def witness(**changes):
  d=dict(zip(fields,base));d.update(changes);return tuple(d[k]for k in fields)
 mutants=[
  ("rank_lower",b"c54high:bool = compare.gt(c54rank,c54four)",b"c54high:bool = compare.ge(c54rank,c54four)",witness(rank=4)),
  ("rank_upper",b"c54bounded:bool = compare.le(c54rank,c54sixtyfour)",b"c54bounded:bool = compare.lt(c54rank,c54sixtyfour)",witness(rank=64)),
  ("copy_kind",b'c54tag:u64 = const() {"value":43}',b'c54tag:u64 = const() {"value":42}',witness()),
  ("f32_dtype",b"c54f32:bool = compare.eq(c54dv,c54dz)",b"c54f32:bool = compare.eq(c54dv,c54dfour)",witness()),
  ("f64_dtype",b"c54f64:bool = compare.eq(c54dv,c54dfour)",b"c54f64:bool = compare.eq(c54dv,c54dz)",witness(dtype=4)),
  ("graph_exact_two",b"c54valid:bool = compare.eq(c54graph,c54two)",b"c54valid:bool = compare.ge(c54graph,c54two)",witness(graph_result=3)),
  ("original_error",b"c54clean_before:bool = compare.eq(c54before,c54gz)",b'c54clean_before:bool = const() {"value":true}',witness(error_before=1)),
  ("graph_error",b"c54clean_after:bool = compare.eq(c54after,c54gz)",b'c54clean_after:bool = const() {"value":true}',witness(error_after_graph=1)),
  ("empty_gradient",b"c54qempty:bool = compare.eq(c54qg,c54qzero)",b'c54qempty:bool = const() {"value":false}',witness(gradient=0)),
  ("gradient_exact_one",b"c54vvalid:bool = compare.eq(c54vwhole,c54vone)",b"c54vvalid:bool = compare.ge(c54vwhole,c54vone)",witness(gradient_result=2)),
  ("plain_gradient",b"c54pplain:bool = compare.eq(c54preq,c54pzero)",b'c54pplain:bool = const() {"value":true}',witness(requires=1)),
  ("single_reference",b"c54psingle:bool = compare.eq(c54prefs,c54pone)",b"c54psingle:bool = compare.ge(c54prefs,c54pone)",witness(refs=2)),
  ("restore_prior_error",b"call(c54rs,c54rz,c54error)",b"call(c54rs,c54rz,c54rz)",witness(error_before=7,graph_result=0,error_after_graph=9)),
  ("bound_reference",b"c54q_a16:bool = compare.eq(c54q_a14,c54q_a15)",b'c54q_a16:bool = const() {"value":true}',witness(public_count=1)),
  ("acquire_exactly_one",b'c54q_a18:u64 = const() {"value":1}',b'c54q_a18:u64 = const() {"value":2}',witness(public_count=1))]
 rejected=[]
 for name,before,after,st in mutants:
  changed=once(raw,before,after);failure=None;got=None
  try:got=run(st,changed.decode());check(st,got)
  except (AssertionError,KeyError)as e:failure=dict(type=type(e).__name__,message=str(e))
  need(failure is not None,"changed copy54 branch must violate its exact bounded witness "+name)
  rejected.append(dict(name=name,state=dict(zip(fields,st)),whole_mutant=dict(pin(changed),whole_utf8=changed.decode()),edit=dict(before=before.decode(),after=after.decode()),actual=got,rejection=failure))
 need(len(records)==2640 and len(rejected)==15 and set(counts)=={"legacy","empty","publish","acquire"},"complete declared copy54 matrix and guard refusals")
 return dict(schema="heptatorch.current110.getter147.copy54-bounded-controls.v1",original_VM=pin(vm_raw),complete_getter=pin(raw),
  fields=list(fields),states=records,counts=counts,negative_controls=rejected,
  descriptor_states_are_explicit_contract_cuts=True,graph_gradient_and_reference_callees_are_opaque=True,
  all_call_arguments_order_and_error_word_effects_observed=True,publication_or_acquisition_heap_effects_not_claimed=True,
  valid_Owner_heap_reachability_not_claimed=True,full_SOURCE_or_native_qualification=False)

def ci_checked_intrinsic_controls(binding,vm_raw):
 V=module("_current147_original_vm_arithmetic",vm_raw);MAX=(1<<64)-1;records=[]
 def body(op):return("fn checked_test(a:u64,b:u64) -> (u64) effects(trap) entry(start)\nblock start(a:u64,b:u64)\n  r:u64 = "+op+"(a,b)\n  ret(r)\nend\n").encode()
 def no_call(name,args):raise AssertionError("pure arithmetic cannot invoke an external callback")
 for op in("int.add.checked","int.mul.checked"):
  raw=body(op);proof=ci_readonly_closure({"checked_test":raw},("checked_test",))
  for a,b in((0,0),(0,MAX),(1,1),(1,MAX),(MAX,0),(MAX,1),(MAX,2),(MAX,MAX),(1<<32,1<<32),(MAX-1,1)):
   expected=a+b if op=="int.add.checked"else a*b;vm=V.VM(raw.decode(),no_call);got=None;failure=None
   try:got=vm.run([a,b])
   except AssertionError as e:failure=dict(type=type(e).__name__,message=str(e))
   need(vm.calls==[],"complete checked arithmetic is callback-free")
   if expected>MAX:need(failure is not None,"checked overflow is a trap")
   else:need(failure is None and got=={"value":expected,"calls":[]},"same complete checked arithmetic result")
   records.append(dict(operation=op,arguments=[a,b],expected_unbounded_integer=expected,overflow=expected>MAX,result=got,failure=failure,source=pin(raw)))
 negatives=[]
 physical={r["function"]:r["whole_utf8"].encode()for r in binding["relation"]["current_readonly_closures"]["physical"]["functions"]}
 load=binding["relation"]["current_readonly_closures"]["physical"]["only_buffer_accesses"][0];name=load["function"]
 changed=once(physical[name],b" = buffer.load(",b" = buffer.store(");bad=dict(physical);bad[name]=changed
 try:ci_readonly_closure(bad,ROOTS)
 except AssertionError as e:
  need("write or unreviewed intrinsic buffer.store"in str(e),"actual new closure reaches and rejects the inserted write")
  negatives.append(dict(name="current_closure_memory_write",function=name,whole_mutant=dict(pin(changed),whole_utf8=changed.decode()),rejection=str(e)))
 else:raise AssertionError("current memory write accepted")
 good=body("int.add.checked")
 for label,raw in(("unknown_intrinsic",good.replace(b"int.add.checked",b"int.unknown.checked")),
  ("checked_boolean_argument",good.replace(b"a:u64",b"a:bool")),
  ("boolean_in_u64_literal",b'fn literal() -> (u64) effects(trap) entry(start)\nblock start()\n  a:u64 = const() {"value":true}\n  ret(a)\nend\n'),
  ("integer_in_bool_literal",b'fn literal() -> (bool) effects(trap) entry(start)\nblock start()\n  a:bool = const() {"value":1}\n  ret(a)\nend\n')):
  name=parse_body(raw)["name"];failure=None
  try:ci_readonly_closure({name:raw},(name,))
  except AssertionError as e:failure=str(e)
  need(failure is not None,"exact new pure intrinsic type/domain refusal "+label)
  negatives.append(dict(name=label,whole_mutant=dict(pin(raw),whole_utf8=raw.decode()),rejection=failure))
 bool_rows=[]
 for value in("true","false"):
  raw=('fn literal() -> (bool) effects(trap) entry(start)\nblock start()\n  a:bool = const() {"value":'+value+'}\n  ret(a)\nend\n').encode()
  proof=ci_readonly_closure({"literal":raw},("literal",));got=V.VM(raw.decode(),no_call).run([])
  need(got=={"value":value=="true","calls":[]},"exact typed Boolean literal")
  bool_rows.append(dict(source=dict(pin(raw),whole_utf8=raw.decode()),proof=proof,result=got))
 need(len(records)==20 and len(negatives)==5,"all checked arithmetic and typed literal controls")
 return dict(checked_arithmetic=records,typed_boolean_literals=bool_rows,negative_controls=negatives,
  original_VM=pin(vm_raw),whole_getter_readonly_claimed=False)

def verify_current147(binding,vm_raw,original_result):
 need(pin(vm_raw)==PINS["vm"],"same complete original VM")
 prior=verify(binding["previous_binding"],vm_raw,original_result)
 Current=module("_current147_complete_original_getter_population",binding["model"])
 current=Current.verify(binding["spec"].decode(),vm_raw.decode())
 trace=ci_trace_relation(current,prior["current_complete_result"])
 copy_controls=ci_copy54_controls(binding,vm_raw);arithmetic=ci_checked_intrinsic_controls(binding,vm_raw)
 return dict(schema="heptatorch.current110.getter147.complete-bounded-relation.v1",
  previous_complete_relation=prior,current_complete_result=current,
  complete_source_and_contract=binding["relation"],complete_fallback_trace_relation=trace,
  complete_copy54_bounded_controls=copy_controls,complete_checked_intrinsic_controls=arithmetic,
  original4640_states_and3_mutants_executed=True,previous4640_states_and3_mutants_executed=True,
  current4640_states_and3_mutants_executed=True,original12_helper_rejections_preserved=True,
  current_copy54_states=2640,current_copy54_rejections=15,current_intrinsic_rejections=5,
  no_original_record_or_comparison_predicate_removed=True,all_record_forward_inverses_complete=True,
  whole_getter_readonly_claimed=False,opaque_contract_cut_scope_explicit=True,
  actual_Owner_heap_equivalence_claimed=False,full_SOURCE_admission=None,original32_admission=None,native_admission=None)

# Current4483 source-only extension. The complete original contract above is unchanged.
# usize is fixed to64 bits; only usize literals and usize int.add.wrap are added.
def current4483_readonly_closure(definitions,roots,*,usize_bits):
 need(type(usize_bits)is int and usize_bits==64,"fixed64-bit usize source domain")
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
      need(not ts and t in("u64","usize","bool")and re.fullmatch(r'\{"value":(?:0|[1-9]\d*|true|false)\}',attrs or""),"pure typed u64 or bool literal")
      v=json.loads(attrs)["value"];need((t in("u64","usize")and type(v)is int and 0<=v<(1<<64))or(t=="bool"and type(v)is bool),"exact typed constant domain");rt=t
     elif op=="int.cast":
      need(attrs=='{"mode":"wrap"}'and len(ts)==1 and ts[0]in integer and t in integer,"pure integer cast");rt=t
     else:
      need(attrs is None,"no hidden pure operation attributes")
      if re.fullmatch(r"compare\.(eq|ne|lt|le|gt|ge)",op):
       need(len(ts)==2 and ts[0]==ts[1]and(ts[0]in integer or op in("compare.eq","compare.ne")and ts[0]=="bool"),"pure comparison");rt="bool"
      elif op in("bool.and","bool.or"):need(ts==["bool","bool"],"pure Boolean operation");rt="bool"
      elif op=="int.add.wrap"and ts==["usize","usize"]:
       need(t=="usize","pure fixed64-bit usize wrapping addition");rt="usize"
      elif op in("bit.and","bit.or","int.add.wrap","int.sub.wrap","int.mul.wrap","int.add.checked","int.mul.checked","int.div.checked","int.rem.checked","int.shl.checked","int.shr.checked"):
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


# Current4483 is a new fixed source binding. Every preceding original contract byte is retained.
CURRENT4483_GETTER_PINS = {
 "physical":{"bytes":15674964,"sha256":"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2"},
 "semantic":{"bytes":15690136,"sha256":"dbd1d67d24a8c51367276aebfd0114520ab11d8da8861708827e1a950d9544e3"},
 "scope":{"bytes":2891790,"sha256":"c8a658421e6d88097a83f8f6ad61e887012dc927918cfa6a5c69275c5934f6fb"},
 "projection":{"bytes":13158910,"sha256":"5c046928a8b53252cf43c7aeaa24146ad89074946aa008ecb2141143c38fea98"},
 "certificate":{"bytes":230857,"sha256":"36ebac466d0557d3e63e8682616101a166b3479d223e4701dc4cab3018660cfe"},
 "certificate_controller":{"bytes":31054,"sha256":"01e7e7d46b1f463b06d86ab942d476f417e18e8ee837bace6e5d407d80c61614"},
 "certificate_inputs":{"bytes":6191,"sha256":"d1e7c26f52bbab8665904c1df06fc75ed634def01d0f122c2aa6e59ef9560a13"},
}
def current4483_unique(pairs):
 result={}
 for key,value in pairs:
  need(key not in result,"duplicate current4483 Getter JSON key")
  result[key]=value
 return result

def current4483_document(raw):
 need(type(raw)is bytes,"whole current4483 Getter JSON bytes")
 value=json.loads(raw,object_pairs_hook=current4483_unique,
  parse_constant=lambda word: (_ for _ in ()).throw(AssertionError("nonfinite current4483 Getter JSON")))
 need(enc(value)==raw,"canonical current4483 Getter JSON byte inverse")
 return value

def current4483_prepare_source(reference_physical_raw,reference_semantic_raw,bridge):
 need(type(bridge)is dict and set(bridge)==set(CURRENT4483_GETTER_PINS)|{"usize_bits"},
      "all complete current4483 Getter source inputs and explicit width")
 need(type(bridge["usize_bits"])is int and bridge["usize_bits"]==64,"actual fixed64 source target")
 for name,want in CURRENT4483_GETTER_PINS.items():
  need(type(bridge[name])is bytes and pin(bridge[name])==want,"complete current4483 source input "+name)
 need(pin(reference_physical_raw)==CI147_PINS["physical"]and pin(reference_semantic_raw)==CI147_PINS["semantic"],
      "whole original147 reference source identities retained")
 scope=current4483_document(bridge["scope"]);projection=current4483_document(bridge["projection"])
 need(scope["schema"]=="heptatorch.current4483.complete-getter-source-readonly-closure.v1"
      and scope["status"]=="PASS_COMPLETE_FOUR_SOURCE_GETTER_CLOSURES_AND_FIXED64_USIZE_EXTENSION"
      and projection["schema"]=="heptatorch.current4483.complete35-source-projection-and-owner157-union.v1"
      and projection["status"]=="PASS_COMPLETE_EXPLICIT35_SOURCE_CONSTRUCTION_ONLY",
      "fixed full source relation schemas")
 for value in(scope,projection):
  need(value["Core_grant"]is False and value["Core_models_started"]is False
       and value["native_executed"]is False and value["full_SOURCE_admission"]is None,
       "no permission or model qualification transferred from source evidence")
 need(scope["fixed_usize_bits"]==64 and scope["original55543_byte_contract_prefix_unchanged"]is True,
      "original source contract and explicit target width")
 need(scope["actual_original_checker_refusal_on_new_physical"]==
      {"type":"AssertionError","message":"pure typed u64 or bool literal"},
      "entire actual original usize rejection retained")
 domains={"old_physical":reference_physical_raw,"old_semantic":reference_semantic_raw,
          "current_physical":bridge["physical"],"current_model35":bridge["semantic"]}
 definitions={role:ci_complete_definitions(raw)for role,raw in domains.items()}
 need({role:len(rows)for role,rows in definitions.items()}==
      {"old_physical":4470,"old_semantic":4470,"current_physical":4483,"current_model35":4483},
      "all original and current source definitions")
 need(scope["complete_source_pins"]=={role:pin(raw)for role,raw in domains.items()},
      "full four-source metadata binds actual complete bytes")
 proofs={}
 for role,rows in definitions.items():
  proofs[role]=current4483_readonly_closure(rows,ROOTS,usize_bits=bridge["usize_bits"])
  need(proofs[role]==scope["complete_all_four_closures"][role],"fresh complete closure equals full fixed proof "+role)
  need(proofs[role]["function_count"]==36 and proofs[role]["unknown_intrinsics"]==0
       and proofs[role]["write_intrinsics"]==0,"same whole36 readonly population")
 for role in("old_physical","old_semantic","current_model35"):
  need(ci_readonly_closure(definitions[role],ROOTS)==proofs[role],
       "unchanged original checker still applies to "+role)
 need(proofs["old_semantic"]==proofs["current_model35"],
      "all original semantic closure bodies, calls, SSA and operations remain identical")
 changes={}
 for domain,old_role,new_role in(("physical","old_physical","current_physical"),
                                 ("semantic","old_semantic","current_model35")):
  old={row["function"]:row for row in proofs[old_role]["functions"]}
  new={row["function"]:row for row in proofs[new_role]["functions"]}
  need(set(old)==set(new),"same complete closure membership")
  changes[domain]=[dict(function=name,before=old[name],after=new[name])
                   for name in sorted(old)if old[name]!=new[name]]
 need([row["function"]for row in changes["physical"]]==["getw","so_uget"]and not changes["semantic"],
      "only the two explicitly proved physical readers differ")
 for name,want in((TARGET,CI147_PINS["getter"]),(QUERY,PINS["query"]),(CHAIN,PINS["chain"])):
  bodies=[rows[name]for rows in definitions.values()]
  need(all(raw==bodies[0]for raw in bodies)and pin(bodies[0])==want,
       "complete actual Getter, query or delegated chain unchanged: "+name)
 rows=projection["all35_complete_projection_bodies_and_stages"]
 need(len(rows)==35 and len({row["function"]for row in rows})==35
      and projection["actual_physical"]==pin(bridge["physical"])
      and projection["current_semantic35"]==pin(bridge["semantic"]),
      "entire explicit35 whole-source projection endpoints")
 replay=bridge["physical"]
 for row in rows:
  need(pin(replay)==row["before"],"whole35 forward input")
  before=row["physical"]["text"].encode();after=row["semantic"]["text"].encode()
  need(pin(before)=={k:row["physical"][k]for k in("bytes","sha256")}
       and pin(after)=={k:row["semantic"][k]for k in("bytes","sha256")},
       "both whole projected function bodies")
  replay=once(replay,before,after);need(pin(replay)==row["after"],"whole35 forward output")
 need(replay==bridge["semantic"],"all35 complete body replacements reconstruct actual semantic source")
 for row in reversed(rows):
  need(pin(replay)==row["after"],"whole35 inverse input")
  replay=once(replay,row["semantic"]["text"].encode(),row["physical"]["text"].encode())
  need(pin(replay)==row["before"],"whole35 inverse output")
 need(replay==bridge["physical"],"full byte inverse to actual physical source")
 import sys
 name="_current4483_source_owned_two_word_readers"
 need(name not in sys.modules,"independently owned primitive theorem module name")
 E=types.ModuleType(name);E.__file__=name+".py";sys.modules[name]=E
 try:
  exec(compile(bridge["certificate_controller"],E.__file__,"exec"),E.__dict__)
  sources=E.verify_pins(json.loads(bridge["certificate_inputs"],object_pairs_hook=current4483_unique))
  certificate=E.build_proof(sources)
  need(E.canonical(certificate)==bridge["certificate"]
       and certificate==projection["complete_source_owned_primitive_certificate"],
       "full source-owned reader theorem and14 actual refusal controls independently repeated")
 finally:
  need(sys.modules.get(name)is E,"owned primitive module identity remained stable")
  del sys.modules[name]
 for name in("getw","so_uget"):
  need(definitions["current_physical"][name]==sources["new_"+name].encode()
       and definitions["current_model35"][name]==sources["old_"+name].encode(),
       "actual source reader bodies are the complete theorem endpoints")
 return dict(schema="heptatorch.current4483.full-getter-source-binding.v1",
  fixed_inputs={name:pin(bridge[name])for name in CURRENT4483_GETTER_PINS},
  reference_physical=pin(reference_physical_raw),reference_semantic=pin(reference_semantic_raw),
  complete_four_closures=proofs,complete_readonly_body_changes=changes,
  all35_whole_source_forward_inverse=True,complete_primitive_theorem_reexecuted=True,
  pointer_arithmetic_width_bits=64,query_paths=check_query_control(definitions["current_model35"][QUERY]),
  delegated_chain=chain_return_contract(definitions["current_model35"][CHAIN]),
  original_checker_actual_refusal=copy.deepcopy(scope["actual_original_checker_refusal_on_new_physical"]),
  original_getter_populations_executed=False,Core_grant=False,full_SOURCE_admission=None)

def derive_binding_current4483(old_definitions,reference_definitions,reference_physical_raw,reference_semantic_raw,
                              model_raw,spec_raw,vm_raw,reference_bridge,bridge4483):
 # This original full constructor still checks every147/prior134 source and contract pin.
 reference=derive_binding_current147(old_definitions,reference_definitions,reference_physical_raw,
  reference_semantic_raw,model_raw,spec_raw,vm_raw,reference_bridge)
 source=current4483_prepare_source(reference_physical_raw,reference_semantic_raw,bridge4483)
 for domain,role in(("physical","old_physical"),("semantic","old_semantic")):
  need(reference["relation"]["current_readonly_closures"][domain]==source["complete_four_closures"][role],
       "entire original147 binding belongs to the fresh four-source proof")
 old_spec=json.loads(reference["spec"],object_pairs_hook=current4483_unique)
 need(enc(old_spec)==reference["spec"],"whole canonical original147 spec")
 new_spec=copy.deepcopy(old_spec);edits=[]
 for field,value in(("schema","heptatorch.current4483.getter.bounded-spec.v1"),
                     ("current_physical_runtime",pin(bridge4483["physical"])),
                     ("current_semantic_runtime",pin(bridge4483["semantic"]))):
  edits.append(dict(field=field,before=copy.deepcopy(old_spec[field]),after=copy.deepcopy(value)))
  new_spec[field]=value
 backward=copy.deepcopy(new_spec)
 for row in reversed(edits):
  need(backward[row["field"]]==row["after"],"whole spec inverse preimage")
  backward[row["field"]]=copy.deepcopy(row["before"])
 need(enc(backward)==reference["spec"],"only three explicit source metadata edits in original bounded spec")
 for key in("before","after","exact_edits","explicit_kind_zero_embedding"):
  need(new_spec[key]==old_spec[key],"all original whole getter bodies, edit and kind embedding retained")
 relation=copy.deepcopy(reference["relation"])
 relation.update(schema="heptatorch.current4483.getter.source-contract.v1",
  reference147_source_contract=copy.deepcopy(reference["relation"]),
  current_physical=pin(bridge4483["physical"]),current_semantic=pin(bridge4483["semantic"]),
  complete_source_relation=pin(bridge4483["projection"]),
  current_spec=dict(pin(enc(new_spec)),whole_utf8=enc(new_spec).decode()),
  current_readonly_closures={"physical":source["complete_four_closures"]["current_physical"],
                            "semantic":source["complete_four_closures"]["current_model35"]},
  complete_readonly_body_changes=source["complete_readonly_body_changes"],
  complete_current4483_source_binding=source,whole_spec_metadata_forward_inverse=edits,
  complete_reference147_spec=dict(pin(reference["spec"]),whole_utf8=reference["spec"].decode()),
  unchanged_original147_derived_model=dict(pin(reference["model"]),whole_utf8=reference["model"].decode()))
 need(relation["complete_getter"]["whole_utf8"]==new_spec["after"]["whole_utf8"],
      "whole current model getter is actual physical getter")
 return dict(model=reference["model"],spec=enc(new_spec),relation=relation,
  query=reference["query"],previous_binding=reference["previous_binding"],
  reference147_binding=reference,usize_bits=bridge4483["usize_bits"])

def current4483_checked_intrinsic_controls(binding,vm_raw,*,usize_bits):
 need(type(usize_bits)is int and usize_bits==64,"complete current4483 arithmetic source width")
 def ci_readonly_closure(definitions,roots):
  return current4483_readonly_closure(definitions,roots,usize_bits=usize_bits)
 V=module("_current147_original_vm_arithmetic",vm_raw);MAX=(1<<64)-1;records=[]
 def body(op):return("fn checked_test(a:u64,b:u64) -> (u64) effects(trap) entry(start)\nblock start(a:u64,b:u64)\n  r:u64 = "+op+"(a,b)\n  ret(r)\nend\n").encode()
 def no_call(name,args):raise AssertionError("pure arithmetic cannot invoke an external callback")
 for op in("int.add.checked","int.mul.checked"):
  raw=body(op);proof=ci_readonly_closure({"checked_test":raw},("checked_test",))
  for a,b in((0,0),(0,MAX),(1,1),(1,MAX),(MAX,0),(MAX,1),(MAX,2),(MAX,MAX),(1<<32,1<<32),(MAX-1,1)):
   expected=a+b if op=="int.add.checked"else a*b;vm=V.VM(raw.decode(),no_call);got=None;failure=None
   try:got=vm.run([a,b])
   except AssertionError as e:failure=dict(type=type(e).__name__,message=str(e))
   need(vm.calls==[],"complete checked arithmetic is callback-free")
   if expected>MAX:need(failure is not None,"checked overflow is a trap")
   else:need(failure is None and got=={"value":expected,"calls":[]},"same complete checked arithmetic result")
   records.append(dict(operation=op,arguments=[a,b],expected_unbounded_integer=expected,overflow=expected>MAX,result=got,failure=failure,source=pin(raw)))
 negatives=[]
 physical={r["function"]:r["whole_utf8"].encode()for r in binding["relation"]["current_readonly_closures"]["physical"]["functions"]}
 load=binding["relation"]["current_readonly_closures"]["physical"]["only_buffer_accesses"][0];name=load["function"]
 instruction=load["instruction"].encode();need(instruction.count(b" = buffer.load(")==1,"one actual complete selected load instruction")
 changed=once(physical[name],instruction,instruction.replace(b" = buffer.load(",b" = buffer.store(",1));bad=dict(physical);bad[name]=changed
 try:ci_readonly_closure(bad,ROOTS)
 except AssertionError as e:
  need("write or unreviewed intrinsic buffer.store"in str(e),"actual new closure reaches and rejects the inserted write")
  negatives.append(dict(name="current_closure_memory_write",function=name,whole_mutant=dict(pin(changed),whole_utf8=changed.decode()),rejection=str(e)))
 else:raise AssertionError("current memory write accepted")
 good=body("int.add.checked")
 for label,raw in(("unknown_intrinsic",good.replace(b"int.add.checked",b"int.unknown.checked")),
  ("checked_boolean_argument",good.replace(b"a:u64",b"a:bool")),
  ("boolean_in_u64_literal",b'fn literal() -> (u64) effects(trap) entry(start)\nblock start()\n  a:u64 = const() {"value":true}\n  ret(a)\nend\n'),
  ("integer_in_bool_literal",b'fn literal() -> (bool) effects(trap) entry(start)\nblock start()\n  a:bool = const() {"value":1}\n  ret(a)\nend\n')):
  name=parse_body(raw)["name"];failure=None
  try:ci_readonly_closure({name:raw},(name,))
  except AssertionError as e:failure=str(e)
  need(failure is not None,"exact new pure intrinsic type/domain refusal "+label)
  negatives.append(dict(name=label,whole_mutant=dict(pin(raw),whole_utf8=raw.decode()),rejection=failure))
 bool_rows=[]
 for value in("true","false"):
  raw=('fn literal() -> (bool) effects(trap) entry(start)\nblock start()\n  a:bool = const() {"value":'+value+'}\n  ret(a)\nend\n').encode()
  proof=ci_readonly_closure({"literal":raw},("literal",));got=V.VM(raw.decode(),no_call).run([])
  need(got=={"value":value=="true","calls":[]},"exact typed Boolean literal")
  bool_rows.append(dict(source=dict(pin(raw),whole_utf8=raw.decode()),proof=proof,result=got))
 need(len(records)==20 and len(negatives)==5,"all checked arithmetic and typed literal controls")
 return dict(checked_arithmetic=records,typed_boolean_literals=bool_rows,negative_controls=negatives,
  original_VM=pin(vm_raw),whole_getter_readonly_claimed=False)


def verify_current4483(binding,vm_raw,original_result):
 """Called only by the full Core after its original one-time physical gate barrier.
 This callable creates no grant and cannot turn source evidence into permission.
 """
 need(type(binding)is dict and set(binding)=={"model","spec","relation","query","previous_binding",
      "reference147_binding","usize_bits"},"complete current4483 Getter model binding")
 need(type(binding["usize_bits"])is int and binding["usize_bits"]==64 and pin(vm_raw)==PINS["vm"],
      "original full VM and fixed64 source target")
 reference=binding["reference147_binding"]
 need(binding["model"]==reference["model"]and binding["query"]==reference["query"]
      and binding["previous_binding"]==reference["previous_binding"],
      "same entire original147 model, query and prior134 binding")
 # Original147/prior134/original population and all original controls execute unchanged.
 previous=verify_current147(reference,vm_raw,original_result)
 Current=module("_current4483_complete_original_getter_population",binding["model"])
 current=Current.verify(binding["spec"].decode(),vm_raw.decode())
 need(enc(current)==enc(previous["current_complete_result"])
      and len(current["states"])==4640 and len(current["mutations"])==3,
      "all current4483 states, returns, calls and mutations exactly equal complete original147")
 copy_controls=ci_copy54_controls(binding,vm_raw)
 need(enc(copy_controls)==enc(previous["complete_copy54_bounded_controls"])
      and len(copy_controls["states"])==2640 and len(copy_controls["negative_controls"])==15,
      "entire unchanged current copy54 matrix, effects, witnesses and refusal records")
 arithmetic=current4483_checked_intrinsic_controls(binding,vm_raw,usize_bits=binding["usize_bits"])
 old_arithmetic=previous["complete_checked_intrinsic_controls"]
 need(set(arithmetic)==set(old_arithmetic)=={"checked_arithmetic","typed_boolean_literals","negative_controls",
      "original_VM","whole_getter_readonly_claimed"},"all complete checked-intrinsic result fields")
 for key in("checked_arithmetic","typed_boolean_literals","original_VM","whole_getter_readonly_claimed"):
  need(enc(arithmetic[key])==enc(old_arithmetic[key]),"every original checked-intrinsic value and field retained")
 need(len(arithmetic["negative_controls"])==len(old_arithmetic["negative_controls"])==5
      and arithmetic["negative_controls"][1:]==old_arithmetic["negative_controls"][1:],
      "four unchanged intrinsic/type mutants and all five total refusals")
 load=binding["relation"]["current_readonly_closures"]["physical"]["only_buffer_accesses"][0]
 originals={row["function"]:row["whole_utf8"].encode()for row in
            binding["relation"]["current_readonly_closures"]["physical"]["functions"]}
 before=originals[load["function"]];needle=load["instruction"].encode()
 after=once(before,needle,needle.replace(b" = buffer.load(",b" = buffer.store(",1))
 actual=arithmetic["negative_controls"][0]
 need(actual==dict(name="current_closure_memory_write",function=load["function"],
      whole_mutant=dict(pin(after),whole_utf8=after.decode()),
      rejection="write or unreviewed intrinsic buffer.store"),
      "the new physical closure's first actual read is mutated and rejected through the original predicate")
 write_inverse=dict(original147_refusal=copy.deepcopy(old_arithmetic["negative_controls"][0]),
  current4483_refusal=copy.deepcopy(actual),whole_before=dict(pin(before),whole_utf8=before.decode()),
  whole_after=dict(pin(after),whole_utf8=after.decode()),selected_actual_access=copy.deepcopy(load),
  complete_instruction_edit=dict(before=needle.decode(),
    after=needle.replace(b" = buffer.load(",b" = buffer.store(",1).decode()),
  single_actual_instruction_targeted=True,all_other_bytes_identical=True)
 return dict(schema="heptatorch.current4483.getter.complete-original-population-relation.v1",
  original147_complete_relation=previous,current_complete_result=current,
  complete_source_and_contract=binding["relation"],
  current_result=pin(enc(current)),unchanged_original147_result=pin(enc(previous["current_complete_result"])),
  complete_copy54_bounded_controls=copy_controls,
  complete_checked_intrinsic_controls=arithmetic,complete_physical_write_mutant_inverse=write_inverse,
  original4640_states_and3_mutants_executed=True,
  previous134_4640_states_and3_mutants_executed=True,
  previous147_4640_states_and3_mutants_executed=True,
  current4483_4640_states_and3_mutants_executed=True,
  original12_helper_rejections_preserved=True,current_copy54_states=2640,
  current_copy54_rejections=15,current_intrinsic_rejections=5,
  all_original_result_records_compared=True,all_current_result_records_compared=True,
  original_getter_model_and_VM_unchanged=True,whole_getter_readonly_claimed=False,
  actual_Owner_heap_equivalence_claimed=False,Core_grant_created=False,
  full_SOURCE_admission=None,original32_admission=None,native_admission=None)
