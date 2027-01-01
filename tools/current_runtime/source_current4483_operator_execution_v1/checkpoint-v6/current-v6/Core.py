"""Execute the five original semantic populations on the complete current 32-projected HIA and current clients."""
import ast,base64,contextlib,copy,hashlib,io,json,os,re,resource,signal,subprocess,sys,time,types,zlib
from pathlib import Path
TARGET="gradient_get_public"
ADMIT="native_half_complex_owned_graph_type_admit_r47_v1"
RP="tools/current_runtime/source/runtime.hepta"
GROUPS=(("source82","source82",82),("client14","client14",14),("canonical_client14","canonical-client14",14))
THREE_ORIGINAL_SPAN={"bytes":11526,"sha256":"17133b15192cd2730c8bd58b518e1bf6f14c0f05818df513ae64e2a5367a3664"}
THREE_FUNCTION={"bytes":13759,"sha256":"219451fa5a7d9789ce820e7b533880e4a58f596b3b54d63d5285ff1511c344b9"}
THREE_RESULT_KEYS=["adjoint_spec_entry","adjoint_relation","adjoint_result","extraction","getter_result","client_result","client_relation","client_spec_entry","client_counts","support_entry","z_current_getter_relation"]
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def once(b,a,z):
 need(b.count(a)==1,"one complete source preimage")
 q=b.replace(a,z,1);need(q.count(z)==1 and q.replace(z,a,1)==b,"one complete source inverse");return q
def module(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def unpack(raw,compressed,decoded):
 need(raw.endswith(b"\n")and b"\n"not in raw[:-1]and b"\r"not in raw,"complete canonical base64")
 packed=base64.b64decode(raw[:-1],validate=True)
 if compressed is not None:need(pin(packed)==ident(compressed),"whole compressed input")
 z=zlib.decompressobj();data=z.decompress(packed,decoded["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(data)==ident(decoded),"whole bounded decoded input");return data
def inverse_functions(body,spec,remove_helpers=False):
 base=body
 for row in spec["functions"].values():base=once(base,row["after"]["text"].encode(),row["before"]["text"].encode())
 order=[]
 if remove_helpers:
  order=sorted(spec["new_helpers"],key=lambda n:body.index(spec["new_helpers"][n]["text"].encode()))
  for n in order:
   raw=spec["new_helpers"][n]["text"].encode();need(base.count(raw)==1,"one whole helper removal");base=base.replace(raw,b"",1)
 replay=base
 for row in spec["functions"].values():replay=once(replay,row["before"]["text"].encode(),row["after"]["text"].encode())
 for n in order:replay+=spec["new_helpers"][n]["text"].encode()
 need(replay==body,"complete source inverse and reconstruction")
 return base
def apply_dictionary(base,spec):
 value=dict(base)
 for n,row in spec["functions"].items():
  a=row["before"]["text"].encode();b=row["after"]["text"].encode()
  need(value[n]==a and pin(a)==ident(row["before"])and pin(b)==ident(row["after"]),"all whole function endpoints")
  q=a
  for e in row["exact_edits"]:q=once(q,e["before"].encode(),e["after"].encode())
  need(q==b,"all exact function edits")
  for e in reversed(row["exact_edits"]):q=once(q,e["after"].encode(),e["before"].encode())
  need(q==a,"all exact function inverses");value[n]=b
 for n,row in spec.get("new_helpers",{}).items():
  b=row["text"].encode();need(n not in value and pin(b)==ident(row),"complete fresh helper");value[n]=b
 return value


CURRENT_UNIT='heptatorch-r47-c188-r56-current110-source147-ci-v1-followupv2.service'
CURRENT_MANIFEST={'bytes': 21085, 'sha256': 'ef326037a83161e701757c798b5258121e7b60f6af0f0784977e0b9810d70207'}

CURRENT_GETTER_CONTRACT_PIN={'bytes': 55543, 'sha256': 'ea1ac61cc43275f4e2380ff13ab3b1fd6bdc9af0f293597afb7fa837a72d2016'}
CURRENT_GETTER_CONTRACT_TEXT='"""Bind the current getter to the complete original bounded getter population.\nThe additional validators are completely read only.  The delegated legacy chain\nkeeps the original model\'s normal-return, no-mutation external contract.\nNo termination, valid-heap, full Owner or native qualification is inferred.\n"""\nimport copy,hashlib,itertools,json,re,types\nTARGET="gradient_get_public"\nQUERY="gradient_query_state_r53_v1"\nCHAIN="scanad3845_chain"\nROOTS=("gradient_leaf_state_r53_v1","tracked_gradient_value_r54_v1","scanad3845_gradient","dptr","getw")\nPINS={\n "model":{"bytes":3200,"sha256":"74fea1377fd35d9456c481d3b25fcde0b17d09dbe39f683d808f822e5337b997"},\n "vm":{"bytes":13996,"sha256":"a3362c0bb668660a48f025b690178cc7066b24b3aa9476e01a0ac0a2842958aa"},\n "spec":{"bytes":12877,"sha256":"ef5d611da701081f14c561bcab3f05c69610577fd31737b3e2ef157c62e137b4"},\n "getter":{"bytes":5245,"sha256":"54a3aac8b033d910bedbc06e06a316812032ffb8718a4275d3fe2e90cc16c457"},\n "query":{"bytes":1686,"sha256":"7129d7a634b23846ac32ed0254e953118b8eac6ac9c1301ffb380988807abeca"},\n "chain":{"bytes":972,"sha256":"63485c529cfbb48bfcd819f1a4f0113459e54ec69d8d8a175b5f8ecd0590590c"}}\ndef need(v,m):\n if not v:raise AssertionError(m)\ndef pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())\ndef enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\\n").encode()\ndef once(raw,before,after):\n need(raw.count(before)==1,"one entire getter derivation preimage")\n result=raw.replace(before,after,1)\n need(result.count(after)==1 and result.replace(after,before,1)==raw,"whole getter derivation inverse")\n return result\ndef module(name,raw):\n m=types.ModuleType(name);m.__file__=name+".py";exec(compile(raw,m.__file__,"exec"),m.__dict__);return m\ndef body_from_runtime(raw,name):\n token=b"fn "+name.encode()+b"("\n offsets=[m.start()for m in re.finditer(rb"(?m)^"+re.escape(token),raw)]\n need(len(offsets)==1,"one complete physical definition "+name)\n start=offsets[0];end=raw.find(b"\\nend\\n",start)\n need(end>=0 and b" external()"not in raw[start:raw.find(b"\\n",start)],"complete physical function frame")\n return raw[start:end+5]\ndef parse_body(raw):\n text=raw.decode();need(text.endswith("\\n"),"whole function final newline")\n lines=text[:-1].split("\\n")\n h=re.fullmatch(r"fn (\\w+)\\(([^)]*)\\) -> \\(([^)]*)\\) effects\\(([^)]*)\\) entry\\((\\w+)\\)",lines[0])\n need(h is not None and lines[-1]=="end","complete HIA definition")\n def params(s):\n  q=[tuple(x.split(":"))for x in s.split(",")]if s else[]\n  need(all(len(x)==2 and re.fullmatch(r"\\w+",x[0])and x[1]in("mutbuf","bool","u8","u64","usize")for x in q),"typed HIA parameters")\n  return q\n blocks={};all_names=set();active=None\n for line in lines[1:-1]:\n  b=re.fullmatch(r"block (\\w+)\\(([^)]*)\\)",line)\n  if b:\n   need(b[1]not in blocks,"one complete block")\n   p=params(b[2]);need(len(p)<=16,"original sixteen block parameters")\n   for n,t in p:need(n not in all_names,"unique block SSA");all_names.add(n)\n   active=dict(params=p,lines=[]);blocks[b[1]]=active\n  else:\n   need(active is not None and line.startswith("  "),"complete instruction line")\n   active["lines"].append(line[2:])\n formal=params(h[2]);returns=h[3].split(",");effects=sorted(h[4].split(","))\n need(len(returns)==1 and returns[0]in("u64","u8","usize","bool"),"one typed return")\n need(h[5]in blocks and formal==blocks[h[5]]["params"],"entry ABI equals formal ABI")\n need(all(x in("read","write","trap")for x in effects),"known declared effects")\n return dict(name=h[1],formal=formal,returns=returns,effects=effects,entry=h[5],blocks=blocks,all_names=all_names,raw=raw)\ndef readonly_closure(definitions,roots):\n found={};todo=list(roots)\n while todo:\n  n=todo.pop()\n  if n in found:continue\n  need(n in definitions,"all additional validator callees defined "+n)\n  r=parse_body(definitions[n]);need(r["name"]==n,"one named complete definition");found[n]=r\n  for b in r["blocks"].values():\n   for line in b["lines"]:\n    a=re.fullmatch(r"\\w+:\\w+ = call\\([^)]*\\) (\\{.*\\})",line)\n    if a:\n     attrs=json.loads(a[1]);need(set(attrs)=={"function"}and type(attrs["function"])is str,"one direct call")\n     todo.append(attrs["function"])\n rows=[];graph={};buffer_loads=[];global_ops={}\n integer={"u8","u64","usize"}\n for name,d in found.items():\n  calls=[];edges=[];ops={};assignments=0;max_params=0;all_names=set(d["all_names"])\n  for block,q in d["blocks"].items():\n   scope=dict(q["params"]);ended=False;max_params=max(max_params,len(q["params"]))\n   def args(s):\n    ns=s.split(",")if s else[]\n    need(all(n in scope for n in ns),"all values locally declared")\n    return[scope[n]for n in ns]\n   def edge(n,s):\n    need(n in d["blocks"]and args(s)==[t for k,t in d["blocks"][n]["params"]],"whole typed CFG edge")\n    edges.append([block,n])\n   for line in q["lines"]:\n    need(not ended,"no instruction after terminator")\n    a=re.fullmatch(r"(\\w+):(\\w+) = ([\\w.]+)\\(([^)]*)\\)(?: (.*))?",line)\n    if a:\n     n,t,op,av,attrs=a.groups();ts=args(av)\n     need(t in integer|{"bool"}and n not in all_names,"unique typed assignment")\n     if op=="call":\n      attr=json.loads(attrs);need(set(attr)=={"function"}and attr["function"]in found,"complete recursive callee")\n      c=found[attr["function"]];need(ts==[ct for cn,ct in c["formal"]]and set(c["effects"])<=set(d["effects"]),"complete direct callee ABI")\n      rt=c["returns"][0];calls.append(dict(block=block,function=attr["function"],argument_types=ts,result_type=rt))\n     elif op=="const":\n      need(not ts and t=="u64"and re.fullmatch(r\'\\{"value":(?:0|[1-9]\\d*)\\}\',attrs or""),"pure u64 literal")\n      v=json.loads(attrs)["value"];need(type(v)is int and 0<=v<(1<<64),"constant domain");rt="u64"\n     elif op=="int.cast":\n      need(attrs==\'{"mode":"wrap"}\'and len(ts)==1 and ts[0]in integer and t in integer,"pure integer cast");rt=t\n     else:\n      need(attrs is None,"no hidden pure operation attributes")\n      if re.fullmatch(r"compare\\.(eq|ne|lt|le|gt|ge)",op):\n       need(len(ts)==2 and ts[0]==ts[1]and(ts[0]in integer or op in("compare.eq","compare.ne")and ts[0]=="bool"),"pure comparison");rt="bool"\n      elif op in("bool.and","bool.or"):need(ts==["bool","bool"],"pure Boolean operation");rt="bool"\n      elif op in("bit.and","bit.or","int.add.wrap","int.sub.wrap","int.mul.wrap","int.div.checked","int.rem.checked","int.shl.checked","int.shr.checked"):\n       need(ts==["u64","u64"],"pure integer operation");rt="u64"\n      elif op=="select":need(len(ts)==3 and ts[0]=="bool"and ts[1]==ts[2],"pure select");rt=ts[1]\n      elif op=="buffer.load":\n       need(ts==["mutbuf","usize"]and t=="u8","read byte intrinsic only");rt="u8"\n       buffer_loads.append(dict(function=name,block=block,instruction=line))\n      else:raise AssertionError("write or unreviewed intrinsic "+op)\n     need(t==rt,"exact assignment type")\n     scope[n]=t;all_names.add(n);assignments+=1;ops[op]=ops.get(op,0)+1;global_ops[op]=global_ops.get(op,0)+1;continue\n    a=re.fullmatch(r"branch (\\w+) (\\w+)\\(([^)]*)\\) (\\w+)\\(([^)]*)\\)",line)\n    if a:\n     need(scope.get(a[1])=="bool","typed branch");edge(a[2],a[3]);edge(a[4],a[5]);ended=True;continue\n    a=re.fullmatch(r"jump (\\w+)\\(([^)]*)\\)",line)\n    if a:edge(a[1],a[2]);ended=True;continue\n    a=re.fullmatch(r"ret\\(([^)]*)\\)",line)\n    need(a is not None and args(a[1])==d["returns"],"complete typed return");ended=True\n   need(ended,"every block ends")\n  graph[name]=sorted({c["function"]for c in calls})\n  rows.append(dict(function=name,**pin(d["raw"]),whole_utf8=d["raw"].decode(),parameters=[t for n,t in d["formal"]],\n    returns=d["returns"],declared_effects=d["effects"],blocks=len(d["blocks"]),assignments=assignments,\n    ssa=len(all_names),max_parameters=max_params,operations=ops,complete_calls=calls,complete_typed_edges=edges))\n seen=set();active=set()\n def visit(n):\n  need(n not in active,"acyclic added-call graph")\n  if n in seen:return\n  active.add(n)\n  for c in graph[n]:visit(c)\n  active.remove(n);seen.add(n)\n for n in roots:visit(n)\n need(seen==set(found),"entire added closure")\n return dict(roots=list(roots),function_count=len(found),total_function_bytes=sum(len(r["raw"])for r in found.values()),\n   functions=sorted(rows,key=lambda r:r["function"]),all_operations=global_ops,only_buffer_accesses=buffer_loads,\n   complete_recursive_calls_closed=True,function_callgraph_acyclic=True,unknown_intrinsics=0,write_intrinsics=0,\n   declared_write_effect_not_used_as_proof=True)\n\ndef symbolic_query_paths(raw):\n d=parse_body(raw);need(d["name"]==QUERY and d["formal"]==[("s","mutbuf"),("node","u64")]and d["returns"]==["u64"],"complete current query ABI")\n S=["argument","s"];N=["argument","node"];P=["result","pointer"]\n labels={"gradient_leaf_state_r53_v1":"leaf","tracked_gradient_value_r54_v1":"tracked","scanad3845_gradient":"gradient",CHAIN:"chain"}\n pending=[(d["entry"],[S,N],[],[])];answers=[];visits=0\n while pending:\n  block,values,conditions,calls=pending.pop();visits+=1;need(visits<32,"finite complete query CFG")\n  row=d["blocks"][block];need(len(values)==len(row["params"]),"symbolic block ABI")\n  env=dict(zip([n for n,t in row["params"]],values));transferred=False\n  def values_of(s):return[env[n]for n in s.split(",")]if s else[]\n  for line in row["lines"]:\n   a=re.fullmatch(r"(\\w+):(\\w+) = ([\\w.]+)\\(([^)]*)\\)(?: (.*))?",line)\n   if a:\n    n,t,op,av,attrs=a.groups();v=values_of(av)\n    if op=="const":value=["constant",json.loads(attrs)["value"]]\n    elif op=="call":\n     target=json.loads(attrs)["function"];calls=calls+[[target,v]]\n     if target in labels:\n      expected=[S,N,["constant",0]]if target=="scanad3845_gradient"else[S,N]\n      need(v==expected,"every current helper argument is preserved")\n      value=["result",labels[target]]\n     elif target=="dptr":need(v==[S,N],"same descriptor node");value=P\n     elif target=="getw":\n      need(v[0]==S,"same source buffer")\n      if v[1]==P:value=["result","rank"]\n      else:\n       need(v[1]==["int.add.wrap",P,["constant",576]],"exact wrapped dtype address")\n       value=["result","dtype"]\n     else:raise AssertionError("unexpected current query callee")\n    else:\n     need(attrs is None and op in("compare.eq","compare.gt","bool.and","bool.or","int.add.wrap"),"only original pure query operations")\n     value=[op,*v]\n    env[n]=value;continue\n   a=re.fullmatch(r"branch (\\w+) (\\w+)\\(([^)]*)\\) (\\w+)\\(([^)]*)\\)",line)\n   if a:\n    condition=env[a[1]]\n    pending.append((a[4],values_of(a[5]),conditions+[[condition,False]],calls))\n    pending.append((a[2],values_of(a[3]),conditions+[[condition,True]],calls));transferred=True;break\n   a=re.fullmatch(r"jump (\\w+)\\(([^)]*)\\)",line)\n   if a:pending.append((a[1],values_of(a[2]),conditions,calls));transferred=True;break\n   a=re.fullmatch(r"ret\\(([^)]*)\\)",line)\n   need(a is not None,"complete query symbolic terminator")\n   rv=values_of(a[1]);need(len(rv)==1,"one complete return")\n   answers.append(dict(conditions=conditions,calls=calls,value=rv[0]));transferred=True;break\n  need(transferred,"complete symbolic block exit")\n return sorted(answers,key=lambda r:enc(r))\ndef expected_query_paths():\n S=["argument","s"];N=["argument","node"];P=["result","pointer"];one=["constant",1]\n leaf=["compare.eq",["result","leaf"],one];tracked=["compare.eq",["result","tracked"],one];gradient=["compare.eq",["result","gradient"],one]\n family=["bool.or",["compare.eq",["result","dtype"],["constant",5]],["compare.eq",["result","dtype"],["constant",6]]]\n scope=["bool.and",["compare.gt",["result","rank"],["constant",4]],family]\n l=[["gradient_leaf_state_r53_v1",[S,N]]];t=l+[["tracked_gradient_value_r54_v1",[S,N]]]\n g=t+[["scanad3845_gradient",[S,N,["constant",0]]]]\n h=g+[["dptr",[S,N]],["getw",[S,P]],["getw",[S,["int.add.wrap",P,["constant",576]]]]]\n chain=[[CHAIN,[S,N]]]\n rows=[\n  dict(conditions=[[leaf,True]],calls=l,value=one),\n  dict(conditions=[[leaf,False],[tracked,True]],calls=t,value=one),\n  dict(conditions=[[leaf,False],[tracked,False],[gradient,False]],calls=g+chain,value=["result","chain"]),\n  dict(conditions=[[leaf,False],[tracked,False],[gradient,True],[scope,True]],calls=h,value=one),\n  dict(conditions=[[leaf,False],[tracked,False],[gradient,True],[scope,False]],calls=h+chain,value=["result","chain"])]\n return sorted(rows,key=lambda r:enc(r))\ndef check_query_control(raw):\n actual=symbolic_query_paths(raw);need(actual==expected_query_paths(),"all five complete current query paths, guards, arguments and call order")\n return actual\ndef chain_return_contract(raw):\n d=parse_body(raw);need(d["name"]==CHAIN,"actual delegated chain")\n returned=[]\n for bn,row in d["blocks"].items():\n  constants={}\n  for line in row["lines"]:\n   c=re.fullmatch(r"(\\w+):u64 = const\\(\\) (\\{.*\\})",line)\n   if c:constants[c[1]]=json.loads(c[2])["value"]\n   r=re.fullmatch(r"ret\\((\\w+)\\)",line)\n   if r:\n    need(r[1]in constants and constants[r[1]]in(0,1),"every terminating original chain path returns literal zero or one")\n    returned.append(dict(block=bn,value=constants[r[1]]))\n need(returned==[dict(block="yes",value=1),dict(block="no",value=0)],"both whole delegated chain terminal blocks")\n return dict(whole_function=dict(pin(raw),whole_utf8=raw.decode()),all_normal_return_values=[0,1],terminal_blocks=returned,\n             termination_not_claimed=True,legacy_external_no_mutation_and_normal_completion_assumption_retained=True)\ndef derive_binding(old_definitions,current_definitions,physical_raw,semantic_raw,model_raw,spec_raw,vm_raw):\n for key,raw in(("model",model_raw),("spec",spec_raw),("vm",vm_raw)):need(pin(raw)==PINS[key],"whole original getter "+key)\n spec=json.loads(spec_raw);old_getter=spec["after"]["whole_utf8"].encode()\n need(old_definitions[TARGET]==old_getter,"old complete getter is the original actual spec endpoint")\n old_call=b\'{"function":"scanad3845_chain"}\';new_call=b\'{"function":"gradient_query_state_r53_v1"}\'\n actual=once(old_getter,old_call,new_call)\n need(pin(actual)==PINS["getter"]and current_definitions[TARGET]==actual\n      and body_from_runtime(physical_raw,TARGET)==actual,"entire actual current getter in semantic and physical source")\n for name,key in((QUERY,"query"),(CHAIN,"chain")):\n  need(pin(current_definitions[name])==PINS[key]and body_from_runtime(physical_raw,name)==current_definitions[name],"complete actual query or chain source")\n need(old_definitions[CHAIN]==current_definitions[CHAIN],"original delegated chain complete body retained")\n physical={};todo=list(ROOTS)\n while todo:\n  n=todo.pop()\n  if n in physical:continue\n  raw=body_from_runtime(physical_raw,n);physical[n]=raw\n  todo.extend(re.findall(rb\'"function":"(\\w+)"\',raw))\n  todo=[x.decode()if type(x)is bytes else x for x in todo]\n physical_proof=readonly_closure(physical,ROOTS);semantic_proof=readonly_closure(current_definitions,ROOTS)\n need(physical_proof["function_count"]==36 and physical_proof["total_function_bytes"]==162604,"complete actual physical added-check closure")\n query_paths=check_query_control(current_definitions[QUERY]);chain=chain_return_contract(current_definitions[CHAIN])\n original_before=spec["before"]["whole_utf8"].encode();derived=copy.deepcopy(spec)\n derived["schema"]="r54.c8fd.current-getter-bounded-spec.v1"\n derived["historical_source_rows"]={k:derived.pop(k)for k in("source_index","runtime","owner")}\n derived["current_physical_runtime"]=pin(physical_raw);derived["current_semantic_runtime"]=pin(semantic_raw)\n derived["synthetic_before"]="Only reverse the original integer dtype-select edit; keep the current query helper call."\n body_edits=[]\n for key in("before","after"):\n  before=spec[key]["whole_utf8"].encode();after=once(before,old_call,new_call)\n  need(pin(before)=={k:spec[key][k]for k in("bytes","sha256")},"complete original getter spec endpoint")\n  derived[key]=dict(pin(after),whole_utf8=after.decode())\n  body_edits.append(dict(endpoint=key,before=dict(pin(before),whole_utf8=before.decode()),after=derived[key],\n                        complete_forward_inverse=True))\n edit=spec["exact_edits"][0]\n need(len(spec["exact_edits"])==1 and once(derived["before"]["whole_utf8"].encode(),edit["before"].encode(),edit["after"].encode())==actual,\n      "entire original select-block change retained under current dispatch")\n adapted_model=once(model_raw,b\'"scanad3845_chain":int(m==1)\',b\'"gradient_query_state_r53_v1":int(m==1)\')\n relation=dict(schema="r54.c8fd.complete-current-getter-source-contract.v1",\n   original_verifier=dict(pin(model_raw),whole_utf8=model_raw.decode()),\n   current_bounded_verifier=dict(pin(adapted_model),whole_utf8=adapted_model.decode()),\n   complete_verifier_one_key_inverse=True,original_spec=dict(pin(spec_raw),whole_utf8=spec_raw.decode()),\n   current_spec=dict(pin(enc(derived)),whole_utf8=enc(derived).decode()),whole_body_edits=body_edits,\n   complete_current_getter=dict(pin(actual),whole_utf8=actual.decode()),\n   current_query_helper=dict(pin(current_definitions[QUERY]),whole_utf8=current_definitions[QUERY].decode()),\n   all_five_symbolic_query_paths=query_paths,delegated_original_chain=chain,\n   physical_additional_readonly_closure=physical_proof,semantic_additional_readonly_closure=semantic_proof,\n   current_physical_runtime=pin(physical_raw),current_semantic_runtime=pin(semantic_raw),\n   scope=dict(original_4640_states_and3_mutants_preserved=True,\n      new_successes_return_exact_one_without_writing=True,failed_new_checks_delegate_same_chain_arguments_and_state=True,\n      inherited_chain_normal_completion_no_mutation_contract_explicit=True,new_reads_may_trap_and_are_not_hidden=True,\n      whole_helper_equivalence_to_old_chain_claimed=False,normal_return_values=[0,1],\n      opaque_mode_parameter_classifies_selected_route_not_full_heap=True,full_Owner_or_native_execution_claimed=False))\n return dict(model=adapted_model,spec=enc(derived),relation=relation,query=current_definitions[QUERY])\n\ndef helper_controls(binding,vm_raw):\n V=module("_current_getter_original_vm",vm_raw);raw=binding["query"];body=raw.decode();MASK=(1<<64)-1\n states=set(itertools.product((0,1,MASK),repeat=3))\n cases={(a,b,c,r,d,k,p)for a,b,c in states for r in(4,5)for d in(5,6,7)for k in(0,1)for p in(10000,MASK-575)}\n for r in(0,1,64,65,MASK):cases.add((0,0,1,r,5,0,10000))\n for d in(0,4,MASK):cases.add((0,0,1,5,d,0,10000))\n for i in range(3):\n  s=[0,0,0,5,5,0,10000];s[i]=2;cases.add(tuple(s))\n class InjectedReadFailure(Exception):pass\n def run(st,at=None,program=body):\n  leaf,tracked,gradient,rank,dtype,chain,pointer=st\n  memory={pointer:rank,(pointer+576)&MASK:dtype};saved=dict(memory);callbacks=[]\n  def ext(name,args):\n   callbacks.append([name,list(args)])\n   if at is not None and len(callbacks)==at:raise InjectedReadFailure()\n   if name=="gradient_leaf_state_r53_v1":need(args==["s",11],"leaf arguments");return leaf\n   if name=="tracked_gradient_value_r54_v1":need(args==["s",11],"tracked arguments");return tracked\n   if name=="scanad3845_gradient":need(args==["s",11,0],"gradient arguments");return gradient\n   if name=="dptr":need(args==["s",11],"descriptor arguments");return pointer\n   if name=="getw":need(args[0]=="s"and args[1]in memory,"complete query read address");return memory[args[1]]\n   need(name==CHAIN and args==["s",11],"original delegated chain arguments");return chain\n  vm=V.VM(program,ext)\n  try:\n   answer=vm.run(["s",11]);need(at is None,"injected failure was reached")\n   need(memory==saved and vm.calls==callbacks,"no synthetic memory changes and entire real VM call trace")\n   return answer\n  except InjectedReadFailure:\n   need(at is not None and len(callbacks)==at and vm.calls==callbacks and memory==saved,"complete trap prefix and no hidden fallback")\n   return dict(injected_failure_call=at,calls=callbacks,memory_unchanged=True)\n records=[];prefixes={}\n for st in sorted(cases):\n  result=run(st);leaf,tracked,gradient,rank,dtype,chain,pointer=st\n  selected=leaf==1 or tracked==1 or gradient==1 and rank>4 and dtype in(5,6)\n  need(result["value"]==(1 if selected else chain)and result["value"]in(0,1),"complete current helper normal-return predicate")\n  records.append(dict(state=list(st),result=result,extra_success=selected))\n  for i in range(1,len(result["calls"])+1):\n   key=enc(result["calls"][:i])\n   if key not in prefixes:prefixes[key]=(st,i,result["calls"][:i])\n traps=[]\n for key,(st,index,prefix)in sorted(prefixes.items()):\n  got=run(st,index);need(got["calls"]==prefix,"every actual call failure prefix unchanged")\n  traps.append(dict(state=list(st),call=index,expected_calls=prefix,result=got))\n symbolic=check_query_control(raw)\n mutants=[\n  ("returned_two",b\'  result:u64 = const() {"value":1}\',b\'  result:u64 = const() {"value":2}\'),\n  ("non_one_leaf",b"  accepted:bool = compare.eq(leaf,one)",b"  accepted:bool = compare.gt(leaf,one)"),\n  ("non_one_tracked",b"  value_valid:bool = compare.eq(value,value_one)",b"  value_valid:bool = compare.gt(value,value_one)"),\n  ("non_one_gradient",b"  hqcomplete:bool = compare.eq(hqvalue,hqone)",b"  hqcomplete:bool = compare.gt(hqvalue,hqone)"),\n  ("rank_four",b"  vqhigh:bool = compare.gt(vqrank,vqfour)",b"  vqhigh:bool = compare.ge(vqrank,vqfour)"),\n  ("drop_bfloat",b"  vqfamily:bool = bool.or(vqhalf,vqbfloat)",b"  vqfamily:bool = bool.or(vqhalf,vqhalf)"),\n  ("admit_complex",b\'  vqsix:u64 = const() {"value":6}\',b\'  vqsix:u64 = const() {"value":7}\'),\n  ("dtype_address",b\'  vqtypeoff:u64 = const() {"value":576}\',b\'  vqtypeoff:u64 = const() {"value":575}\'),\n  ("gradient_shortcut",b"  branch hqcomplete r54_half_query_scope(hqs,hqn) active(hqs,hqn)",b"  branch hqcomplete yes() active(hqs,hqn)"),\n  ("lost_legacy_fallback",b"  ret(chain)",b"  ret(active_node)"),\n ]\n negative=[]\n for name,before,after in mutants:\n  changed=once(raw,before,after);failure=None\n  try:check_query_control(changed)\n  except (AssertionError,KeyError)as e:failure=dict(type=type(e).__name__,message=str(e))\n  need(failure is not None,"actual complete symbolic query mutant refused "+name)\n  negative.append(dict(name=name,whole_original=pin(raw),whole_mutant=dict(pin(changed),whole_utf8=changed.decode()),exact_edit=dict(before=before.decode(),after=after.decode()),rejection=failure))\n chain=binding["relation"]["delegated_original_chain"]["whole_function"]["whole_utf8"].encode()\n bad_chain=once(chain,b\'  a11:u64 = const() {"value":1}\',b\'  a11:u64 = const() {"value":2}\')\n try:chain_return_contract(bad_chain)\n except AssertionError as e:negative.append(dict(name="legacy_terminal_not_boolean",whole_mutant=dict(pin(bad_chain),whole_utf8=bad_chain.decode()),rejection=str(e)))\n else:raise AssertionError("legacy return-domain mutant accepted")\n physical={r["function"]:r["whole_utf8"].encode()for r in binding["relation"]["physical_additional_readonly_closure"]["functions"]}\n load_row=binding["relation"]["physical_additional_readonly_closure"]["only_buffer_accesses"][0];name=load_row["function"]\n original=physical[name];changed=once(original,b" = buffer.load(",b" = buffer.store(");physical[name]=changed\n try:readonly_closure(physical,ROOTS)\n except AssertionError as e:negative.append(dict(name="new_memory_write",function=name,whole_mutant=dict(pin(changed),whole_utf8=changed.decode()),rejection=str(e)))\n else:raise AssertionError("new write intrinsic accepted")\n need(len(negative)==12,"all twelve current getter helper contract rejections")\n return dict(schema="r54.c8fd.current-getter-helper-contract-controls.v1",\n   original_VM=pin(vm_raw),complete_five_path_symbolic_proof=symbolic,\n   complete_current_helper_states=records,complete_actual_call_failure_prefixes=traps,\n   negative_controls=negative,normal_state_count=len(records),failure_prefix_count=len(traps),\n   helper_execution_uses_bounded_leaf_tracked_gradient_and_original_chain_returns=True,\n   necessary_current_additional_callee_bodies_are_independently_closed_readonly=True,\n   descriptor_scenarios_are_cut_inputs_not_actual_Owner_heaps=True,\n   whole_current_helper_not_equated_to_old_chain=True,full_SOURCE_or_native_qualification=False)\n\ndef verify(binding,vm_raw,original_result):\n need(pin(vm_raw)==PINS["vm"],"same complete original VM")\n need(type(original_result)is dict and set(original_result)=={"states","mutations","external_callees_are_bounded_contracts","Owner_execution_claimed"},\n      "entire original getter result schema")\n need(len(original_result["states"])==4640 and len(original_result["mutations"])==3\n      and original_result["external_callees_are_bounded_contracts"]is True and original_result["Owner_execution_claimed"]is False,\n      "complete original bounded getter population")\n Current=module("_current_getter_same_full_population",binding["model"])\n result=Current.verify(binding["spec"].decode(),vm_raw.decode())\n need(len(result["states"])==4640 and len(result["mutations"])==3,"same actual current bounded population")\n normalized=copy.deepcopy(result);changes=[]\n def relation(now,old,path=()):\n  need(type(now)is type(old),"exact complete getter result type")\n  if type(now)is dict:\n   need(set(now)==set(old),"all getter result fields retained")\n   for k in now:relation(now[k],old[k],path+(k,))\n  elif type(now)is list:\n   need(len(now)==len(old),"all getter records retained")\n   for i in range(len(now)):\n    if type(now[i])is str and now[i]==QUERY and old[i]==CHAIN:\n     need(len(path)>=2 and path[-2]=="calls"and type(path[-1])is int and i==0 and len(now)==2 and now[1]==old[1]==["s",11],\n          "only the exact current getter call target in its full trace changes")\n     changes.append(dict(path=list(path+(i,)),before=old[i],after=now[i],arguments=copy.deepcopy(now[1])))\n     now[i]=old[i]\n    else:relation(now[i],old[i],path+(i,))\n  else:need(now==old,"every other original return, state, count and mutation field is identical")\n relation(normalized,original_result)\n need(changes and enc(normalized)==enc(original_result),"entire new 4640/3 result reconstructs the original whole result")\n forward=copy.deepcopy(original_result)\n for change in changes:\n  target=forward\n  for key in change["path"][:-1]:target=target[key]\n  key=change["path"][-1];need(target[key]==change["before"],"exact forward trace preimage");target[key]=change["after"]\n need(enc(forward)==enc(result),"complete reverse trace replay reconstructs every current record")\n controls=helper_controls(binding,vm_raw)\n return dict(schema="r54.c8fd.original-and-current-complete-getter-relation.v1",\n   original_complete_result=original_result,current_complete_result=result,\n   complete_current_source_and_contract=binding["relation"],all_record_call_target_changes=changes,\n   current_helper_contract_controls=controls,original_result_pin=pin(enc(original_result)),\n   current_result_pin=pin(enc(result)),normalized_original_pin=pin(enc(normalized)),\n   all_original4640_states_and3_mutants_executed_again=True,\n   current4640_states_and3_mutants_executed=True,\n   complete_forward_and_inverse=True,no_original_result_record_or_threshold_changed=True,\n   source_and_opaque_contract_relation_only=True,whole_helper_semantics_equal_claimed=False,\n   full_Owner_or_native_execution_claimed=False)\n\ndef ci_readonly_closure(definitions,roots):\n found={};todo=list(roots)\n while todo:\n  n=todo.pop()\n  if n in found:continue\n  need(n in definitions,"all additional validator callees defined "+n)\n  r=parse_body(definitions[n]);need(r["name"]==n,"one named complete definition");found[n]=r\n  for b in r["blocks"].values():\n   for line in b["lines"]:\n    a=re.fullmatch(r"\\w+:\\w+ = call\\([^)]*\\) (\\{.*\\})",line)\n    if a:\n     attrs=json.loads(a[1]);need(set(attrs)=={"function"}and type(attrs["function"])is str,"one direct call")\n     todo.append(attrs["function"])\n rows=[];graph={};buffer_loads=[];global_ops={}\n integer={"u8","u64","usize"}\n for name,d in found.items():\n  calls=[];edges=[];ops={};assignments=0;max_params=0;all_names=set(d["all_names"])\n  for block,q in d["blocks"].items():\n   scope=dict(q["params"]);ended=False;max_params=max(max_params,len(q["params"]))\n   def args(s):\n    ns=s.split(",")if s else[]\n    need(all(n in scope for n in ns),"all values locally declared")\n    return[scope[n]for n in ns]\n   def edge(n,s):\n    need(n in d["blocks"]and args(s)==[t for k,t in d["blocks"][n]["params"]],"whole typed CFG edge")\n    edges.append([block,n])\n   for line in q["lines"]:\n    need(not ended,"no instruction after terminator")\n    a=re.fullmatch(r"(\\w+):(\\w+) = ([\\w.]+)\\(([^)]*)\\)(?: (.*))?",line)\n    if a:\n     n,t,op,av,attrs=a.groups();ts=args(av)\n     need(t in integer|{"bool"}and n not in all_names,"unique typed assignment")\n     if op=="call":\n      attr=json.loads(attrs);need(set(attr)=={"function"}and attr["function"]in found,"complete recursive callee")\n      c=found[attr["function"]];need(ts==[ct for cn,ct in c["formal"]]and set(c["effects"])<=set(d["effects"]),"complete direct callee ABI")\n      rt=c["returns"][0];calls.append(dict(block=block,function=attr["function"],argument_types=ts,result_type=rt))\n     elif op=="const":\n      need(not ts and t in("u64","bool")and re.fullmatch(r\'\\{"value":(?:0|[1-9]\\d*|true|false)\\}\',attrs or""),"pure typed u64 or bool literal")\n      v=json.loads(attrs)["value"];need((t=="u64"and type(v)is int and 0<=v<(1<<64))or(t=="bool"and type(v)is bool),"exact typed constant domain");rt=t\n     elif op=="int.cast":\n      need(attrs==\'{"mode":"wrap"}\'and len(ts)==1 and ts[0]in integer and t in integer,"pure integer cast");rt=t\n     else:\n      need(attrs is None,"no hidden pure operation attributes")\n      if re.fullmatch(r"compare\\.(eq|ne|lt|le|gt|ge)",op):\n       need(len(ts)==2 and ts[0]==ts[1]and(ts[0]in integer or op in("compare.eq","compare.ne")and ts[0]=="bool"),"pure comparison");rt="bool"\n      elif op in("bool.and","bool.or"):need(ts==["bool","bool"],"pure Boolean operation");rt="bool"\n      elif op in("bit.and","bit.or","int.add.wrap","int.sub.wrap","int.mul.wrap","int.add.checked","int.mul.checked","int.div.checked","int.rem.checked","int.shl.checked","int.shr.checked"):\n       need(ts==["u64","u64"],"pure integer operation");rt="u64"\n      elif op=="select":need(len(ts)==3 and ts[0]=="bool"and ts[1]==ts[2],"pure select");rt=ts[1]\n      elif op=="buffer.load":\n       need(ts==["mutbuf","usize"]and t=="u8","read byte intrinsic only");rt="u8"\n       buffer_loads.append(dict(function=name,block=block,instruction=line))\n      else:raise AssertionError("write or unreviewed intrinsic "+op)\n     need(t==rt,"exact assignment type")\n     scope[n]=t;all_names.add(n);assignments+=1;ops[op]=ops.get(op,0)+1;global_ops[op]=global_ops.get(op,0)+1;continue\n    a=re.fullmatch(r"branch (\\w+) (\\w+)\\(([^)]*)\\) (\\w+)\\(([^)]*)\\)",line)\n    if a:\n     need(scope.get(a[1])=="bool","typed branch");edge(a[2],a[3]);edge(a[4],a[5]);ended=True;continue\n    a=re.fullmatch(r"jump (\\w+)\\(([^)]*)\\)",line)\n    if a:edge(a[1],a[2]);ended=True;continue\n    a=re.fullmatch(r"ret\\(([^)]*)\\)",line)\n    need(a is not None and args(a[1])==d["returns"],"complete typed return");ended=True\n   need(ended,"every block ends")\n  graph[name]=sorted({c["function"]for c in calls})\n  rows.append(dict(function=name,**pin(d["raw"]),whole_utf8=d["raw"].decode(),parameters=[t for n,t in d["formal"]],\n    returns=d["returns"],declared_effects=d["effects"],blocks=len(d["blocks"]),assignments=assignments,\n    ssa=len(all_names),max_parameters=max_params,operations=ops,complete_calls=calls,complete_typed_edges=edges))\n seen=set();active=set()\n def visit(n):\n  need(n not in active,"acyclic added-call graph")\n  if n in seen:return\n  active.add(n)\n  for c in graph[n]:visit(c)\n  active.remove(n);seen.add(n)\n for n in roots:visit(n)\n need(seen==set(found),"entire added closure")\n return dict(roots=list(roots),function_count=len(found),total_function_bytes=sum(len(r["raw"])for r in found.values()),\n   functions=sorted(rows,key=lambda r:r["function"]),all_operations=global_ops,only_buffer_accesses=buffer_loads,\n   complete_recursive_calls_closed=True,function_callgraph_acyclic=True,unknown_intrinsics=0,write_intrinsics=0,\n   declared_write_effect_not_used_as_proof=True)\n\n# Current147 binding extends the complete original contract above.\n# A selected copy54 path can publish/acquire a public reference.  It is not\n# included in the read-only closure and is not equated with the old fallback.\nCI147_PINS={\n "original_contract":{"bytes":26969,"sha256":"552c3fe36bd3c98a17e308b5e9b163191030206e1f49df043a719670d5b60d30"},\n "previous_physical":{"bytes":15711275,"sha256":"1cf8f396d9e480e1ff2436d54e042daa4ed3f01b18b06ea3abc283431c50a755"},\n "previous_semantic":{"bytes":15727498,"sha256":"d69640eab3b96bce0aa8ccb3cf5982c297485d90b451de8384590b298fcf4f12"},\n "physical":{"bytes":15697409,"sha256":"38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6"},\n "semantic":{"bytes":15713632,"sha256":"45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c"},\n "source_relation":{"bytes":5854320,"sha256":"9e9343ad024be2db2105ccaef2f1b25040852469e2e059dca33c47801babdc5f"},\n "getter":{"bytes":9749,"sha256":"b914dc529b59f5136609c2be27e534ac6b9928cbd472c5840eabad9db768e368"}}\n\ndef ci_complete_definitions(raw):\n starts=list(re.finditer(rb"(?m)^fn (\\w+)\\(",raw));result={}\n for i,m in enumerate(starts):\n  start=m.start();line_end=raw.find(b"\\n",start);need(line_end>=0,"complete function header")\n  if b" external()"in raw[start:line_end]:continue\n  end=raw.find(b"\\nend\\n",line_end)\n  need(end>=0 and(i+1==len(starts)or end<starts[i+1].start()),"entire framed HIA function")\n  name=m[1].decode();need(name not in result,"unique complete definition");result[name]=raw[start:end+5]\n return result\n\ndef ci_whole_step(raw,before,after,label):\n result=once(raw,before,after)\n return result,dict(label=label,before=dict(pin(raw),whole_utf8=raw.decode()),\n  after=dict(pin(result),whole_utf8=result.decode()),edit=dict(before=before.decode(),after=after.decode()),\n  complete_forward_inverse=True)\n\ndef derive_binding_current147(old_definitions,current_definitions,physical_raw,semantic_raw,model_raw,spec_raw,vm_raw,bridge):\n need(type(bridge)is dict and set(bridge)=={"previous_current_definitions","previous_physical_raw","previous_semantic_raw","current_source_relation_raw","original_contract_raw"},"complete explicit Getter147 bridge")\n for key,raw in(("original_contract",bridge["original_contract_raw"]),("previous_physical",bridge["previous_physical_raw"]),\n   ("previous_semantic",bridge["previous_semantic_raw"]),("physical",physical_raw),("semantic",semantic_raw),\n   ("source_relation",bridge["current_source_relation_raw"])):\n  need(type(raw)is bytes and pin(raw)==CI147_PINS[key],"whole current Getter147 input "+key)\n prior_defs=bridge["previous_current_definitions"]\n need(prior_defs==ci_complete_definitions(bridge["previous_semantic_raw"]),"all previous semantic definitions")\n need(current_definitions==ci_complete_definitions(semantic_raw)and len(current_definitions)==4470,"all current4470 semantic definitions")\n previous=derive_binding(old_definitions,prior_defs,bridge["previous_physical_raw"],bridge["previous_semantic_raw"],model_raw,spec_raw,vm_raw)\n actual=current_definitions[TARGET];prior=prior_defs[TARGET]\n need(pin(actual)==CI147_PINS["getter"]and actual==body_from_runtime(physical_raw,TARGET),"whole current9749 getter in both source domains")\n need(prior==previous["relation"]["complete_current_getter"]["whole_utf8"].encode(),"exact original5245 current endpoint")\n edge_before=b"  branch strided_ok strided_get(ss,sn) previous(ss,sh)"\n edge_after=b"  branch strided_ok strided_get(ss,sn) copy54_select(ss,sh,sn)"\n x,edge_inverse=ci_whole_step(prior,edge_before,edge_after,"only original strided false edge selects copy54")\n marker=b"block copy54_select(";need(actual.count(marker)==1 and actual.endswith(b"end\\n"),"whole unique copy54 extension")\n extension=actual[actual.index(marker):-4]\n x,append_inverse=ci_whole_step(x,b"end\\n",extension+b"end\\n","entire copy54 CFG appended")\n need(x==actual,"all original getter instructions retained outside the one explicit edge")\n for name,key in((QUERY,"query"),(CHAIN,"chain")):\n  need(current_definitions[name]==prior_defs[name]and pin(current_definitions[name])==PINS[key]\n   and body_from_runtime(physical_raw,name)==current_definitions[name],"unchanged whole query/chain "+name)\n physical_defs=ci_complete_definitions(physical_raw)\n current_proofs={"physical":ci_readonly_closure(physical_defs,ROOTS),"semantic":ci_readonly_closure(current_definitions,ROOTS)}\n changed={}\n for domain,total in(("physical",161893),("semantic",162534)):\n  proof=current_proofs[domain];old=previous["relation"][domain+"_additional_readonly_closure"]\n  need(proof["function_count"]==36 and proof["total_function_bytes"]==total,"whole current36 "+domain+" readonly closure")\n  a={r["function"]:r for r in old["functions"]};b={r["function"]:r for r in proof["functions"]}\n  need(set(a)==set(b),"same complete36 readonly callee population")\n  names=sorted(n for n in a if a[n]["whole_utf8"]!=b[n]["whole_utf8"])\n  need(names==["ranknf64suffix_geometry","scanad3845_basic"],"only two exact current readonly bodies changed")\n  changed[domain]=[dict(function=n,before=a[n],after=b[n])for n in names]\n  need(proof["all_operations"].get("int.add.checked")==1 and proof["all_operations"].get("int.mul.checked")==1,"exact checked arithmetic occurrence counts")\n derived=json.loads(previous["spec"]);derived["schema"]="heptatorch.current110.getter147.bounded-spec.v1"\n derived["current_physical_runtime"]=pin(physical_raw);derived["current_semantic_runtime"]=pin(semantic_raw)\n derived["explicit_kind_zero_embedding"]={"descriptor_offset":40,"value":0,"scope":"Original route-classification population only; copy-kind43 is checked separately."}\n edit=derived["exact_edits"][0]\n synthetic_before=once(actual,edit["after"].encode(),edit["before"].encode())\n need(once(synthetic_before,edit["before"].encode(),edit["after"].encode())==actual,"entire original integer dtype edit retained")\n derived["before"]=dict(pin(synthetic_before),whole_utf8=synthetic_before.decode())\n derived["after"]=dict(pin(actual),whole_utf8=actual.decode())\n model,model_inverse=ci_whole_step(previous["model"],b"10360:b,0:e};saved=dict(mem)",b"10360:b,10040:0,0:e};saved=dict(mem)","explicit zero kind in original4640 route-classification memory")\n need(once(model,b"10360:b,10040:0,0:e};saved=dict(mem)",b"10360:b,0:e};saved=dict(mem)")==previous["model"],"whole original matrix code remains")\n relation=dict(schema="heptatorch.current110.getter147.source-contract.v1",\n  original_contract=CI147_PINS["original_contract"],previous_source_contract=previous["relation"],\n  previous_physical=CI147_PINS["previous_physical"],previous_semantic=CI147_PINS["previous_semantic"],\n  current_physical=pin(physical_raw),current_semantic=pin(semantic_raw),complete_source_relation=pin(bridge["current_source_relation_raw"]),\n  complete_getter=dict(pin(actual),whole_utf8=actual.decode()),whole_getter_forward_inverse=[edge_inverse,append_inverse],\n  current_model=dict(pin(model),whole_utf8=model.decode()),whole_model_forward_inverse=model_inverse,\n  current_spec=dict(pin(enc(derived)),whole_utf8=enc(derived).decode()),current_readonly_closures=current_proofs,\n  complete_readonly_body_changes=changed,query_paths=check_query_control(current_definitions[QUERY]),\n  delegated_chain=chain_return_contract(current_definitions[CHAIN]),\n  scope=dict(original4640_and3_retained=True,zero_kind_embedding_explicit=True,\n   copy54_branch_may_publish_or_acquire=True,whole_getter_readonly_claimed=False,\n   new_copy54_body_equated_with_old_fallback=False,full_heap_or_native_qualification=False))\n return dict(model=model,spec=enc(derived),relation=relation,query=current_definitions[QUERY],previous_binding=previous)\n\ndef ci_trace_relation(current,previous):\n need(set(current)==set(previous)=={"states","mutations","external_callees_are_bounded_contracts","Owner_execution_claimed"},"whole matrix result schema")\n need(len(current["states"])==len(previous["states"])==4640 and len(current["mutations"])==len(previous["mutations"])==3,"whole original populations")\n changes=[]\n def pair(now,old,state,path):\n  need(type(now)is dict and set(now)==set(old)=={"value","calls"}and now["value"]==old["value"],"same complete route return")\n  a=old["calls"];b=now["calls"];tail=["scanad3845_previous_gradient_get_public",["s",101]]\n  expected=a\n  if a and a[-1]==tail:\n   extra=[["dptr",["s",11]],["getw",["s",10000]]]\n   if 4<state[1]<=64:extra.append(["getw",["s",10040]])\n   expected=a[:-1]+extra+[tail]\n  need(b==expected,"exact current fallback read sequence and original call order")\n  if a!=b:changes.append(dict(path=list(path+("calls",)),before=copy.deepcopy(a),after=copy.deepcopy(b),state=list(state)))\n for i,(now,old)in enumerate(zip(current["states"],previous["states"])):\n  need(type(now)is list and len(now)==len(old)==4 and now[0]==old[0]and now[3]==old[3],"every exact original getter state and classification")\n  pair(now[1],old[1],now[0],("states",i,1));pair(now[2],old[2],now[0],("states",i,2))\n for i,(now,old)in enumerate(zip(current["mutations"],previous["mutations"])):\n  need(set(now)==set(old)=={"name","state","rejected","mutant","required"},"whole original mutation schema")\n  need(all(now[k]==old[k]for k in("name","state","rejected")),"all original mutation witnesses retained")\n  for k in("mutant","required"):pair(now[k],old[k],now["state"],("mutations",i,k))\n normalized=copy.deepcopy(current);forward=copy.deepcopy(previous)\n def assign(obj,path,expected,replacement):\n  for k in path[:-1]:obj=obj[k]\n  need(obj[path[-1]]==expected,"whole trace inverse exact preimage");obj[path[-1]]=copy.deepcopy(replacement)\n for r in changes:\n  assign(normalized,r["path"],r["after"],r["before"]);assign(forward,r["path"],r["before"],r["after"])\n need(changes and enc(normalized)==enc(previous)and enc(forward)==enc(current),"every current result byte reconstructs the prior whole result and back")\n return dict(complete_trace_changes=changes,previous_result=pin(enc(previous)),current_result=pin(enc(current)),\n  normalized_previous=pin(enc(normalized)),complete_forward_inverse=True,all_original_result_fields_compared=True)\n\ndef ci_copy54_controls(binding,vm_raw):\n V=module("_current147_original_vm",vm_raw);raw=binding["relation"]["complete_getter"]["whole_utf8"].encode();body=raw.decode();MAX=(1<<64)-1\n # Fields are explicit bounded external-contract inputs, never asserted to be\n # reachable full Owner heaps.  Every callback and memory effect is retained.\n fields=("dtype","rank","kind","error_before","graph_result","error_after_graph","gradient","gradient_result","gradient_error","requires","refs","public_count")\n base=(0,5,43,0,2,0,12,1,0,0,1,0)\n variations=[{}, {"public_count":1},{"public_count":MAX},{"error_before":1},{"error_before":MAX},\n  {"graph_result":0},{"graph_result":1},{"graph_result":3},{"graph_result":MAX},\n  {"error_after_graph":1},{"error_after_graph":MAX},{"gradient":0},\n  {"gradient_result":0},{"gradient_result":2},{"gradient_result":MAX},\n  {"requires":1},{"requires":MAX},{"refs":0},{"refs":2},{"refs":MAX},\n  {"gradient_result":0,"gradient_error":7},{"error_before":7,"graph_result":0,"error_after_graph":9}]\n cases=set()\n for dtype,rank,kind,changes in itertools.product((0,4,5,6,13),(0,4,5,64,65,MAX),(0,42,43,44),variations):\n  row=dict(zip(fields,base));row.update(changes);row.update(dtype=dtype,rank=rank,kind=kind);cases.add(tuple(row[k]for k in fields))\n def expected(st):\n  q=dict(zip(fields,st));error=q["error_before"];result=401;route="legacy";calls=[]\n  if 4<q["rank"]<=64 and q["kind"]==43 and q["dtype"]in(0,4):\n   calls.append("normalization_cast_graph_r46_v1");error=q["error_after_graph"]\n   if q["graph_result"]!=2 or q["error_before"]!=0 or error!=0:\n    error=q["error_before"];calls.append("putw")\n   elif q["gradient"]==0:result=0;route="empty"\n   else:\n    calls.append("ranknmmad3128_gradient");error=q["gradient_error"]\n    if q["gradient_result"]!=1 or q["requires"]!=0 or q["refs"]!=1:error=0;calls.append("putw")\n    else:\n     calls.append("native_softmin_protocol_public_count")\n     if q["public_count"]==0:route="publish";result=501;calls.append("ranknmmad3128_publish")\n     else:route="acquire";result=502;calls.append("native_softmin_protocol_public_acquire")\n  return dict(value=result,error=error,route=route,copy_calls=calls)\n def run(st,program=body):\n  q=dict(zip(fields,st));memory={0:q["error_before"],10000:q["rank"],10576:q["dtype"],10040:q["kind"],10384:q["gradient"],20032:q["requires"],20400:q["refs"],20200:77};before=dict(memory)\n  callbacks=[]\n  def ext(name,a):\n   callbacks.append([name,list(a)])\n   if name=="rankn_previous_public_node":need(a==["s",101],"same public handle");return 11\n   if name=="dptr":need(a[0]=="s"and a[1]in(11,12),"declared descriptor node");return{11:10000,12:20000}[a[1]]\n   if name=="getw":need(a[0]=="s"and a[1]in memory,"complete explicit descriptor read");return memory[a[1]]\n   if name in(QUERY,"r41_selfmul_valid","stridedretain60025_view_valid"):\n    need(a==["s",11],"original classifiers arguments");return 0\n   if name=="scanad3845_previous_gradient_get_public":need(a==["s",101],"original fallback handle");return 401\n   if name=="normalization_cast_graph_r46_v1":\n    need(a==["s",11],"entire copy graph validation arguments");memory[0]=q["error_after_graph"];return q["graph_result"]\n   if name=="putw":need(len(a)==3 and a[:2]==["s",0],"only explicit error word restoration");memory[0]=a[2];return 0\n   if name=="ranknmmad3128_gradient":\n    need(a==["s",12,0],"complete gradient validation arguments");memory[0]=q["gradient_error"];return q["gradient_result"]\n   if name=="native_softmin_protocol_public_count":need(a==[77],"same complete binding word");return q["public_count"]\n   if name=="ranknmmad3128_publish":need(a==["s",12],"same gradient publication arguments");return 501\n   if name=="native_softmin_protocol_public_acquire":need(a==["s",12,1],"same one-reference acquisition arguments");return 502\n   raise AssertionError("unmodelled copy54 callee "+name)\n  vm=V.VM(program,ext);answer=vm.run(["s",101]);need(answer["calls"]==callbacks==vm.calls,"all real original VM callback records")\n  return dict(result=answer,memory_before=before,memory_after=dict(memory))\n def check(st,got):\n  e=expected(st);need(got["result"]["value"]==e["value"]and got["memory_after"][0]==e["error"],"complete copy54 route and error restoration")\n  need({k:v for k,v in got["memory_before"].items()if k!=0}=={k:v for k,v in got["memory_after"].items()if k!=0},"all other bounded descriptor cells retained")\n  relevant={"normalization_cast_graph_r46_v1","putw","ranknmmad3128_gradient","native_softmin_protocol_public_count","ranknmmad3128_publish","native_softmin_protocol_public_acquire"}\n  need([c[0]for c in got["result"]["calls"]if c[0]in relevant]==e["copy_calls"],"all selected branch calls in exact original order")\n  fallback=[c for c in got["result"]["calls"]if c[0]=="scanad3845_previous_gradient_get_public"]\n  need(fallback==([["scanad3845_previous_gradient_get_public",["s",101]]]if e["route"]=="legacy"else[]),"no unexpected fallback after selected copy54 branch")\n  return e\n records=[];counts={}\n for st in sorted(cases):\n  got=run(st);oracle=check(st,got);counts[oracle["route"]]=counts.get(oracle["route"],0)+1\n  records.append(dict(state=dict(zip(fields,st)),expected=oracle,actual=got))\n def witness(**changes):\n  d=dict(zip(fields,base));d.update(changes);return tuple(d[k]for k in fields)\n mutants=[\n  ("rank_lower",b"c54high:bool = compare.gt(c54rank,c54four)",b"c54high:bool = compare.ge(c54rank,c54four)",witness(rank=4)),\n  ("rank_upper",b"c54bounded:bool = compare.le(c54rank,c54sixtyfour)",b"c54bounded:bool = compare.lt(c54rank,c54sixtyfour)",witness(rank=64)),\n  ("copy_kind",b\'c54tag:u64 = const() {"value":43}\',b\'c54tag:u64 = const() {"value":42}\',witness()),\n  ("f32_dtype",b"c54f32:bool = compare.eq(c54dv,c54dz)",b"c54f32:bool = compare.eq(c54dv,c54dfour)",witness()),\n  ("f64_dtype",b"c54f64:bool = compare.eq(c54dv,c54dfour)",b"c54f64:bool = compare.eq(c54dv,c54dz)",witness(dtype=4)),\n  ("graph_exact_two",b"c54valid:bool = compare.eq(c54graph,c54two)",b"c54valid:bool = compare.ge(c54graph,c54two)",witness(graph_result=3)),\n  ("original_error",b"c54clean_before:bool = compare.eq(c54before,c54gz)",b\'c54clean_before:bool = const() {"value":true}\',witness(error_before=1)),\n  ("graph_error",b"c54clean_after:bool = compare.eq(c54after,c54gz)",b\'c54clean_after:bool = const() {"value":true}\',witness(error_after_graph=1)),\n  ("empty_gradient",b"c54qempty:bool = compare.eq(c54qg,c54qzero)",b\'c54qempty:bool = const() {"value":false}\',witness(gradient=0)),\n  ("gradient_exact_one",b"c54vvalid:bool = compare.eq(c54vwhole,c54vone)",b"c54vvalid:bool = compare.ge(c54vwhole,c54vone)",witness(gradient_result=2)),\n  ("plain_gradient",b"c54pplain:bool = compare.eq(c54preq,c54pzero)",b\'c54pplain:bool = const() {"value":true}\',witness(requires=1)),\n  ("single_reference",b"c54psingle:bool = compare.eq(c54prefs,c54pone)",b"c54psingle:bool = compare.ge(c54prefs,c54pone)",witness(refs=2)),\n  ("restore_prior_error",b"call(c54rs,c54rz,c54error)",b"call(c54rs,c54rz,c54rz)",witness(error_before=7,graph_result=0,error_after_graph=9)),\n  ("bound_reference",b"c54q_a16:bool = compare.eq(c54q_a14,c54q_a15)",b\'c54q_a16:bool = const() {"value":true}\',witness(public_count=1)),\n  ("acquire_exactly_one",b\'c54q_a18:u64 = const() {"value":1}\',b\'c54q_a18:u64 = const() {"value":2}\',witness(public_count=1))]\n rejected=[]\n for name,before,after,st in mutants:\n  changed=once(raw,before,after);failure=None;got=None\n  try:got=run(st,changed.decode());check(st,got)\n  except (AssertionError,KeyError)as e:failure=dict(type=type(e).__name__,message=str(e))\n  need(failure is not None,"changed copy54 branch must violate its exact bounded witness "+name)\n  rejected.append(dict(name=name,state=dict(zip(fields,st)),whole_mutant=dict(pin(changed),whole_utf8=changed.decode()),edit=dict(before=before.decode(),after=after.decode()),actual=got,rejection=failure))\n need(len(records)==2640 and len(rejected)==15 and set(counts)=={"legacy","empty","publish","acquire"},"complete declared copy54 matrix and guard refusals")\n return dict(schema="heptatorch.current110.getter147.copy54-bounded-controls.v1",original_VM=pin(vm_raw),complete_getter=pin(raw),\n  fields=list(fields),states=records,counts=counts,negative_controls=rejected,\n  descriptor_states_are_explicit_contract_cuts=True,graph_gradient_and_reference_callees_are_opaque=True,\n  all_call_arguments_order_and_error_word_effects_observed=True,publication_or_acquisition_heap_effects_not_claimed=True,\n  valid_Owner_heap_reachability_not_claimed=True,full_SOURCE_or_native_qualification=False)\n\ndef ci_checked_intrinsic_controls(binding,vm_raw):\n V=module("_current147_original_vm_arithmetic",vm_raw);MAX=(1<<64)-1;records=[]\n def body(op):return("fn checked_test(a:u64,b:u64) -> (u64) effects(trap) entry(start)\\nblock start(a:u64,b:u64)\\n  r:u64 = "+op+"(a,b)\\n  ret(r)\\nend\\n").encode()\n def no_call(name,args):raise AssertionError("pure arithmetic cannot invoke an external callback")\n for op in("int.add.checked","int.mul.checked"):\n  raw=body(op);proof=ci_readonly_closure({"checked_test":raw},("checked_test",))\n  for a,b in((0,0),(0,MAX),(1,1),(1,MAX),(MAX,0),(MAX,1),(MAX,2),(MAX,MAX),(1<<32,1<<32),(MAX-1,1)):\n   expected=a+b if op=="int.add.checked"else a*b;vm=V.VM(raw.decode(),no_call);got=None;failure=None\n   try:got=vm.run([a,b])\n   except AssertionError as e:failure=dict(type=type(e).__name__,message=str(e))\n   need(vm.calls==[],"complete checked arithmetic is callback-free")\n   if expected>MAX:need(failure is not None,"checked overflow is a trap")\n   else:need(failure is None and got=={"value":expected,"calls":[]},"same complete checked arithmetic result")\n   records.append(dict(operation=op,arguments=[a,b],expected_unbounded_integer=expected,overflow=expected>MAX,result=got,failure=failure,source=pin(raw)))\n negatives=[]\n physical={r["function"]:r["whole_utf8"].encode()for r in binding["relation"]["current_readonly_closures"]["physical"]["functions"]}\n load=binding["relation"]["current_readonly_closures"]["physical"]["only_buffer_accesses"][0];name=load["function"]\n changed=once(physical[name],b" = buffer.load(",b" = buffer.store(");bad=dict(physical);bad[name]=changed\n try:ci_readonly_closure(bad,ROOTS)\n except AssertionError as e:\n  need("write or unreviewed intrinsic buffer.store"in str(e),"actual new closure reaches and rejects the inserted write")\n  negatives.append(dict(name="current_closure_memory_write",function=name,whole_mutant=dict(pin(changed),whole_utf8=changed.decode()),rejection=str(e)))\n else:raise AssertionError("current memory write accepted")\n good=body("int.add.checked")\n for label,raw in(("unknown_intrinsic",good.replace(b"int.add.checked",b"int.unknown.checked")),\n  ("checked_boolean_argument",good.replace(b"a:u64",b"a:bool")),\n  ("boolean_in_u64_literal",b\'fn literal() -> (u64) effects(trap) entry(start)\\nblock start()\\n  a:u64 = const() {"value":true}\\n  ret(a)\\nend\\n\'),\n  ("integer_in_bool_literal",b\'fn literal() -> (bool) effects(trap) entry(start)\\nblock start()\\n  a:bool = const() {"value":1}\\n  ret(a)\\nend\\n\')):\n  name=parse_body(raw)["name"];failure=None\n  try:ci_readonly_closure({name:raw},(name,))\n  except AssertionError as e:failure=str(e)\n  need(failure is not None,"exact new pure intrinsic type/domain refusal "+label)\n  negatives.append(dict(name=label,whole_mutant=dict(pin(raw),whole_utf8=raw.decode()),rejection=failure))\n bool_rows=[]\n for value in("true","false"):\n  raw=(\'fn literal() -> (bool) effects(trap) entry(start)\\nblock start()\\n  a:bool = const() {"value":\'+value+\'}\\n  ret(a)\\nend\\n\').encode()\n  proof=ci_readonly_closure({"literal":raw},("literal",));got=V.VM(raw.decode(),no_call).run([])\n  need(got=={"value":value=="true","calls":[]},"exact typed Boolean literal")\n  bool_rows.append(dict(source=dict(pin(raw),whole_utf8=raw.decode()),proof=proof,result=got))\n need(len(records)==20 and len(negatives)==5,"all checked arithmetic and typed literal controls")\n return dict(checked_arithmetic=records,typed_boolean_literals=bool_rows,negative_controls=negatives,\n  original_VM=pin(vm_raw),whole_getter_readonly_claimed=False)\n\ndef verify_current147(binding,vm_raw,original_result):\n need(pin(vm_raw)==PINS["vm"],"same complete original VM")\n prior=verify(binding["previous_binding"],vm_raw,original_result)\n Current=module("_current147_complete_original_getter_population",binding["model"])\n current=Current.verify(binding["spec"].decode(),vm_raw.decode())\n trace=ci_trace_relation(current,prior["current_complete_result"])\n copy_controls=ci_copy54_controls(binding,vm_raw);arithmetic=ci_checked_intrinsic_controls(binding,vm_raw)\n return dict(schema="heptatorch.current110.getter147.complete-bounded-relation.v1",\n  previous_complete_relation=prior,current_complete_result=current,\n  complete_source_and_contract=binding["relation"],complete_fallback_trace_relation=trace,\n  complete_copy54_bounded_controls=copy_controls,complete_checked_intrinsic_controls=arithmetic,\n  original4640_states_and3_mutants_executed=True,previous4640_states_and3_mutants_executed=True,\n  current4640_states_and3_mutants_executed=True,original12_helper_rejections_preserved=True,\n  current_copy54_states=2640,current_copy54_rejections=15,current_intrinsic_rejections=5,\n  no_original_record_or_comparison_predicate_removed=True,all_record_forward_inverses_complete=True,\n  whole_getter_readonly_claimed=False,opaque_contract_cut_scope_explicit=True,\n  actual_Owner_heap_equivalence_claimed=False,full_SOURCE_admission=None,original32_admission=None,native_admission=None)\n'

def current_asset_rows(value):
 rows={}
 def walk(v):
  if type(v)is dict:
   if {"path","bytes","sha256"}<=set(v):
    row=dict(path=v["path"],**ident(v))
    need(row["path"]not in rows or rows[row["path"]]==row,"one complete current asset identity per path")
    rows[row["path"]]=row
   for x in v.values():walk(x)
  elif type(v)is list:
   for x in v:walk(x)
 walk(value)
 return rows

def current_decode(raw,expected):
 z=zlib.decompressobj();body=z.decompress(raw,expected["bytes"]+1)
 need(z.eof and not z.unused_data and not z.unconsumed_tail,"one complete bounded current input")
 body+=z.flush();need(pin(body)==ident(expected),"complete current decoded identity");return body

def positioned_union_inverse(semantic,union,baseline):
 need(len(union["functions"])==147 and len(union["new_helpers"])==14,"complete current147 functions and14 helpers")
 body=semantic;steps=[]
 for name,row in union["functions"].items():
  a,b=(row[key]["text"].encode()for key in("before","after"))
  need(pin(a)==ident(row["before"])and pin(b)==ident(row["after"]),"whole current union function endpoints")
  need(body.count(b)==1,"one complete current union after body")
  at=body.index(b);next_body=body[:at]+a+body[at+len(b):]
  steps.append(dict(kind="function",name=name,offset=at,before=pin(body),after=pin(next_body),removed=pin(b),inserted=pin(a)))
  body=next_body
 helpers=[]
 for name,row in union["new_helpers"].items():
  raw=row["text"].encode();need(pin(raw)==ident(row)and body.count(raw)==1,"one complete actual helper insertion")
  helpers.append((body.index(raw),name,raw))
 for at,name,raw in sorted(helpers,reverse=True):
  need(body[at:at+len(raw)]==raw,"complete helper at its real current position")
  next_body=body[:at]+body[at+len(raw):]
  steps.append(dict(kind="helper",name=name,offset=at,before=pin(body),after=pin(next_body),removed=pin(raw)))
  body=next_body
 need(body==baseline,"entire current semantic runtime inverses to the original4456 baseline")
 replay=body
 for step in reversed(steps):
  need(pin(replay)==step["after"],"complete inverse stage before positional replay")
  at=step["offset"];name=step["name"]
  if step["kind"]=="helper":
   raw=union["new_helpers"][name]["text"].encode();replay=replay[:at]+raw+replay[at:]
  else:
   a,b=(union["functions"][name][key]["text"].encode()for key in("before","after"))
   need(replay[at:at+len(a)]==a,"complete current union function replay preimage")
   replay=replay[:at]+b+replay[at+len(a):]
  need(pin(replay)==step["before"],"complete positional replay stage")
 need(replay==semantic,"every original function and fourteen real helper insertion positions reconstruct current semantic bytes")
 return dict(steps=steps,whole_before=pin(baseline),whole_after=pin(semantic),
             full_forward_inverse=True,helper_positions_not_assumed_to_be_at_tail=True)

def bind_current(context,semantic,after_rows,fixed,root,out,read,put,packed,M,owner_base,combined_raw,old_current):
 controls=context["current_controls"]
 need(type(controls)is dict and set(controls)=={"schema","manifest","source","core","source_unit"}
      and controls["schema"]=="r47.current47.core-control-binding.v1"
      and controls["source_unit"]==CURRENT_UNIT,"complete explicit current Core control binding")
 need(ident(controls["manifest"])==CURRENT_MANIFEST,"fixed current five-group asset manifest")
 manifest_raw=read(controls["manifest"]["path"],controls["manifest"]);manifest=json.loads(manifest_raw)
 need(manifest["schema"]=="r54.c8fd.five-group-fixed-assets.v1"
      and manifest["resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)
      and manifest["source_unit"]==CURRENT_UNIT and manifest["full_SOURCE_admission"]is None and manifest["preparation_state"]=="PREPARED_INPUTS_ONLY",
      "current assets are inputs to this actual SOURCE, without transferred qualification")
 groups=context["current_after"]
 need(set(groups)=={g for g,_,_ in GROUPS}and set(after_rows)==set(groups),"complete current110 membership")
 for g,directory,count in GROUPS:
  need(len(groups[g])==len(after_rows[g])==count and set(groups[g])==set(after_rows[g]),"complete actual current group")
  for name,raw in groups[g].items():need(type(raw)is bytes and pin(raw)==ident(after_rows[g][name]),"every complete current physical member "+g+"/"+name)
 need(pin(groups["source82"][RP])==manifest["physical_runtime"],"current exact physical runtime")
 inputs={}
 for name,row in manifest["owner"]["files"].items():inputs[name]=read(row["path"],row)
 need(inputs["baseline"]==owner_base and inputs["old_spec"]==combined_raw,
      "whole reproduced original e09 Owner baseline and19-row spec")
 prior130_layer=manifest["owner"]["current_layer"];prior130_inputs={}
 need(set(prior130_layer)=={"relation","semantic","union","current","difference"},"all five original130 assets retained")
 for name in("relation","semantic","union"):prior130_inputs[name]=read(prior130_layer[name]["path"],prior130_layer[name])
 for name in("current","difference"):prior130_inputs[name]=current_decode(read(prior130_layer[name]["compressed"]["path"],prior130_layer[name]["compressed"]),prior130_layer[name]["decoded"])
 layer=manifest["owner"]["current134_layer"];layer_inputs={}
 need(set(layer)=={"relation","semantic","union","current","difference","relation134","relation132"},"all seven current134 assets")
 for name in("relation","semantic","union"):layer_inputs[name]=read(layer[name]["path"],layer[name])
 for name in("current","difference","relation134","relation132"):layer_inputs[name]=current_decode(read(layer[name]["compressed"]["path"],layer[name]["compressed"]),layer[name]["decoded"])
 prior134_layer=layer;prior134_inputs=layer_inputs
 layer=manifest["owner"]["current147_layer"];layer_inputs={}
 need(set(layer)=={"relation","semantic","union","current","difference","source_relation","previous_physical"},"all seven explicit current147 inputs")
 for name in("relation","semantic","union","source_relation","previous_physical"):layer_inputs[name]=read(layer[name]["path"],layer[name])
 for name in("current","difference"):layer_inputs[name]=current_decode(read(layer[name]["compressed"]["path"],layer[name]["compressed"]),layer[name]["decoded"])
 need(layer_inputs["semantic"]==semantic,"complete actual current4470 semantic parameter")
 union=json.loads(layer_inputs["union"]);prior_union=json.loads(inputs["union"]);baseline=M.parse_source(owner_base);current=M.parse_source(semantic);prior47=M.parse_source(inputs["semantic"])
 need(len(baseline["definitions"])==4456 and len(prior47["definitions"])==4461 and len(current["definitions"])==4470
      and pin(owner_base)==ident(union["parent_runtime"])==ident(prior_union["parent_runtime"]),"complete original4456/prior4461/current4470 populations")
 need(apply_dictionary(baseline["definitions"],prior_union)==prior47["definitions"]and len(prior_union["functions"])==70 and len(prior_union["new_helpers"])==5,"all prior70plus5 definitions reconstructed")
 need(apply_dictionary(baseline["definitions"],union)==current["definitions"]and len(union["functions"])==147 and len(union["new_helpers"])==14,"every current4470 definition from complete147plus14 union")
 prior130_union=json.loads(prior130_inputs["union"]);prior130_definitions=apply_dictionary(baseline["definitions"],prior130_union)
 need(len(prior130_union["functions"])==130 and len(prior130_union["new_helpers"])==14 and len(prior130_definitions)==4470,"entire original130plus14 source composition retained")
 need(layer_inputs["relation"][:len(prior130_inputs["relation"])]==prior130_inputs["relation"],"whole original130 relation preserved as the new source prefix")
 prior134_union=json.loads(prior134_inputs["union"]);prior134_definitions=apply_dictionary(baseline["definitions"],prior134_union)
 need(len(prior134_union["functions"])==134 and len(prior134_union["new_helpers"])==14 and len(prior134_definitions)==4470
      and prior134_definitions==M.parse_source(prior134_inputs["semantic"])["definitions"],"all original134plus14 complete semantic definitions retained")
 need(layer_inputs["relation"][:len(prior134_inputs["relation"])]==prior134_inputs["relation"],"entire original134 relation retained as exact source prefix")
 OwnerCurrentRelation=module("_current147_to134_to132_to130_to_prior70_owner_relation",layer_inputs["relation"],layer["relation"]["path"])
 prior134_bridge=dict(original_relation_raw=prior130_inputs["relation"],prior130_current_raw=prior130_inputs["current"],prior130_difference_raw=prior130_inputs["difference"],
                   prior130_union_raw=prior130_inputs["union"],prior130_semantic_raw=prior130_inputs["semantic"],current_semantic_raw=prior134_inputs["semantic"],
                   prior130_definitions=prior130_definitions,relation134_raw=prior134_inputs["relation134"],relation132_raw=prior134_inputs["relation132"])
 owner_bridge=dict(prior134_bridge=prior134_bridge,prior134_current_raw=prior134_inputs["current"],prior134_difference_raw=prior134_inputs["difference"],
                   prior134_union_raw=prior134_inputs["union"],prior134_semantic_raw=prior134_inputs["semantic"],prior134_definitions=prior134_definitions,
                   current_semantic_raw=semantic,current_source_relation_raw=layer_inputs["source_relation"],original_owner134_relation_raw=prior134_inputs["relation"])
 inverse=positioned_union_inverse(semantic,union,owner_base)
 getter_controller=CURRENT_GETTER_CONTRACT_TEXT.encode()
 need(pin(getter_controller)==CURRENT_GETTER_CONTRACT_PIN,"complete embedded current getter relation controller")
 GetterRelation=module("_current_getter_complete_relation",getter_controller,str(root/"CURRENT_GETTER_RELATION.embedded.py"))
 getter_bridge=dict(previous_current_definitions=prior134_definitions,previous_physical_raw=layer_inputs["previous_physical"],
   previous_semantic_raw=prior134_inputs["semantic"],current_source_relation_raw=layer_inputs["source_relation"],original_contract_raw=getter_controller[:26969])
 getter_binding=GetterRelation.derive_binding_current147(old_current["definitions"],current["definitions"],groups["source82"][RP],semantic,
   fixed["GETTER_SEMANTICS.py"],fixed["component/HIA_PATCH_SPEC.json"],fixed["component/FROZEN_HIA_VM.py"],getter_bridge)
 getter_binding["relation"]["current_contract_controller"]=dict(pin(getter_controller),whole_utf8=getter_controller.decode())
 owner_abi=[];units={n:b for n,b in groups["source82"].items()if n.startswith("tools/current_runtime/source/units/")and n.endswith(".hepta")}
 need(len(units)==64,"all64 actual physical unit members")
 for name,row in union["new_helpers"].items():
  body=row["text"].encode();owners=[n for n,raw in units.items()if raw.count(body)==1]
  need(len(owners)==1 and sum(raw.count(body)for raw in units.values())==1,"one real current physical helper definition")
  path=owners[0];unit=M.parse_source(units[path],unit=True)
  need(unit["definitions"][name]==current["definitions"][name]==body and name in unit["exports"]
       and unit["signatures"][name]==current["signatures"][name],"complete actual helper owner/export/ABI")
  owner_abi.append(dict(name=name,source_path=path,body=pin(body),signature=context["G"].plain(current["signatures"][name])))
 owner_inputs={name:current_decode(inputs[name],manifest["owner"]["decoded"][name])for name in("current","old","difference")}
 reference70,reference_bridge_proof=OwnerCurrentRelation.verify(json.loads(layer_inputs["current"]),layer_inputs["current"],owner_inputs["current"],layer_inputs["difference"],
  layer_inputs["union"],inputs["union"],prior47["definitions"],current["definitions"],owner_bridge)
 need(enc(reference70)==owner_inputs["current"],"complete actual reference147-to134-to132-to130-to70 static preparation")
 reference_bridge_summary=dict(complete_proof=pin(enc(reference_bridge_proof)),all_actual_reference_records_reverified=True,model_executed=False,fresh_original_model_call_still_required=True)
 del reference70,reference_bridge_proof
 OwnerRelation=module("_current_original_owner_relation",inputs["relation"],manifest["owner"]["files"]["relation"]["path"])
 adjoint_row=manifest["adjoint"]["relation"];adjoint_raw=read(adjoint_row["path"],adjoint_row)
 Adj=module("_current_complete_adjoint_relation",adjoint_raw,adjoint_row["path"])
 adjoint_request=manifest["adjoint"]["inputs"]
 client_rows=manifest["client"];client_inputs={}
 for name in("model","warning_fixture","spec","support","factory_report","selected","fields","result_relation","prior_result_relation","prior47_spec","prior47_index"):
  row=client_rows[name];client_inputs[name]=read(row["path"],row)
 for name in("expected_current","prior_complete","complete_two_client_inverse","prior47_expected_current","current_source_relation"):
  row=client_rows[name];client_inputs[name]=current_decode(read(row["compressed"]["path"],row["compressed"]),row["decoded"])
 original_support=json.loads(client_inputs["support"])
 for role in("client14","canonical_client14"):
  need(set(original_support[role])==set(groups[role]),"all14 current diagnostic support names")
  for name,raw in groups[role].items():need(ident(original_support[role][name])==pin(raw),"complete actual diagnostic support member "+role+"/"+name)
 prior_index=json.loads(client_inputs["prior47_index"]);prior_groups={g:context["current_prior47_after"][g]for g in("client14","canonical_client14")}
 for g in("client14","canonical_client14"):
  need(set(prior_groups[g])==set(prior_index[g])==set(groups[g])and len(prior_groups[g])==14,"all prior47 and actual current client members")
  for name,raw in prior_groups[g].items():need(type(raw)is bytes and pin(raw)==ident(prior_index[g][name]),"complete prior47 support source bytes")
 source_relation=dict(
  schema="heptatorch.current110.current147-owner-complete-source-relation.v1",
  original_e09_spec=dict(pin(combined_raw),whole_utf8=combined_raw.decode()),
  current_spec=dict(pin(layer_inputs["union"]),whole_utf8=layer_inputs["union"].decode()),
  prior47_spec=dict(pin(inputs["union"]),whole_utf8=inputs["union"].decode()),
  original4456_baseline=dict(pin(owner_base),whole_utf8=owner_base.decode()),
  complete_current_semantic=dict(pin(semantic),whole_utf8=semantic.decode()),
  exact_function_and_helper_positional_inverse=inverse,all4470_definitions_equal_current=True,
  owner_function_rows=147,owner_helper_rows=14,all_current_physical_helper_owner_ABIs=owner_abi,
  actual_physical_runtime=pin(groups["source82"][RP]),original_verifier=pin(fixed["OWNER_MODEL.py"]),
  original_current130_spec=dict(pin(prior130_inputs["union"]),whole_utf8=prior130_inputs["union"].decode()),
  complete_actual_reference_bridge_preparation=reference_bridge_summary,
  source_qualification_requires_parent_full_projection=True)
 return dict(controls=controls,manifest=manifest,manifest_raw=manifest_raw,asset_rows=current_asset_rows(manifest),
             groups=groups,current=current,owner_base=owner_base,union=union,union_raw=layer_inputs["union"],
             owner_reference=owner_inputs,OwnerRelation=OwnerRelation,old_spec_raw=combined_raw,
             prior47_current=prior47,prior47_union_raw=inputs["union"],current_owner_reference=layer_inputs,
             OwnerCurrentRelation=OwnerCurrentRelation,owner_bridge=owner_bridge,prior47_groups=prior_groups,
             old_current=old_current,owner_source_relation=source_relation,Adj=Adj,adjoint_request=adjoint_request,
             client=client_inputs,client_rows=client_rows,GetterRelation=GetterRelation,getter_binding=getter_binding)

def restore_original_owner_integer_keys(value,whole):
 result=copy.deepcopy(value);rows=[]
 for order in range(2):
  for event in range(2):
   item=result["lifecycles"][order]["events"][event]["descriptors84"]
   need(set(item)=={"3","4"}and all(type(item[str(n)])is list and len(item[str(n)])==84 for n in(3,4)),
        "the four complete original JSON integer-key records")
   result["lifecycles"][order]["events"][event]["descriptors84"]={n:item[str(n)]for n in(3,4)}
   rows.append(dict(path="/lifecycles/"+str(order)+"/events/"+str(event)+"/descriptors84",whole168_words_equal=True))
 need(enc(result)==whole,"only actual original integer JSON key spelling restored")
 return result,rows

def legacy_client_inputs(context,fixed,root,legacy_support):
 DS=json.loads(fixed["component/PATCH_SPEC.json"]);PS=json.loads(fixed["POST28_SPEC.json"]);GS=json.loads(fixed["GRAPH_SPEC.json"])
 old_support=json.loads(fixed["DIAGNOSTICS_SUPPORT_INDEX.original.json"])
 need(pin(fixed["DIAGNOSTICS_SUPPORT_INDEX.original.json"])==ident(DS["parent_source_index"]),"whole original diagnostic support index")
 ga=GS["whole_after_utf8"].encode();gb=GS["whole_before_utf8"].encode()
 need(pin(ga)==GS["after"]and pin(gb)==GS["before"]and len(ga)==638,"fixed graph request before/after")
 def pairs(body,spec,role,reverse=False):
  order=("backward","physical_backward_metadata")
  for n in reversed(order)if reverse else order:
   a,b=(spec["clients"][role][n][k]for k in(("after","before")if reverse else("before","after")))
   need(pin(a["whole_utf8"].encode())==ident(a)and pin(b["whole_utf8"].encode())==ident(b),"full original client method identities")
   body=once(body,a["whole_utf8"].encode(),b["whole_utf8"].encode())
  return body
 E=copy.deepcopy(DS);client_relations=[];client_baselines={}
 Post=module("_joint_frozen_post28_apply",fixed["POST28_APPLY.py"],root/"POST28_APPLY.py")
 for cr in context["CLIENT"]["clients"]:
  role=cr["role"];n="heptatorch/_tensor.py";current_file=context["after"][role][n];parent_file=context["parent"][role][n]
  need(current_file==cr["whole_after"].encode()and parent_file==cr["whole_before"].encode(),"current whole two-client FP8 spec")
  restored=current_file
  for e in reversed(cr["exact_edits"]):restored=once(restored,e["after"].encode(),e["before"].encode())
  need(restored==parent_file,"both exact FP8 spans reverse to actual ef9b client")
  historical_diagnostic=once(parent_file,ga,gb);historical_post=pairs(historical_diagnostic,DS,role,True)
  historical_original=pairs(historical_post,PS,role,True)
  need(pin(historical_original)==ident(old_support[role][n]),"complete original client before post28/status5/graph/FP8")
  need(Post.apply(historical_original,role,PS)==historical_post and pairs(historical_post,DS,role)==historical_diagnostic,"all complete original client forward functions")
  need(once(historical_diagnostic,gb,ga)==parent_file,"complete graph forward reconstruction of parent")
  row=E["clients"][role];old_method=row["backward"]["after"]["whole_utf8"].encode();current_method=old_method
  backward_edit=cr["exact_edits"][1]
  current_method=once(current_method,backward_edit["before"].encode(),backward_edit["after"].encode())
  need(current_file.count(current_method)==1,"one complete actual FP8 backward method")
  row["backward"]["after"]=dict(whole_utf8=current_method.decode(),**pin(current_method))
  baseline=pairs(current_file,E,role,True)
  need(pairs(baseline,E,role)==current_file,"entire current module reconstructed by complete original diagnostic pair plus exact FP8 branch")
  client_baselines[role]=baseline
  client_relations.append(dict(role=role,current_module=dict(pin(current_file),whole_utf8=current_file.decode()),current_model_baseline=dict(pin(baseline),whole_utf8=baseline.decode()),original_support_module=dict(pin(historical_original),whole_utf8=historical_original.decode()),original_post28_module=pin(historical_post),original_status5_module=pin(historical_diagnostic),ef9b_parent_module=pin(parent_file),original160_before_methods_unmodified=True,original160_after_physical_metadata_unmodified=True,current_after_backward_only_exact_FP8_span=True,all_whole_forward_and_inverse=True,other13_support_files_unchanged=True))
  for name,b in context["after"][role].items():
   need(pin(b)==legacy_support[role][name],"whole reproduced e09 client support equals the original actual model input")
   if name!=n:need(pin(b)==ident(old_support[role][name]),"all other26 support files identical to original model")
 return DS,old_support,E,client_relations,client_baselines

GRAPH_CHILD={"bytes":4731,"sha256":"6a14105609547be009a0081053af45ecd769501f061abae322329afc17ce120a"}
GRAPH_OBSERVATION_PROOF={"bytes":98445,"sha256":"5de1b6926cbc7edef769839d35127d812c0b3c9db60969dd05fddda5cbe96be0"}
def source_cgroup():
 text=Path("/proc/self/cgroup").read_text();paths=[r[3:]for r in text.splitlines()if r.startswith("0::")]
 need(len(paths)==1,"one original unified SOURCE cgroup");cg=Path("/sys/fs/cgroup")/paths[0].lstrip("/")
 return dict(text=text,path=paths[0],memory_max=(cg/"memory.max").read_text(),cpu_max=(cg/"cpu.max").read_text(),cpu_limits=list(resource.getrlimit(resource.RLIMIT_CPU)),address_space_limits=list(resource.getrlimit(resource.RLIMIT_AS)))
def graph_current_request_baseline(role,body,GS):
 need(role in ("client14","canonical_client14"),"one exact current graph client role")
 ga=GS["whole_after_utf8"].encode();gb=GS["whole_before_utf8"].encode()
 need(pin(ga)==GS["after"]==dict(bytes=638,sha256="7bd86a271837c2f4683b144f231926161b128cdb8e21a603ffa29a8b40539ba1")
      and pin(gb)==GS["before"]==dict(bytes=243,sha256="3dbba39a61d2df4d747504830540a4fd76bc5f60877725380104cfac5a2246a0"),"complete original graph specification endpoints")
 expected={"client14":dict(bytes=199374,sha256="05a542ec221c8219c9419a61d054b95a9330f9b50aeb481d221cf88445f43cfd"),
           "canonical_client14":dict(bytes=144288,sha256="c7644a29ee40a6c1fff9fbc4bfb51629f898cfb1b5534ac6c4989169f14b8a9a")}
 need(type(body)is bytes and pin(body)==expected[role],"whole current graph client identity")
 current=ga;edit=None
 if role=="client14":
  a=b"            except BaseException:\n"
  z=a+b"                self._graph_inspection_boundary_clean = False\n                self._graph_inspection_epoch = getattr(self, \"_graph_inspection_epoch\", 0) + 1\n                self._graph_inspection_failures = getattr(self, \"_graph_inspection_failures\", 0) + 1\n"
  current=once(ga,a,z)
  need(pin(current)==dict(bytes=896,sha256="ec8f549ebc71c869bf319b7780d23cff32071f7e94ff4e42d22fad5339e8492a"),"exact current request failure-state bookkeeping")
  edit=dict(before=a.decode(),after=z.decode(),original=pin(ga),current=pin(current),whole_forward_and_inverse=True)
 baseline=once(body,current,gb)
 need(once(baseline,gb,current)==body,"complete current request-only baseline reconstruction")
 relation=dict(role=role,before=dict(pin(baseline),whole_utf8=baseline.decode()),after=dict(pin(body),whole_utf8=body.decode()),
  original_before_request=dict(pin(gb),whole_utf8=gb.decode()),original_after_request=dict(pin(ga),whole_utf8=ga.decode()),
  current_after_request=dict(pin(current),whole_utf8=current.decode()),current_failure_state_edit=edit,
  only_complete_request_method_changed=True,all_other_current_methods_byte_identical=True,
  original243_before_request_unchanged=True,original638_after_request_reconstructed_by_full_inverse=True,
  all_current_FP8_and_diagnostic_methods_retained=True,current_production_module_not_modified=True)
 return baseline,relation

class GraphTask:
 def __init__(self,context,after_rows,fixed,root,out,read,put,packed,mark):
  self.read=read;self.put=put;self.packed=packed;self.root=Path(out)/"graph-model";self.after_rows=after_rows;self.collected=False;self.launch_clock=None;self.receipt=None
  self.child_source_path=Path(root).parent/"GRAPH_GROUP_CHILD.py";self.child_original_raw=read(self.child_source_path,GRAPH_CHILD)
  prior_unit=b"heptatorch-r47-c188-complex-real-export-copy-format-source-precision-v5a-followupv2.service"
  need(self.child_original_raw.count(prior_unit)==1,"one original graph child service binding")
  self.child_raw=self.child_original_raw.replace(prior_unit,CURRENT_UNIT.encode(),1)
  need(self.child_raw.count(CURRENT_UNIT.encode())==1 and self.child_raw.replace(CURRENT_UNIT.encode(),prior_unit,1)==self.child_original_raw,"entire graph child service-only inverse")
  self.child_identity=pin(self.child_raw)
  self.child_service_relation=dict(original=dict(GRAPH_CHILD,whole_utf8=self.child_original_raw.decode()),current=dict(self.child_identity,whole_utf8=self.child_raw.decode()),exact_before=prior_unit.decode(),exact_after=CURRENT_UNIT,whole_forward_inverse=True,original_model_and_all40and4_predicates_unchanged=True)
  self.observation_path=Path(root).parent/"GRAPH_ISOLATED_ORIGINAL_PROOF.json";self.observation_raw=read(self.observation_path,GRAPH_OBSERVATION_PROOF)
  M=context["M"];GS=json.loads(fixed["GRAPH_SPEC.json"]);ga=GS["whole_after_utf8"].encode();gb=GS["whole_before_utf8"].encode()
  need(pin(ga)==GS["after"]and pin(gb)==GS["before"]and len(ga)==638,"fixed graph request before/after")
  self.baseline_rows={g:{}for g,_,_ in GROUPS};self.baseline_rows["source82"]=copy.deepcopy(after_rows["source82"]);jobs=[];self.graph_relations=[]
  for g,directory,_ in GROUPS:
   if g=="source82":continue
   for n,b in context["after"][g].items():
    a,relation=graph_current_request_baseline(g,b,GS)if n=="heptatorch/_tensor.py"else(b,None)
    if n=="heptatorch/_tensor.py":
     need(relation["before"]["whole_utf8"].encode()==a and relation["after"]["whole_utf8"].encode()==b,"whole exact current graph request relation")
     self.graph_relations.append(relation)
    jobs.append((g,n,self.root/"baseline"/directory/n,a))
  import concurrent.futures
  def graph_write(job):
   g,n,p,b=job;return g,n,put(p,b)
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   for g,n,row in pool.map(graph_write,jobs):self.baseline_rows[g][n]=row
  need(len(jobs)==28 and all(len(self.baseline_rows[g])==c for g,_,c in GROUPS),"all graph support110 identities")
  graph_index=dict(schema="r47.getw32-fp8.graph-lifecycle-baseline-support.v1",**self.baseline_rows,**context["counts"],limits=dict(M.LIMITS),actual_source=None,actual_model=None,actual_native=None)
  graph_index_entry=put(self.root/"BASELINE_CURRENT_SUPPORT_INDEX.json",graph_index)
  support=dict(schema="r47.getw32-fp8.current-physical-model-support-index.v1",**context["counts"],limits=dict(M.LIMITS),**after_rows,actual_structure=True,actual_source=None,actual_model=None,actual_cold=None,actual_native=None)
  self.support_raw=enc(support);self.support_entry=put(self.root/"CURRENT_PHYSICAL_SUPPORT_INDEX.json",self.support_raw)
  graph_input=dict(schema="r47.getw32-fp8.current-graph-model-input.v1",source_parent_index=graph_index_entry,client_files={g:after_rows[g]for g in("client14","canonical_client14")},current_physical_support=self.support_entry,original_graph_spec=pin(fixed["GRAPH_SPEC.json"]),input_binding_only=True,native_executed=False)
  graph_input_entry=put(self.root/"client-proposal-v1/REPORT.json",graph_input);put(self.root/"client-proposal-v1/HANDOFF.json",dict(report=graph_input_entry,input_binding_only=True))
  self.graph_program=put(self.root/"model-controls-v1/MODEL.py",fixed["GRAPH_MODEL.original.py"]);self.original_model=fixed["GRAPH_MODEL.original.py"];self.graph_spec=fixed["GRAPH_SPEC.json"]
  child_program=put(self.root/"GRAPH_GROUP_CHILD.py",self.child_raw);self.cg=source_cgroup()
  need(self.cg["memory_max"].strip()=="2147483648"and self.cg["path"].endswith("/"+CURRENT_UNIT),"actual current total180s/2GiB stage context")
  q=dict(schema="r47.getw32-fp8.graph-same-source-cgroup-inputs.v1",output=str(self.root/"child-actual"),controller=self.child_identity,model=self.graph_program,model_output=str(self.root/"result"),model_argv=[self.graph_program["path"],"--output",str(self.root/"result")],parent_cgroup=self.cg,outer_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),expected_proof=GRAPH_OBSERVATION_PROOF)
  self.qraw=enc(q);put(self.root/"CHILD_INPUTS.json",self.qraw)
  command=[sys.executable,"-I","-S","-B",child_program["path"],self.qraw.decode()];environment={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}
  self.launch=dict(command=command,cwd=str(self.root),env=environment,stdin=None,stdout=str(self.root/"child.stdout.log"),stderr=str(self.root/"child.stderr.log"),same_parent_cgroup=self.cg,outer_resource=q["outer_resource"],original_model=self.graph_program,child_controller=child_program,original_model_argv=q["model_argv"],original_program_and_population_unmodified=True)
  put(self.root/"CHILD_LAUNCH.json",enc(self.launch));self.so=(self.root/"child.stdout.log").open("xb");self.se=(self.root/"child.stderr.log").open("xb");self.launch_clock=time.monotonic_ns()
  try:self.process=subprocess.Popen(command,cwd=self.root,env=environment,stdin=subprocess.DEVNULL,stdout=self.so,stderr=self.se)
  except BaseException:
   self.so.close();self.se.close();raise
 def wait(self,cancel=False):
  if self.collected:return self.wait_result
  pid=0;status=None;usage=None;terminated=False
  if cancel:
   pid,status,usage=os.wait4(self.process.pid,os.WNOHANG)
   if pid==0:os.kill(self.process.pid,signal.SIGTERM);terminated=True
  if pid==0:pid,status,usage=os.wait4(self.process.pid,0)
  need(pid==self.process.pid,"exact original group child wait4");self.process.returncode=os.waitstatus_to_exitcode(status)
  for stream in(self.so,self.se):stream.flush();os.fsync(stream.fileno());stream.close()
  self.wait_result=dict(pid=pid,status=status,exit_code=self.process.returncode,elapsed_since_launch_ns=time.monotonic_ns()-self.launch_clock,observed_wait_finished_ns=time.time_ns(),user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,maxrss_kib=usage.ru_maxrss,cancelled_due_to_parent_failure=cancel,terminated_by_parent=terminated,stdout=dict(path=str(self.root/"child.stdout.log"),**pin(self.read(self.root/"child.stdout.log"))),stderr=dict(path=str(self.root/"child.stderr.log"),**pin(self.read(self.root/"child.stderr.log"))),both_streams_EOF=True,source_cgroup_at_launch=self.cg)
  self.wait_pin=self.put(self.root/"CHILD_WAIT4.json",self.wait_result);self.collected=True;return self.wait_result
 def complete(self,support_entry):
  wait=self.wait();need(wait["exit_code"]==0 and not wait["cancelled_due_to_parent_failure"],"complete original graph child exit0")
  actual_raw=self.read(self.root/"child-actual/ACTUAL.json");actual=json.loads(actual_raw)
  need(actual["status"]=="PASS_ORIGINAL_GRAPH40_AND4_SAME_SOURCE_CGROUP"and actual["exit_code"]==0 and actual["pid"]==wait["pid"]and actual["ppid"]==os.getpid(),"complete original child actual")
  need(actual["initial_cgroup"]==actual["final_cgroup"]==self.cg and actual["outer_resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"one unchanged original total resource envelope")
  need(actual["original_model"]==self.graph_program and actual["original_argv"]==self.launch["original_model_argv"],"complete original model and CLI")
  need(self.read(support_entry["path"],support_entry)==self.support_raw,"graph and diagnostic complete physical support identical")
  rr=self.read(self.root/"result/REPORT.json");r=json.loads(rr)
  need(r["status"]=="PASS_DIFFERENTIAL_CLIENT_LIFECYCLE_MODEL"and r["comparison_count"]==40 and len(r["negative_controls"])==4,"all original40 lifecycle comparisons and four actual mutants")
  for k in("all_application_grad_mode_and_finalizer_effects_equal","all_owner_final_states_equal","original_per_frame_sync_unchanged","exact_original_client_methods_used"):need(r[k]is True,"complete original graph predicate "+k)
  gp=r["proof"];proof=self.read(Path(gp["path"]),gp);need(pin(proof)==GRAPH_OBSERVATION_PROOF and proof==self.observation_raw,"complete current original result equals fixed same-input observation")
  stdout=self.read(self.root/"child.stdout.log");printed=json.loads(stdout);hraw=self.read(printed["handoff"]["path"],printed["handoff"]);h=json.loads(hraw)
  need(printed["status"]==r["status"]and self.read(h["report"]["path"],h["report"])==rr,"whole original stdout/handoff/report")
  self.put(self.root/"OUTPUT.txt",stdout)
  need(self.read(self.child_source_path,GRAPH_CHILD)==self.child_original_raw and self.read(self.observation_path,GRAPH_OBSERVATION_PROOF)==self.observation_raw and self.read(self.graph_program["path"],self.graph_program)==self.original_model,"all original executable/proof inputs unchanged")
  self.receipt=dict(actual=dict(path=str(self.root/"child-actual/ACTUAL.json"),**pin(actual_raw)),wait4=self.wait_pin,launch=dict(path=str(self.root/"CHILD_LAUNCH.json"),**pin(enc(self.launch))),same_original_cgroup=True,original180_seconds_total=True,memory_max_bytes=2147483648)
  relation=self.packed(self.root.parent/"GRAPH_COMPLETE_SOURCE_RELATION.json.zlib",dict(original_model=pin(self.original_model),original_graph_spec=pin(self.graph_spec),graph_child_service_only_whole_inverse=self.child_service_relation,all28_baseline_support=self.baseline_rows,current_physical_support=self.after_rows,whole_two_method_inverses=self.graph_relations,original40_and4_executed=True,same_cgroup_child=self.receipt,complete_original_result_equal_fixed_observation=GRAPH_OBSERVATION_PROOF))
  return rr,r,gp,relation
 def cleanup(self):
  if not self.collected:self.wait(cancel=True)

def source_memory(cg):
 p=Path("/sys/fs/cgroup")/cg["path"].lstrip("/")
 values={n:(p/n).read_text()for n in("memory.current","memory.peak","memory.events")}
 current=int(values["memory.current"].strip());peak=int(values["memory.peak"].strip());events={}
 for line in values["memory.events"].splitlines():
  name,value=line.split();need(name not in events and value.isdecimal(),"actual unique memory event");events[name]=int(value)
 need(0<=current<=peak<=2147483648 and events.get("oom_kill")==0,"same original2GiB actual cgroup peak and no OOM kill")
 return dict(current_bytes=current,peak_bytes=peak,events=events,raw=values)

class ThreeGroupTask:
 def __init__(self,work,context,semantic,after_rows,fixed,root,out,read,put,mark):
  self.root=Path(out)/"three-group-child";self.root.mkdir(parents=True,exist_ok=False);self.read=read;self.put=put;self.fixed=fixed;self.fixed_root=Path(root);self.collected=False;self.receipt=None
  self.controller_path=Path(__file__);self.controller_raw=read(self.controller_path);self.cg=source_cgroup()
  need(self.cg["memory_max"].strip()=="2147483648"and self.cg["path"].endswith("/"+CURRENT_UNIT),"current total180s/2GiB source unit")
  self.memory_at_launch=source_memory(self.cg);self.environment=dict(os.environ);self.original_argv=list(sys.orig_argv)
  self.q=dict(schema="r47.getw32-fp8.three-original-groups-fork-inputs.v1",controller=dict(path=str(self.controller_path),**pin(self.controller_raw)),callable=dict(name="three_original_groups",source=THREE_FUNCTION,historical_original_span=THREE_ORIGINAL_SPAN,original_Adjoint_and_Getter_callables_unchanged=True,current_getter_contract=CURRENT_GETTER_CONTRACT_PIN,current_getter_derived_callable=pin(context["current_binding"]["getter_binding"]["model"]),current_client_callable=pin(context["current_binding"]["client"]["model"]),current_warning_fixture=pin(context["current_binding"]["client"]["warning_fixture"])),execution="fork_frozen_complete_callable",current_semantic_runtime=pin(semantic),parent_runtime=pin(context["parent"]["source82"][RP]),physical_all110=after_rows,counts=context["counts"],current_controls=context["current_binding"]["controls"],all_current_inputs=context["current_binding"]["asset_rows"],all35_original_inputs={n:dict(path=str(self.fixed_root/n),**pin(b))for n,b in fixed.items()},parent_cgroup=self.cg,parent_memory=self.memory_at_launch,parent_argv=self.original_argv,env=self.environment,outer_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),populations=dict(adjoint_controls=1115,legacy_traces=745,getter_states=4640,getter_mutations=3,client_cases_each=160,client_backward_each=480,client_all_original_negatives=True),all_original_populations_and_result_predicates_retained=True,current_client_derived_callable_explicit=True,no_model_result_reused=True)
  self.qraw=enc(self.q);self.input_pin=put(self.root/"INPUTS.json",self.qraw)
  self.launch=dict(schema="r47.getw32-fp8.three-original-groups-fork-launch.v1",operation="os.fork",command=self.original_argv,cwd=os.getcwd(),env=self.environment,stdin="inherited_original_source_stdin",stdout=str(self.root/"stdout.log"),stderr=str(self.root/"stderr.log"),controller=self.q["controller"],callable=self.q["callable"],input=self.input_pin,same_parent_cgroup=self.cg,outer_resource=self.q["outer_resource"],no_independent_deadline_or_memory_allowance=True)
  self.launch_pin=put(self.root/"LAUNCH.json",self.launch)
  self.so=(self.root/"stdout.log").open("xb");self.se=(self.root/"stderr.log").open("xb")
  sys.stdout.flush();sys.stderr.flush();self.launch_clock=time.monotonic_ns();self.parent_pid=os.getpid()
  try:self.pid=os.fork()
  except BaseException:self.so.close();self.se.close();raise
  if self.pid==0:
   os.dup2(self.so.fileno(),1);os.dup2(self.se.fileno(),2);self.so.close();self.se.close()
   started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns();phases=[];exit_code=1;R=dict(schema="r47.getw32-fp8.three-original-groups-child.v1",status="FAIL_THREE_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP",started_ns=started,pid=os.getpid(),ppid=os.getppid(),uid=os.getuid(),gid=os.getgid(),input=self.input_pin,launch=self.launch_pin,controller=self.q["controller"],callable=self.q["callable"],all_original_populations_and_result_predicates_retained=True,current_client_derived_callable_explicit=True,outer_resource=self.q["outer_resource"],compiler_executed=False,native_executed=False)
   def child_mark(name):
    row=dict(name=name,elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu);phases.append(row);print(json.dumps(dict(three_group_phase=row),sort_keys=True),flush=True)
   try:
    R["initial_cgroup"]=source_cgroup();R["initial_memory"]=source_memory(R["initial_cgroup"])
    need(os.getppid()==self.parent_pid and R["initial_cgroup"]==self.cg and dict(os.environ)==self.environment and list(sys.orig_argv)==self.original_argv,"fork child unchanged parent identity and resource envelope")
    need(read(self.controller_path)==self.controller_raw and read(self.input_pin["path"],self.input_pin)==self.qraw,"complete frozen child controller and invocation")
    result=work(child_mark)
    need(type(result)is dict and set(result)==set(THREE_RESULT_KEYS),"complete three-group result fields")
    result_pin=put(self.root/"RESULT.json",result)
    for n,b in fixed.items():need(read(self.fixed_root/n,pin(b))==b,"all35 original semantic inputs unchanged in child")
    need(read(self.controller_path)==self.controller_raw and read(self.input_pin["path"],self.input_pin)==self.qraw,"final unchanged complete child control")
    R["final_cgroup"]=source_cgroup();R["final_memory"]=source_memory(R["final_cgroup"])
    need(R["initial_cgroup"]==R["final_cgroup"]==self.cg and dict(os.environ)==self.environment,"same original cgroup and environment throughout")
    R.update(status="PASS_THREE_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP",result=result_pin,all_original_populations_retained=True,full_original_results_written=True);exit_code=0
   except BaseException as e:
    import traceback
    R["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
   R.update(finished_ns=time.time_ns(),elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,exit_code=exit_code,phases=phases)
   try:
    actual_pin=put(self.root/"ACTUAL.json",R);print(json.dumps(dict(status=R["status"],actual=actual_pin),sort_keys=True),flush=True);sys.stderr.flush();os.fsync(1);os.fsync(2)
   except BaseException:
    import traceback
    traceback.print_exc();sys.stderr.flush();exit_code=1
   os._exit(exit_code)
  need(self.pid>0,"one real fork child")
  mark("three_original_groups_child_started_same180s2GiB_cgroup")
 def wait(self,cancel=False):
  if self.collected:return self.wait_result
  pid=0;status=None;usage=None;terminated=False
  if cancel:
   pid,status,usage=os.wait4(self.pid,os.WNOHANG)
   if pid==0:os.kill(self.pid,signal.SIGTERM);terminated=True
  if pid==0:pid,status,usage=os.wait4(self.pid,0)
  need(pid==self.pid,"exact three-group child wait4")
  for stream in(self.so,self.se):stream.flush();os.fsync(stream.fileno());stream.close()
  self.wait_result=dict(pid=pid,status=status,exit_code=os.waitstatus_to_exitcode(status),elapsed_since_launch_ns=time.monotonic_ns()-self.launch_clock,observed_wait_finished_ns=time.time_ns(),user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,maxrss_kib=usage.ru_maxrss,cancelled_due_to_parent_failure=cancel,terminated_by_parent=terminated,stdout=dict(path=str(self.root/"stdout.log"),**pin(self.read(self.root/"stdout.log"))),stderr=dict(path=str(self.root/"stderr.log"),**pin(self.read(self.root/"stderr.log"))),both_streams_EOF=True,source_cgroup_at_launch=self.cg,memory_at_launch=self.memory_at_launch,memory_at_collection=source_memory(self.cg))
  self.wait_pin=self.put(self.root/"WAIT4.json",self.wait_result);self.collected=True;return self.wait_result
 def complete(self):
  waited=self.wait();need(waited["exit_code"]==0 and not waited["cancelled_due_to_parent_failure"],"original three-group child complete exit0")
  actual_raw=self.read(self.root/"ACTUAL.json");actual=json.loads(actual_raw)
  need(actual["status"]=="PASS_THREE_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP"and actual["exit_code"]==0 and actual["pid"]==self.pid and actual["ppid"]==self.parent_pid,"exact original child terminal identity")
  need(actual["initial_cgroup"]==actual["final_cgroup"]==self.cg and actual["outer_resource"]==self.q["outer_resource"]and actual["input"]==self.input_pin and actual["launch"]==self.launch_pin,"complete original same-cgroup invocation")
  need(actual["controller"]==self.q["controller"]and actual["callable"]==self.q["callable"]and actual["all_original_populations_retained"]is True and actual["full_original_results_written"]is True,"complete original three-group execution")
  names=[r["name"]for r in actual["phases"]]
  need(names==["full_original_adjoint1115_legacy745_executed","full_original_integer_getter4640_and3_executed","full_original_client160_480_each_and_all_negatives_executed"],"all three original population phase markers")
  stdout=self.read(self.root/"stdout.log");printed=[json.loads(line)for line in stdout.splitlines()]
  need(len(printed)==4 and [r["three_group_phase"]for r in printed[:-1]]==actual["phases"],"complete child phase stream")
  last=printed[-1];need(last["status"]==actual["status"]and self.read(last["actual"]["path"],last["actual"])==actual_raw,"complete child terminal stdout")
  need(self.read(self.root/"stderr.log")==b"","complete original successful three-group stderr")
  result_raw=self.read(actual["result"]["path"],actual["result"]);result=json.loads(result_raw)
  need(type(result)is dict and set(result)==set(THREE_RESULT_KEYS),"complete three-group returned result")
  artifacts=[]
  def check(v):
   if type(v)is dict:
    if {"path","bytes","sha256"}<=set(v):
     b=self.read(v["path"],v);artifacts.append(dict(path=v["path"],**pin(b)))
    for x in v.values():check(x)
   elif type(v)is list:
    for x in v:check(x)
  check(result)
  need(result["client_counts"]["client14"]["original_cases"]==result["client_counts"]["canonical_client14"]["original_cases"]==160 and result["client_counts"]["client14"]["original_backward_calls"]==result["client_counts"]["canonical_client14"]["original_backward_calls"]==480,"complete original two-client case counts")
  for n,b in self.fixed.items():need(self.read(self.fixed_root/n,pin(b))==b,"all35 original semantic input bytes unchanged after child")
  need(self.read(self.controller_path)==self.controller_raw and self.read(self.input_pin["path"],self.input_pin)==self.qraw,"entire child controller and input unchanged")
  self.receipt=dict(actual=dict(path=str(self.root/"ACTUAL.json"),**pin(actual_raw)),result=actual["result"],wait4=self.wait_pin,launch=self.launch_pin,input=self.input_pin,complete_result_artifacts=artifacts,same_original_cgroup=True,original180_seconds_total=True,memory_max_bytes=2147483648,memory_peak_within_original_limit=True)
  return result
 def cleanup(self):
  if not self.collected:self.wait(cancel=True)

def three_original_groups(context,semantic,after_rows,fixed,root,out,read,put,packed,mark,M,current,A,parent,getter_after,getter_before,old_adjoint,previous):
 binding=context["current_binding"];Adj=binding["Adj"]
 prepared=Adj.prepare(read,binding["adjoint_request"])
 need(prepared["semantic_raw"]==semantic and prepared["model_raw"]==fixed["ADJOINT_MODEL.py"]
      and prepared["vm_raw"]==fixed["READ_MODEL.multi.py"],"complete actual current Adjoint source and unchanged original model/VM")
 adjoint_base=prepared["runtime_raw"];adjoint_spec=prepared["spec_raw"]
 old_adj_base=once(inverse_functions(parent,A),getter_after,getter_before)
 need(pin(old_adj_base)==old_adjoint["runtime"],"complete historical adjoint baseline")
 old_a=copy.deepcopy(A);old_a["parent_runtime"]=pin(old_adj_base)
 need(pin(enc(old_a))==ident(previous["adjoint_effective_spec"])==old_adjoint["spec"],"whole original adjoint data spec")
 need(apply_dictionary(M.parse_source(adjoint_base)["definitions"],json.loads(adjoint_spec))==current["definitions"],
      "all4470 adjoint definitions reconstruct exact current semantic runtime")
 adjoint_spec_entry=put(out/"ADJOINT_CURRENT_COMPOSED_SPEC.json",adjoint_spec)
 adjoint_relation=packed(out/"ADJOINT_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",prepared["source_relation"])
 AM=module("_joint_original_adjoint_model",fixed["ADJOINT_MODEL.py"],root/"ADJOINT_MODEL.py")
 am=AM.verify(adjoint_base,adjoint_spec,fixed["READ_MODEL.multi.py"])
 need(am["status"]==old_adjoint["status"]=="PASS_ISOLATED_COMPLEX_VIEW_ADJOINT_SOURCE_MODEL"
      and am["total_controls"]==1115 and am["legacy_complete_trace_matches"]==745,"complete original1115/745")
 e09,adjoint_proof=Adj.normalize(am,prepared)
 adjoint_negatives=Adj.negative_controls(prepared,am)
 ac=copy.deepcopy(e09);adjoint_identities=[]
 for field,new_pin,old_pin in(("runtime",prepared["prior_results"]["current"]["runtime"],pin(old_adj_base)),
                            ("spec",prepared["prior_results"]["current"]["spec"],pin(enc(old_a)))):
  need(ac[field]==new_pin and old_adjoint[field]==old_pin,"whole original e09-to-historical Adjoint source identities")
  adjoint_identities.append(dict(path="/"+field,before=old_pin,after=new_pin));ac[field]=old_pin
 need(ac==old_adjoint,"entire original adjoint result, including all counts/traces/numeric data")
 for n,row in am["primitives"].items():need(row["whole_utf8"].encode()==current["definitions"][n],"every current Adjoint cutpoint complete source body bound")
 adjoint_result=packed(out/"COMPLETE_ORIGINAL_ADJOINT_CURRENT_RESULT.json.zlib",dict(
  current=am,normalized_e09_current=e09,original=old_adjoint,
  e09_only_source_identities_changed=adjoint_identities,current_to_e09_complete_relation=adjoint_proof,
  all17_current_relation_negatives=adjoint_negatives,all_current_to_e09_to_historical_fields_compared=True))
 mark("full_original_adjoint1115_legacy745_executed")
 extraction=[]
 for original,helper,proof,core_key,pin_key,indent in(
  ("component/models/HIA_GETTER_MODEL.py","GETTER_SEMANTICS.py","GETTER_SEMANTICS_PROOF.json","whole_original_semantic_core","semantic_core",True),
  ("component/models/CLIENT_MODEL.py","CLIENT_SEMANTICS.py","CLIENT_SEMANTICS_PROOF.json","whole_main_predicate_core","core",False)):
  ep=json.loads(fixed[proof]);core=ep[core_key].encode();orig=fixed[original];replay=fixed[helper]
  need(pin(orig)==ep["original"]and pin(core)==ep[pin_key]and orig.count(core)==1,"entire original semantic predicate core")
  expected=b"".join(b" "+line if line.strip()else line for line in core.splitlines(keepends=True))if indent else core
  need(replay.count(expected)==1,"every original predicate retained in callable")
  extraction.append(dict(original=pin(orig),helper=pin(replay),core=pin(core),entire_original_core=True,standalone_budget_replaced_by_original_outer180_seconds_2GiB=True))
 getter_report=json.loads(fixed["component/actual/HIA_REPORT.json"])
 old_getter=unpack(fixed["component/actual/HIA_COMPLETE_MODEL.json.zlib.b64"],getter_report["compressed"],getter_report["model"])
 Get=module("_joint_original_getter_semantics",fixed["GETTER_SEMANTICS.py"],root/"GETTER_SEMANTICS.py")
 getter=Get.verify(fixed["component/HIA_PATCH_SPEC.json"].decode(),fixed["component/FROZEN_HIA_VM.py"].decode())
 need(enc(getter)==old_getter and len(getter["states"])==4640 and len(getter["mutations"])==3,"all original4640 getter states and three mutations exactly equal")
 getter_result=packed(out/"COMPLETE_ORIGINAL_GETTER_CURRENT_RESULT.json.zlib",getter)
 current_getter_proof=binding["GetterRelation"].verify_current147(binding["getter_binding"],fixed["component/FROZEN_HIA_VM.py"],getter)
 getter_current_relation=packed(out/"COMPLETE_CURRENT_GETTER_RELATION.json.zlib",current_getter_proof)
 del current_getter_proof
 mark("full_original_integer_getter4640_and3_executed")
 prep=json.loads(fixed["component/inputs/diagnostics160/REPORT.json"])
 selected=unpack(fixed["component/inputs/diagnostics160/SELECTED_ORIGINAL_RECORDS.json.zlib.b64"],prep["SELECTED_ORIGINAL_RECORDS.json"]["compressed"],prep["records"])
 fields=unpack(fixed["component/inputs/diagnostics160/ORIGINAL_1428_FIELDS.json.zlib.b64"],prep["ORIGINAL_1428_FIELDS.json"]["compressed"],prep["fields"])
 need(selected==binding["client"]["selected"]and fields==binding["client"]["fields"],
      "all original selected records and all1428 error fields byte-identical")
 selected_entry=put(out/"client-inputs/SELECTED_ORIGINAL_RECORDS.json",selected);put(out/"client-inputs/ORIGINAL_1428_FIELDS.json",fields)
 prior_envelope=json.loads(binding["client"]["prior_complete"])
 legacy_support={row["role"]:row["support_inputs"]for row in prior_envelope["current"]["clients"]}
 DS,old_support,legacy_spec,legacy_relations,legacy_baselines=legacy_client_inputs(context,fixed,root,legacy_support)
 support=dict(schema="r47.getw32-fp8.current-physical-model-support-index.v1",**context["counts"],limits=dict(M.LIMITS),**after_rows,actual_structure=True,actual_source=None,actual_model=None,actual_cold=None,actual_native=None)
 support_entry=put(out/"CLIENT_CURRENT_PHYSICAL_SUPPORT_INDEX.json",support)
 E=json.loads(binding["client"]["spec"]);E["parent_source_index"]=support_entry;client_relations=[];client_baselines={}
 need(set(E["clients"])==set(DS["clients"])=={"client14","canonical_client14"},"both current complete client roles")
 for role,row in E["clients"].items():
  physical=binding["groups"][role]["heptatorch/_tensor.py"]
  for method in("backward","physical_backward_metadata"):
   need(row[method]["before"]==DS["clients"][role][method]["before"],"whole original160 before-method retained")
   for endpoint in("before","after"):
    value=row[method][endpoint];need(pin(value["whole_utf8"].encode())==ident(value),"entire current client method endpoint")
  baseline=physical
  for method in reversed(("backward","physical_backward_metadata")):
   baseline=once(baseline,row[method]["after"]["whole_utf8"].encode(),row[method]["before"]["whole_utf8"].encode())
  need(pin(baseline)==ident(row["source_file"]),"complete current baseline equals the independently frozen spec factory endpoint")
  replay=baseline
  for method in("backward","physical_backward_metadata"):
   replay=once(replay,row[method]["before"]["whole_utf8"].encode(),row[method]["after"]["whole_utf8"].encode())
  need(replay==physical,"full actual current Tensor module forward/inverse")
  row["source_file"]=put(out/("client-inputs/"+role+"/_tensor.py"),baseline);client_baselines[role]=baseline
  members={}
  for name,raw in binding["groups"][role].items():
   old=context["after"][role][name];need(pin(raw)==ident(after_rows[role][name]),"actual complete current model support")
   members[name]=dict(before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(raw),whole_utf8=raw.decode()))
  client_relations.append(dict(role=role,current_model_baseline=dict(pin(baseline),whole_utf8=baseline.decode()),
   current_module=dict(pin(physical),whole_utf8=physical.decode()),all14_complete_support_before_after=members,
   both_complete_method_inverses=True,original_before_method_bytes_unchanged=True))
 Eraw=enc(E);client_spec_entry=put(out/"CLIENT_CURRENT_COMPOSED_SPEC.json",Eraw)
 client_relation=packed(out/"CLIENT_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",dict(
  original_spec=dict(pin(fixed["component/PATCH_SPEC.json"]),whole_utf8=fixed["component/PATCH_SPEC.json"].decode()),
  independently_frozen_current_spec=dict(pin(binding["client"]["spec"]),whole_utf8=binding["client"]["spec"].decode()),
  actual_current_spec=dict(pin(Eraw),whole_utf8=Eraw.decode()),
  complete_two_current_client_relations=client_relations,complete_two_legacy_e09_relations=legacy_relations,
  current_all28_physical_support=support_entry,original_reference_records=pin(selected),original1428_fields=pin(fields),
  current_model=pin(binding["client"]["model"]),current_warning_fixture=pin(binding["client"]["warning_fixture"]),
  entire_original_population_retained=True))
 Client=module("_joint_current_client_semantics",binding["client"]["model"],binding["client_rows"]["model"]["path"])
 Warning=module("_joint_current_warning_fixture",binding["client"]["warning_fixture"],binding["client_rows"]["warning_fixture"]["path"])
 Client.WARNING_ADAPTER=Warning
 client_raw,client_counts,client_changes=Client.verify(Eraw.decode(),fields.decode(),selected_entry,out/"client-diagnostics-model")
 crpt=json.loads(fixed["component/actual/CLIENT_REPORT.json"])
 prior_client_raw=unpack(fixed["component/actual/CLIENT_MODEL_COMPLETE.json.zlib.b64"],crpt["compressed"],crpt["complete_model"])
 need(client_counts==crpt["counts"],"all original160/480/1428/216 and every original negative/malformed/mutation count")
 CurrentClientRelation=module("_joint_current8_to_prior47_complete_client_relation",binding["client"]["result_relation"],binding["client_rows"]["result_relation"]["path"])
 ClientRelation=module("_joint_prior47_to_e09_complete_client_relation",binding["client"]["prior_result_relation"],binding["client_rows"]["prior_result_relation"]["path"])
 legacy_groups={g:context["after"][g]for g in("client14","canonical_client14")}
 current_groups={g:binding["groups"][g]for g in("client14","canonical_client14")}
 prior47_raw,current8_proof=CurrentClientRelation.verify(
  client_raw,binding["client"]["expected_current"],binding["client"]["prior47_expected_current"],binding["prior47_groups"],current_groups,
  binding["client"]["prior47_spec"],binding["client"]["spec"],binding["client"]["current_source_relation"])
 normalized,prior47_prefix_proof=ClientRelation.verify(
  prior47_raw,binding["client"]["prior47_expected_current"],binding["client"]["prior_complete"],legacy_groups,binding["prior47_groups"])
 client_prefix_proof=dict(schema="r54.c8fd.complete-current-client-to-prior47-to-e09-relation.v1",
  current8_support_relation=current8_proof,prior47_complete_warning_prefix_relation=prior47_prefix_proof,
  every_original_observation_error_warning_lease_trace_mutation_compared=True)
 need(enc(normalized)==enc(prior_envelope["current"]),"entire current original-population result normalizes to complete e09 current")
 clients=json.loads(client_raw);prior_clients=json.loads(prior_client_raw);cc=copy.deepcopy(normalized);support_changes=[]
 need(len(cc["clients"])==len(prior_clients["clients"])==2,"both original client populations")
 for now,old in zip(cc["clients"],prior_clients["clients"]):
  role=now["role"];need(role==old["role"]and role in("client14","canonical_client14"),"original client role order")
  need(set(now["support_inputs"])==set(old["support_inputs"])==set(after_rows[role]),"all14 support members")
  for n in now["support_inputs"]:
   a=now["support_inputs"][n];b=old["support_inputs"][n]
   need(a==pin(context["after"][role][n])and b==ident(old_support[role][n]),"exact e09 and historical full support body identities")
   if a!=b:
    need(n=="heptatorch/_tensor.py","only exact e09 Tensor module support differs from the historical model")
    support_changes.append(dict(role=role,name=n,before=b,after=a,whole_file_inverse=next(x for x in legacy_relations if x["role"]==role)))
    now["support_inputs"][n]=b
  need(prior_envelope["current_module_changes"][role]==dict(before=pin(legacy_baselines[role]),after=pin(context["after"][role]["heptatorch/_tensor.py"]),whole_inverse=True),
       "both complete original e09 generated client outputs match the whole historical source reconstruction")
  need(client_changes[role]==dict(before=pin(client_baselines[role]),after=pin(binding["groups"][role]["heptatorch/_tensor.py"]),whole_inverse=True),
       "both complete fresh current generated client outputs equal actual physical files")
 need(enc(cc)==prior_client_raw,"entire original diagnostic result unchanged after exact current/e09/full support and prefix relations")
 client_result=packed(out/"COMPLETE_ORIGINAL_CLIENT_CURRENT_RESULT.json.zlib",dict(
  current=clients,normalized_e09_current=normalized,original=prior_clients,counts=client_counts,
  current_module_changes=client_changes,complete_current_prefix_and_support_relation=client_prefix_proof,
  complete_e09_to_historical_support_identity_changes=support_changes,
  all_original_trace_error_warning_negative_mutation_records_equal=True,
  every_additional_warning_prefix_frame_and_temporary_lease_retained=True))
 mark("full_original_client160_480_each_and_all_negatives_executed")
 return dict(adjoint_spec_entry=adjoint_spec_entry,adjoint_relation=adjoint_relation,adjoint_result=adjoint_result,
  extraction=extraction,getter_result=getter_result,client_result=client_result,client_relation=client_relation,
  client_spec_entry=client_spec_entry,client_counts=client_counts,support_entry=support_entry,z_current_getter_relation=getter_current_relation)

def verify(context,semantic,after_rows,fixed,root,out,read,put,packed,mark,before_models):
 need(callable(before_models),"one explicit actual physical gate authorization callback")
 tasks=[]
 try:return _verify(context,semantic,after_rows,fixed,root,out,read,put,packed,mark,tasks,before_models)
 finally:
  cleanup_errors=[]
  for task in tasks:
   try:task.cleanup()
   except BaseException as e:cleanup_errors.append(e)
  if cleanup_errors:raise cleanup_errors[0]

def _verify(context,semantic,after_rows,fixed,root,out,read,put,packed,mark,tasks,before_models):
 out=Path(out);out.mkdir(parents=True,exist_ok=False)
 current_semantic=semantic;semantic=context["fp8"]["source82"][RP]
 M=context["M"];physical=context["physical_parsed"];parent=context["parent"][ "source82"][RP]
 current=M.parse_source(semantic);parent_parsed=context["getw"]["donor_parsed"]
 need(semantic==context["fp8"]["source82"][RP]and len(current["definitions"])==4460,"complete exact32 projected current endpoint")
 need(set(physical["definitions"])==set(current["definitions"]),"same physical/model function set")
 for n,b in physical["definitions"].items():
  if n not in context["getter_names"]:need(b==current["definitions"][n]and physical["calls"][n]==current["calls"][n],"all4428 ordinary bodies and calls remain physical")
 F=context["S"];frows={r["name"]:r for r in F["functions"]};fresh=F["new_functions"][0]
 need(len(frows)==10 and len(F["new_functions"])==1 and set(frows)==context["ordinary_feature_names"]and set(context["root_names"])=={"cast_public_to_copy_r48_v1","normalization_cast_complex_export_r47_v1","normalization_cast_backward_r46_v1","to_tensor"}and context["root_component"]["combined_functions"]==10,"original FP8 seven with public whole-body composition and exactly three added root rows")
 parent_report=json.loads(fixed["PARENT_REPORT.json"]);me=parent_report["model_proof"]
 original_models=unpack(fixed["PARENT_MODELS.json.zlib.b64"],me["file"],me["decoded"]);previous=json.loads(original_models)
 del original_models,parent_report,me
 old_owner=previous["owner"];old_adjoint=previous["adjoint"]
 O=json.loads(fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"]);A=json.loads(fixed["MODEL_ADJOINT_EFFECTIVE_SPEC.original.json"]);dead=json.loads(fixed["DEAD_BLOCK_SPEC.json"])
 leaf=dead["function"];need(leaf=="native_complex_named_leaf_valid_r47_v1"and O["new_helpers"][leaf]["text"]==dead["before"]["whole_utf8"],"exact prior unreachable-block correction")
 O["new_helpers"][leaf].update(text=dead["after"]["whole_utf8"],**pin(dead["after"]["whole_utf8"].encode()))
 need(pin(enc(O))==ident(previous["owner_effective_spec"]),"complete original effective Owner spec")
 need(len(O["functions"])==9 and len(O["new_helpers"])==3 and not(set(O["functions"])&set(frows))and fresh["name"]not in O["new_helpers"],"disjoint original nine/current ten and original three/one helpers")
 HS=json.loads(fixed["component/HIA_PATCH_SPEC.json"]);getter_before=HS["before"]["whole_utf8"].encode();getter_after=HS["after"]["whole_utf8"].encode()
 need(current["definitions"][TARGET]==parent_parsed["definitions"][TARGET]==getter_after,"complete actual integer getter identity")
 owner_base=inverse_functions(parent,O,True);base_parsed=M.parse_source(owner_base)
 need(len(base_parsed["definitions"])==4456,"complete original Owner baseline population")
 old_base=once(owner_base,getter_after,getter_before)
 old_base_pin=pin(old_base)
 need(old_base_pin==ident(O["parent_runtime"])==old_owner["runtime"],"whole historical baseline differs only by the already modeled getter")
 del old_base
 combined=copy.deepcopy(O);combined["parent_runtime"]=pin(owner_base)
 for n,row in frows.items():
  combined["functions"][n]=dict(before=dict(text=row["whole_before"],**row["before"]),after=dict(text=row["whole_after"],**row["after"]),exact_edits=copy.deepcopy(row["edits"]))
 combined["new_helpers"][fresh["name"]]=dict(text=fresh["whole_after"],**fresh["after"])
 combined_raw=enc(combined)
 produced=apply_dictionary(base_parsed["definitions"],combined)
 need(produced==current["definitions"]and len(produced)==4460,"every current projected definition equals complete original-baseline composition")
 need(inverse_functions(semantic,combined,True)==owner_base,"whole current semantic runtime inverses exactly to the 4456 baseline")
 del base_parsed,produced
 abi=[]
 for r in F["new_functions"]:
  owner=r["owner"];path=context["owner_paths"][owner];unit=M.parse_source(context["after"]["source82"][path],unit=True)
  need(unit["definitions"][r["name"]]==current["definitions"][r["name"]]==r["whole_after"].encode()and r["name"]in unit["exports"],"physical helper owner and exact export")
  need(unit["signatures"][r["name"]]==physical["signatures"][r["name"]],"physical helper ABI")
  abi.append(dict(name=r["name"],owner=owner,source_path=path,body=pin(current["definitions"][r["name"]]),signature=context["G"].plain(physical["signatures"][r["name"]])))
 del unit
 owner_spec_entry=put(out/"OWNER_CURRENT_COMPOSED_SPEC.json",combined_raw)
 owner_relation=packed(out/"OWNER_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",dict(schema="r47.getw32-fp8.complete-owner-source-spec-relation.v1",historical_owner_spec=dict(pin(fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"]),whole_utf8=fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"].decode()),effective_original_spec=dict(pin(enc(O)),whole_utf8=enc(O).decode()),current_spec=dict(pin(combined_raw),whole_utf8=combined_raw.decode()),baseline=dict(pin(owner_base),whole_utf8=owner_base.decode()),complete_current_semantic_runtime=dict(pin(semantic),whole_utf8=semantic.decode()),all4456_baseline_definitions=True,all4460_new_definitions_equal_current=True,all19_old_function_inverses=True,original9_rows_unchanged=True,original7_FP8_rows_composed_with_exact_root4=True,root_component=context["root_component"],new4_helper_definitions=True,physical_FP8_helper_ABI_and_owner=abi,original_verifier=pin(fixed["OWNER_MODEL.py"]),getter32_projection_is_complete_body_only=True))
 binding=bind_current(context,current_semantic,after_rows,fixed,root,out,read,put,packed,M,owner_base,combined_raw,current)
 current_owner_source_relation=packed(out/"CURRENT_OWNER147_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",binding["owner_source_relation"])
 del binding["owner_source_relation"]
 current_context=dict(context);current_context["current_binding"]=binding
 before_models()
 expected=binding["manifest"]["physical_expected"]
 need(all(context["counts"][key]==expected[key]for key in("functions","blocks","instructions","external_calls","unit_count")),"actual current physical gate count authority")
 current_context["counts"]=dict(context["counts"]);graph_context=dict(current_context);graph_context["after"]=binding["groups"]
 graph_task=GraphTask(graph_context,after_rows,fixed,root,out,read,put,packed,mark);tasks.append(graph_task)
 mark("original_graph40and4_child_started_same180s2GiB_cgroup")
 three_task=ThreeGroupTask(lambda child_mark:three_original_groups(current_context,current_semantic,after_rows,fixed,root,out,read,put,packed,child_mark,M,binding["current"],A,parent,getter_after,getter_before,old_adjoint,previous),current_context,current_semantic,after_rows,fixed,root,out,read,put,mark);tasks.append(three_task)
 OM=module("_joint_original_owner_model",fixed["OWNER_MODEL.py"],root/"OWNER_MODEL.py")
 mark("full_original_owner_callable_start")
 current_om=OM.verify(owner_base,binding["union_raw"],fixed["SOURCE_MODEL.original.py"],fixed["ACTUAL_CASE991_SNAPSHOT.json"],fixed["ACTUAL_CASE991_WIRE.json"],fixed["ACTUAL_NAMED_CASES.json"])
 mark("full_original_owner_callable_return")
 owner_raw=packed(out/"COMPLETE_ORIGINAL_OWNER_CURRENT_RESULT.json.zlib",current_om)
 prior47_om,current134_proof=binding["OwnerCurrentRelation"].verify(
  current_om,binding["current_owner_reference"]["current"],binding["owner_reference"]["current"],binding["current_owner_reference"]["difference"],
  binding["union_raw"],binding["prior47_union_raw"],binding["prior47_current"]["definitions"],binding["current"]["definitions"],binding["owner_bridge"])
 e09_om,prior70_proof=binding["OwnerRelation"].verify(
  prior47_om,binding["owner_reference"]["current"],binding["owner_reference"]["old"],binding["owner_reference"]["difference"],
  binding["prior47_union_raw"],binding["old_spec_raw"],current["definitions"],binding["prior47_current"]["definitions"])
 current_owner_proof=dict(schema="heptatorch.current110.complete-original-owner-current147-prior134-prior130-prior70-e09-relation.v1",
  current147_to_prior70=current134_proof,prior70_to_e09=prior70_proof,
  all_complete_source_step_call_memory_error_lifetime_fields_compared=True)
 om,restored_integer_keys=restore_original_owner_integer_keys(e09_om,binding["owner_reference"]["old"])
 current_owner_proof["exact_original_integer_key_restoration"]=restored_integer_keys
 current_owner_relation=packed(out/"CURRENT_OWNER147_TO_E09_COMPLETE_RELATION.json.zlib",current_owner_proof)
 current_owner_spec_entry=put(out/"CURRENT_OWNER147_COMPOSED_SPEC.json",binding["union_raw"])
 need(om["status"]==old_owner["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT","all original Owner predicates on current exact HIA")
 mark("full_original_owner_population_executed")
 comparable=copy.deepcopy(om);identity_changes=[];body_changes=[];counter_changes=[];serialization=[]
 for field,current_pin,historical_pin in(("runtime",pin(owner_base),old_base_pin),("spec",pin(combined_raw),pin(enc(O)))):
  need(comparable[field]==current_pin and old_owner[field]==historical_pin,"all complete Owner source identities")
  identity_changes.append(dict(path="/"+field,before=historical_pin,after=current_pin));comparable[field]=historical_pin
 expected_inverse={n:dict(before=ident(r["before"]),after=ident(r["after"]),whole_inverse=True)for n,r in combined["functions"].items()}
 need(comparable["full_function_inverses"]==expected_inverse and {n:expected_inverse[n]for n in O["functions"]}==old_owner["full_function_inverses"],"entire19 inverse records include unchanged original nine")
 for n in frows:
  body_changes.append(dict(path="/full_function_inverses/"+n,before=None,after=comparable["full_function_inverses"].pop(n),covered_by_complete_source_spec_relation=True))
 need(comparable["new_helpers"]=={n:ident(r)for n,r in combined["new_helpers"].items()},"entire4 new-helper identity table")
 helper_identity=comparable["new_helpers"].pop(fresh["name"]);need(comparable["new_helpers"]==old_owner["new_helpers"],"all three original helpers unchanged")
 body_changes.append(dict(path="/new_helpers/"+fresh["name"],before=None,after=helper_identity,physical_owner_ABI=abi[0]))
 need(set(comparable["complete_real_helpers"])==set(old_owner["complete_real_helpers"]),"original Owner population has identical complete called-function set")
 for n,row in comparable["complete_real_helpers"].items():
  need(row["whole_utf8"].encode()==current["definitions"][n]and ident(row)==pin(current["definitions"][n]),"every actually executed current helper body")
  oldrow=old_owner["complete_real_helpers"][n]
  if row!=oldrow:
   need(n in frows and oldrow["whole_utf8"]==frows[n]["whole_before"]and row["whole_utf8"]==frows[n]["whole_after"],"only the ten explicitly composed feature helper body changes in old population")
   body_changes.append(dict(path="/complete_real_helpers/"+n,before=oldrow,after=copy.deepcopy(row),complete_current_feature_function_inverse=True))
   comparable["complete_real_helpers"][n]=copy.deepcopy(oldrow)
 need(fresh["name"]not in om["complete_real_helpers"],"original complex Owner population does not shortcut through new FP8 helper")
 need(len(comparable["lifecycles"])==len(old_owner["lifecycles"])==2,"both original release orders")
 for order in range(2):
  need(len(comparable["lifecycles"][order]["events"])==len(old_owner["lifecycles"][order]["events"])==2,"both original release events")
  for event in range(2):
   row=comparable["lifecycles"][order]["events"][event]["descriptors84"];prior=old_owner["lifecycles"][order]["events"][event]["descriptors84"]
   need(set(row)=={3,4}and all(type(k)is int for k in row)and set(prior)=={"3","4"},"only original integer JSON keys")
   need(all(type(row[n])is list and len(row[n])==84 and row[n]==prior[str(n)]for n in(3,4)),"all168 original descriptor words identical")
   comparable["lifecycles"][order]["events"][event]["descriptors84"]={str(n):row[n]for n in(3,4)}
   serialization.append(dict(path="/lifecycles/"+str(order)+"/events/"+str(event)+"/descriptors84",all168_original_values_identical=True))
 def counters(now,old,path):
  need(type(now)is type(old),"strict result type "+path)
  if type(now)is dict:
   need(set(now)==set(old),"complete result keys "+path)
   if "calls"in now:need(now["calls"]==old["calls"],"complete original dynamic call counts "+path)
   if "steps"in now and now["steps"]!=old["steps"]:
    need("calls"in now and type(now["steps"])is int and type(old["steps"])is int,"exact counter-bearing result")
    added=now["calls"].get(ADMIT,0)
    need(added>0 and now["steps"]-old["steps"]==added,"one complete additional prior block per original successful complex admission")
    counter_changes.append(dict(path=path+"/steps",before=old["steps"],after=now["steps"],delta=added,complete_unchanged_calls=copy.deepcopy(now["calls"]),complete_changed_function=dict(name=ADMIT,before=frows[ADMIT]["before"],after=frows[ADMIT]["after"]),reason="Original complex7/8 successful admission now branches to the existing pure true-return prior block. Each accounted admission adds exactly one original-VM block step; all dynamic call counts and every other result/state field remain identical.",no_steps_or_calls_discarded=True))
    now["steps"]=old["steps"]
   for k in now:counters(now[k],old[k],path+"/"+str(k))
  elif type(now)is list:
   need(len(now)==len(old),"complete result list "+path)
   for i,(a,b)in enumerate(zip(now,old)):counters(a,b,path+"/"+str(i))
  else:need(now==old,"complete original result value "+path)
 counters(comparable,old_owner,"")
 need(comparable==old_owner,"entire original Owner result after exact source and individually accounted counter relations")
 owner_comparison=packed(out/"OWNER_COMPLETE_HISTORICAL_COMPARISON.json.zlib",dict(original_model=old_owner,current_model=om,source_identity_changes=identity_changes,exact_composed_feature_body_metadata=body_changes,original19_source_relation=owner_relation,exact_integer_key_serialization=serialization,individually_accounted_counter_changes=counter_changes,all_original_dynamic_call_counts_identical=True,all_original_return_error_memory_and_lifetime_fields_identical=True,full_original_population_and_verifier_retained=True))
 three_result=three_task.complete()
 adjoint_spec_entry=three_result["adjoint_spec_entry"]
 adjoint_relation=three_result["adjoint_relation"]
 adjoint_result=three_result["adjoint_result"]
 extraction=three_result["extraction"]
 getter_result=three_result["getter_result"]
 getter_current_relation=three_result["z_current_getter_relation"]
 client_result=three_result["client_result"]
 client_relation=three_result["client_relation"]
 client_spec_entry=three_result["client_spec_entry"]
 client_counts=three_result["client_counts"]
 support_entry=three_result["support_entry"]
 mark("all_three_original_groups_complete_and_every_result_reverified")
 graph_report_raw,graph_report,gp,graph_relation=graph_task.complete(support_entry);graph_root=graph_task.root
 mark("full_original_graph40_and4_executed")
 need(set(context["root_names"])<=set(binding["union"]["functions"]),"all four historical root functions remain explicitly composed in the current union")
 asset_readback=[]
 for path,row in sorted(binding["asset_rows"].items()):
  raw=read(path,row);asset_readback.append(dict(path=path,**pin(raw)))
 need(read(binding["controls"]["manifest"]["path"],binding["controls"]["manifest"])==binding["manifest_raw"],
      "entire current asset manifest unchanged after every model")
 current_input_readback=put(out/"CURRENT_COMPLETE_ASSET_READBACK.json",dict(
  schema="r47.current47.complete-model-input-readback.v1",all_complete_current_assets_unchanged=True,
  manifest=binding["controls"]["manifest"],assets=asset_readback,complete_current_control_binding=binding["controls"]))
 root_relations={n:dict(before=pin(current["definitions"][n]),after=pin(binding["current"]["definitions"][n]),
                       complete_current_union_row=True)for n in sorted(context["root_names"])}
 final=dict(schema="r47.current47.five-complete-original-populations.v1",
  status="PASS_ALL_FIVE_CURRENT_SOURCE_ORIGINAL_POPULATIONS",
  physical_runtime=pin(binding["groups"]["source82"][RP]),exact32_projected_runtime=pin(current_semantic),
  current_function_count=4470,original_Owner_baseline_function_count=4456,
  original_owner_verifier=pin(fixed["OWNER_MODEL.py"]),original_adjoint_verifier=pin(fixed["ADJOINT_MODEL.py"]),
  original_getter_verifier=pin(fixed["GETTER_SEMANTICS.py"]),original_client_verifier=pin(fixed["CLIENT_SEMANTICS.py"]),
  original_graph_verifier=pin(fixed["GRAPH_MODEL.original.py"]),
  current_client_verifier=pin(binding["client"]["model"]),current_client_warning_fixture=pin(binding["client"]["warning_fixture"]),
  current_client_result_relation=pin(binding["client"]["result_relation"]),
  current_asset_manifest=pin(binding["manifest_raw"]),current_input_readback=current_input_readback,
  owner=dict(result=owner_raw,comparison=owner_comparison,source_spec_relation=current_owner_source_relation,effective_spec=current_owner_spec_entry,
             current_to_e09_relation=current_owner_relation,prior_e09_source_spec_relation=owner_relation,prior_e09_effective_spec=owner_spec_entry),
  adjoint=dict(result=adjoint_result,source_spec_relation=adjoint_relation,effective_spec=adjoint_spec_entry,total_controls=1115,legacy_complete_trace_matches=745),
  integer_getter=dict(result=getter_result,total_states=4640,mutations=3,actual_function=pin(binding["current"]["definitions"][TARGET]),synthetic_external_contracts_preserved=True,current_relation=getter_current_relation,current_states=4640,current_mutations=3,current_contract_controller=CURRENT_GETTER_CONTRACT_PIN,current_derived_verifier=pin(binding["getter_binding"]["model"]),current_helper_bounded_contract_explicit=True,current_copy54_bounded_states=2640,current_copy54_guard_rejections=15,current_checked_intrinsic_rejections=5,whole_getter_readonly_claimed=False),
  client_diagnostics=dict(result=client_result,source_spec_relation=client_relation,effective_spec=client_spec_entry,counts=client_counts),
  graph_lifecycle=dict(report=dict(path=str(graph_root/"result/REPORT.json"),**pin(graph_report_raw)),proof=gp,source_relation=graph_relation,comparisons=40,mutants=4,child=graph_task.receipt),
  complete_original_semantic_core_extraction=extraction,three_group_execution=three_task.receipt,
  all_original_populations_retained=True,all_original_population_results_compared=True,
  all_verifier_callables_original=False,original_owner_adjoint_getter_graph_callables_unchanged=True,
  legacy_e09_ordinary_body_and_source_relations_rechecked=True,
  all_current110_physical_bytes_bound=True,all4470_current_semantic_definitions_reconstructed=True,
  current_physical_and_model_endpoints_bound=True,current_root_function_source_relations=root_relations,
  owner_function_rows=147,owner_helper_rows=14,root_component=context["root_component"],
  root_component_scope="Historical e09, prior47 and original130/132/134 complete relations retained; current147+14 reconstructs all4470 semantic definitions.",
  complete_physical_SOURCE_gate_required=True,compiler_executed=False,native_executed=False,prior_qualification_transferred=False)
 return final


# Current4483 adds explicit fixed inputs to the unchanged original five-model module.
CURRENT4483_UNIT = "heptatorch-current4483-source-7d8a-v6.service"
CURRENT4483_ASSET_PIN = {"bytes":5058,"sha256":"c58782469bd4b4aa2d6288a22bdb365af9adc627d697b6f0210d78ed26012309"}
CURRENT4483_THREE_FUNCTION = {"bytes":13995,"sha256":"7f112a67f37f486a954196a307675bc841662d92f800852f5c530fe9062e2d23"}
CURRENT4483_ORIGINAL_THREE_ACTUAL = {"bytes":13770,"sha256":"cdd4f0eebae7eb9fa0595af26ea94ccb9c8103043c2945d8ecaf1deedc7f1e53"}
CURRENT4483_INPUT_PINS = json.loads("{\"getter_controller\":{\"bytes\":81671,\"sha256\":\"abbccb6e9d70c883989773fb5ca91f878af9403ae8c66f1b4758a4b8cb868cd0\"},\"adjoint_controller\":{\"bytes\":47890,\"sha256\":\"6e176b6b900a2e00acab72a46d0c9ee99a88cc1ba2bebcaf305ead2e0baa05d3\"},\"owner_controller\":{\"bytes\":52325,\"sha256\":\"39f870246016ea03bb021a1d8e9c17da15a84265ed92de4255217e6b80f95e58\"},\"physical\":{\"bytes\":15674964,\"sha256\":\"917d6c66328fd743545e338ba41b0d05179e8090ed2699c5cce6c80305fc71d2\"},\"semantic\":{\"bytes\":15690136,\"sha256\":\"dbd1d67d24a8c51367276aebfd0114520ab11d8da8861708827e1a950d9544e3\"},\"reference_physical\":{\"bytes\":15697409,\"sha256\":\"38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6\"},\"reference_semantic\":{\"bytes\":15713632,\"sha256\":\"45d72545811e3a850ae3d8e8280059e287b38debbd00e7a96f1de0b2adbf890c\"},\"current_owner_union\":{\"bytes\":6057644,\"sha256\":\"3f8a1b1f4089bb35f6154de2f4103f9bb7f7a70e3e43bbb915397c13837365de\"},\"reference_adjoint_result\":{\"bytes\":409304,\"sha256\":\"d151b7c51272577eb3e8badc4ad5d48e6c8a7b06e14436d2140b70d962a520dd\"},\"scope\":{\"bytes\":2891790,\"sha256\":\"c8a658421e6d88097a83f8f6ad61e887012dc927918cfa6a5c69275c5934f6fb\"},\"projection\":{\"bytes\":13158910,\"sha256\":\"5c046928a8b53252cf43c7aeaa24146ad89074946aa008ecb2141143c38fea98\"},\"certificate\":{\"bytes\":230857,\"sha256\":\"36ebac466d0557d3e63e8682616101a166b3479d223e4701dc4cab3018660cfe\"},\"certificate_controller\":{\"bytes\":31054,\"sha256\":\"01e7e7d46b1f463b06d86ab942d476f417e18e8ee837bace6e5d407d80c61614\"},\"certificate_inputs\":{\"bytes\":6191,\"sha256\":\"d1e7c26f52bbab8665904c1df06fc75ed634def01d0f122c2aa6e59ef9560a13\"},\"package_inventory\":{\"bytes\":32557,\"sha256\":\"e0ffdafbda5da3dd804b043bad5b7f97bb0f2618f37939d6619ec4f0f90e7747\"},\"profile\":{\"bytes\":22499,\"sha256\":\"87679e70c5d752d5c08976552c3bf07fd004124e7e99050c2ddccf6da834c240\"}}")
def current4483_full_toplevel(raw,name):
 text=raw.decode();lines=text.splitlines(keepends=True);tree=ast.parse(text)
 rows=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name]
 need(len(rows)==1,"one complete current Core top-level callable "+name)
 node=rows[0]
 need(node.col_offset==0,"top-level source starts at original column")
 return "".join(lines[node.lineno-1:node.end_lineno]).encode()

def current4483_read_assets(context,read):
 controls=context["current_controls"]
 need(type(controls)is dict and set(controls)=={"schema","manifest","source","core","source_unit"}
      and controls["schema"]=="heptatorch.current4483.full-source.core-control-binding.v1"
      and controls["source_unit"]==CURRENT4483_UNIT,
      "one explicit new full SOURCE control binding")
 need(ident(controls["manifest"])==CURRENT4483_ASSET_PIN,"complete frozen new five-group manifest")
 raw=read(controls["manifest"]["path"],controls["manifest"]);manifest=json.loads(raw)
 need(manifest["schema"]=="heptatorch.current4483.five-original-groups-fixed-inputs.v1"
      and manifest["source_unit"]==CURRENT4483_UNIT
      and manifest["resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)
      and manifest["preparation_state"]=="PREPARED_INPUTS_ONLY"
      and manifest["full_SOURCE_admission"]is None and manifest["Core_gate_grant_issued"]is False,
      "new fixed inputs provide no Core authorization")
 need(ident(manifest["reference_manifest"])==CURRENT_MANIFEST
      and set(manifest["inputs"])==set(CURRENT4483_INPUT_PINS),"all original and new input roles")
 values={}
 for name,row in manifest["inputs"].items():
  need(ident(row)==CURRENT4483_INPUT_PINS[name],"exact whole fixed new source input "+name)
  values[name]=read(row["path"],row)
  need(type(values[name])is bytes and pin(values[name])==CURRENT4483_INPUT_PINS[name],"whole actual new source bytes "+name)
 need(manifest["physical_runtime"]==CURRENT4483_INPUT_PINS["physical"]
      and manifest["semantic_runtime"]==CURRENT4483_INPUT_PINS["semantic"],
      "both fixed new physical and semantic identities")
 inventory=json.loads(values["package_inventory"])
 need(inventory["schema"]=="heptatorch.final-compact-shared-complete112-binding.v1"
      and len(inventory["files"])==inventory["logical_file_count"]==112,
      "entire immutable current112 package inventory")
 rows={row["path"]:row for row in inventory["files"]}
 need(len(rows)==112,"all current112 paths unique")
 expected_groups={}
 for group,directory,count in GROUPS:
  expected_groups[group]={path[len(directory)+1:]:row for path,row in rows.items()if path.startswith(directory+"/")}
  need(len(expected_groups[group])==count,"all exact current source and client roles "+group)
 profile=json.loads(values["profile"])
 need(profile["source_counts"]==dict(functions=4483,blocks=44388,instructions=210013,units_planned=64)
      and profile["source_origin_index"]is None and profile["runtime_qualified"]is False,
      "original candidate profile remains unqualified and cannot substitute its origin gate")
 source_bridge={name:values[name]for name in("physical","semantic","scope","projection","certificate","certificate_controller","certificate_inputs")}
 source_bridge["usize_bits"]=64
 return dict(controls=controls,manifest=manifest,manifest_raw=raw,values=values,
             expected_groups=expected_groups,source_bridge=source_bridge)


def positioned_union_inverse_current4483(semantic,union,baseline):
 need(len(union["functions"])==157 and len(union["new_helpers"])==27,"complete current4483 157 functions and27 helpers")
 body=semantic;steps=[]
 for name,row in union["functions"].items():
  a,b=(row[key]["text"].encode()for key in("before","after"))
  need(pin(a)==ident(row["before"])and pin(b)==ident(row["after"]),"whole current union function endpoints")
  need(body.count(b)==1,"one complete current union after body")
  at=body.index(b);next_body=body[:at]+a+body[at+len(b):]
  steps.append(dict(kind="function",name=name,offset=at,before=pin(body),after=pin(next_body),removed=pin(b),inserted=pin(a)))
  body=next_body
 helpers=[]
 for name,row in union["new_helpers"].items():
  raw=row["text"].encode();need(pin(raw)==ident(row)and body.count(raw)==1,"one complete actual helper insertion")
  helpers.append((body.index(raw),name,raw))
 for at,name,raw in sorted(helpers,reverse=True):
  need(body[at:at+len(raw)]==raw,"complete helper at its real current position")
  next_body=body[:at]+body[at+len(raw):]
  steps.append(dict(kind="helper",name=name,offset=at,before=pin(body),after=pin(next_body),removed=pin(raw)))
  body=next_body
 need(body==baseline,"entire current semantic runtime inverses to the original4456 baseline")
 replay=body
 for step in reversed(steps):
  need(pin(replay)==step["after"],"complete inverse stage before positional replay")
  at=step["offset"];name=step["name"]
  if step["kind"]=="helper":
   raw=union["new_helpers"][name]["text"].encode();replay=replay[:at]+raw+replay[at:]
  else:
   a,b=(union["functions"][name][key]["text"].encode()for key in("before","after"))
   need(replay[at:at+len(a)]==a,"complete current union function replay preimage")
   replay=replay[:at]+b+replay[at+len(a):]
  need(pin(replay)==step["before"],"complete positional replay stage")
 need(replay==semantic,"every original function and twenty-seven real helper insertion positions reconstruct current semantic bytes")
 return dict(steps=steps,whole_before=pin(baseline),whole_after=pin(semantic),
             full_forward_inverse=True,helper_positions_not_assumed_to_be_at_tail=True)


def bind_current4483(context,semantic,after_rows,fixed,root,out,read,put,packed,M,owner_base,combined_raw,old_current):
 extension=current4483_read_assets(context,read);fresh=extension["values"]
 controls=context["current_reference_controls"]
 need(type(controls)is dict and set(controls)=={"schema","manifest","source","core","source_unit"}
      and controls["schema"]=="r47.current47.core-control-binding.v1"
      and controls["source_unit"]==CURRENT_UNIT,"complete explicit current Core control binding")
 need(ident(controls["manifest"])==CURRENT_MANIFEST,"fixed current five-group asset manifest")
 manifest_raw=read(controls["manifest"]["path"],controls["manifest"]);manifest=json.loads(manifest_raw)
 need(manifest["schema"]=="r54.c8fd.five-group-fixed-assets.v1"
      and manifest["resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648)
      and manifest["source_unit"]==CURRENT_UNIT and manifest["full_SOURCE_admission"]is None and manifest["preparation_state"]=="PREPARED_INPUTS_ONLY",
      "current assets are inputs to this actual SOURCE, without transferred qualification")
 groups=context["current_after"]
 need(set(groups)=={g for g,_,_ in GROUPS}and set(after_rows)==set(groups),"complete current110 membership")
 for g,directory,count in GROUPS:
  need(len(groups[g])==len(after_rows[g])==count and set(groups[g])==set(after_rows[g]),"complete actual current group")
  for name,raw in groups[g].items():need(type(raw)is bytes and pin(raw)==ident(after_rows[g][name]),"every complete current physical member "+g+"/"+name)
 need(pin(groups["source82"][RP])==extension["manifest"]["physical_runtime"]
      and groups["source82"][RP]==fresh["physical"]and semantic==fresh["semantic"],"complete actual new physical and semantic endpoints")
 need(pin(fresh["reference_physical"])==manifest["physical_runtime"],"whole original147 physical reference remains fixed")
 for group,directory,count in GROUPS:
  need(set(groups[group])==set(extension["expected_groups"][group]),"all new fixed physical support names")
  for name,raw in groups[group].items():
   need(pin(raw)==ident(extension["expected_groups"][group][name]),"every whole current112 physical member "+group+"/"+name)
 inputs={}
 for name,row in manifest["owner"]["files"].items():inputs[name]=read(row["path"],row)
 need(inputs["baseline"]==owner_base and inputs["old_spec"]==combined_raw,
      "whole reproduced original e09 Owner baseline and19-row spec")
 prior130_layer=manifest["owner"]["current_layer"];prior130_inputs={}
 need(set(prior130_layer)=={"relation","semantic","union","current","difference"},"all five original130 assets retained")
 for name in("relation","semantic","union"):prior130_inputs[name]=read(prior130_layer[name]["path"],prior130_layer[name])
 for name in("current","difference"):prior130_inputs[name]=current_decode(read(prior130_layer[name]["compressed"]["path"],prior130_layer[name]["compressed"]),prior130_layer[name]["decoded"])
 layer=manifest["owner"]["current134_layer"];layer_inputs={}
 need(set(layer)=={"relation","semantic","union","current","difference","relation134","relation132"},"all seven current134 assets")
 for name in("relation","semantic","union"):layer_inputs[name]=read(layer[name]["path"],layer[name])
 for name in("current","difference","relation134","relation132"):layer_inputs[name]=current_decode(read(layer[name]["compressed"]["path"],layer[name]["compressed"]),layer[name]["decoded"])
 prior134_layer=layer;prior134_inputs=layer_inputs
 layer=manifest["owner"]["current147_layer"];layer_inputs={}
 need(set(layer)=={"relation","semantic","union","current","difference","source_relation","previous_physical"},"all seven explicit current147 inputs")
 for name in("relation","semantic","union","source_relation","previous_physical"):layer_inputs[name]=read(layer[name]["path"],layer[name])
 for name in("current","difference"):layer_inputs[name]=current_decode(read(layer[name]["compressed"]["path"],layer[name]["compressed"]),layer[name]["decoded"])
 need(layer_inputs["semantic"]==fresh["reference_semantic"],"complete original4470 semantic reference retained")
 reference_semantic=layer_inputs["semantic"]
 union=json.loads(layer_inputs["union"]);prior_union=json.loads(inputs["union"]);baseline=M.parse_source(owner_base);current=M.parse_source(reference_semantic);prior47=M.parse_source(inputs["semantic"])
 need(len(baseline["definitions"])==4456 and len(prior47["definitions"])==4461 and len(current["definitions"])==4470
      and pin(owner_base)==ident(union["parent_runtime"])==ident(prior_union["parent_runtime"]),"complete original4456/prior4461/current4470 populations")
 need(apply_dictionary(baseline["definitions"],prior_union)==prior47["definitions"]and len(prior_union["functions"])==70 and len(prior_union["new_helpers"])==5,"all prior70plus5 definitions reconstructed")
 need(apply_dictionary(baseline["definitions"],union)==current["definitions"]and len(union["functions"])==147 and len(union["new_helpers"])==14,"every current4470 definition from complete147plus14 union")
 prior130_union=json.loads(prior130_inputs["union"]);prior130_definitions=apply_dictionary(baseline["definitions"],prior130_union)
 need(len(prior130_union["functions"])==130 and len(prior130_union["new_helpers"])==14 and len(prior130_definitions)==4470,"entire original130plus14 source composition retained")
 need(layer_inputs["relation"][:len(prior130_inputs["relation"])]==prior130_inputs["relation"],"whole original130 relation preserved as the new source prefix")
 prior134_union=json.loads(prior134_inputs["union"]);prior134_definitions=apply_dictionary(baseline["definitions"],prior134_union)
 need(len(prior134_union["functions"])==134 and len(prior134_union["new_helpers"])==14 and len(prior134_definitions)==4470
      and prior134_definitions==M.parse_source(prior134_inputs["semantic"])["definitions"],"all original134plus14 complete semantic definitions retained")
 need(layer_inputs["relation"][:len(prior134_inputs["relation"])]==prior134_inputs["relation"],"entire original134 relation retained as exact source prefix")
 OwnerCurrentRelation=module("_current147_to134_to132_to130_to_prior70_owner_relation",layer_inputs["relation"],layer["relation"]["path"])
 prior134_bridge=dict(original_relation_raw=prior130_inputs["relation"],prior130_current_raw=prior130_inputs["current"],prior130_difference_raw=prior130_inputs["difference"],
                   prior130_union_raw=prior130_inputs["union"],prior130_semantic_raw=prior130_inputs["semantic"],current_semantic_raw=prior134_inputs["semantic"],
                   prior130_definitions=prior130_definitions,relation134_raw=prior134_inputs["relation134"],relation132_raw=prior134_inputs["relation132"])
 owner_bridge=dict(prior134_bridge=prior134_bridge,prior134_current_raw=prior134_inputs["current"],prior134_difference_raw=prior134_inputs["difference"],
                   prior134_union_raw=prior134_inputs["union"],prior134_semantic_raw=prior134_inputs["semantic"],prior134_definitions=prior134_definitions,
                   current_semantic_raw=reference_semantic,current_source_relation_raw=layer_inputs["source_relation"],original_owner134_relation_raw=prior134_inputs["relation"])
 inverse=positioned_union_inverse(reference_semantic,union,owner_base)
 getter_controller=fresh["getter_controller"]
 need(getter_controller[:55543]==CURRENT_GETTER_CONTRACT_TEXT.encode()
      and pin(getter_controller[:55543])==CURRENT_GETTER_CONTRACT_PIN,"entire embedded original Getter prefix preserved")
 GetterRelation=module("_current_getter_complete_relation",getter_controller,str(root/"CURRENT_GETTER_RELATION.embedded.py"))
 getter_bridge=dict(previous_current_definitions=prior134_definitions,previous_physical_raw=layer_inputs["previous_physical"],
   previous_semantic_raw=prior134_inputs["semantic"],current_source_relation_raw=layer_inputs["source_relation"],original_contract_raw=getter_controller[:26969])
 getter_binding=GetterRelation.derive_binding_current4483(old_current["definitions"],current["definitions"],fresh["reference_physical"],reference_semantic,
   fixed["GETTER_SEMANTICS.py"],fixed["component/HIA_PATCH_SPEC.json"],fixed["component/FROZEN_HIA_VM.py"],getter_bridge,extension["source_bridge"])
 getter_binding["relation"]["current_contract_controller"]=dict(pin(getter_controller),whole_utf8=getter_controller.decode())
 owner_abi=[];units={n:b for n,b in groups["source82"].items()if n.startswith("tools/current_runtime/source/units/")and n.endswith(".hepta")}
 need(len(units)==64,"all64 actual physical unit members")
 for name,row in union["new_helpers"].items():
  body=row["text"].encode();owners=[n for n,raw in units.items()if raw.count(body)==1]
  need(len(owners)==1 and sum(raw.count(body)for raw in units.values())==1,"one real current physical helper definition")
  path=owners[0];unit=M.parse_source(units[path],unit=True)
  need(unit["definitions"][name]==current["definitions"][name]==body and name in unit["exports"]
       and unit["signatures"][name]==current["signatures"][name],"complete actual helper owner/export/ABI")
  owner_abi.append(dict(name=name,source_path=path,body=pin(body),signature=context["G"].plain(current["signatures"][name])))
 owner_inputs={name:current_decode(inputs[name],manifest["owner"]["decoded"][name])for name in("current","old","difference")}
 reference70,reference_bridge_proof=OwnerCurrentRelation.verify(json.loads(layer_inputs["current"]),layer_inputs["current"],owner_inputs["current"],layer_inputs["difference"],
  layer_inputs["union"],inputs["union"],prior47["definitions"],current["definitions"],owner_bridge)
 need(enc(reference70)==owner_inputs["current"],"complete actual reference147-to134-to132-to130-to70 static preparation")
 reference_bridge_summary=dict(complete_proof=pin(enc(reference_bridge_proof)),all_actual_reference_records_reverified=True,model_executed=False,fresh_original_model_call_still_required=True)
 del reference70,reference_bridge_proof
 OwnerRelation=module("_current_original_owner_relation",inputs["relation"],manifest["owner"]["files"]["relation"]["path"])
 adjoint_row=manifest["adjoint"]["relation"];adjoint_raw=read(adjoint_row["path"],adjoint_row)
 Adj=module("_current_complete_adjoint_relation",adjoint_raw,adjoint_row["path"])
 adjoint_request=manifest["adjoint"]["inputs"]
 client_rows=manifest["client"];client_inputs={}
 for name in("model","warning_fixture","spec","support","factory_report","selected","fields","result_relation","prior_result_relation","prior47_spec","prior47_index"):
  row=client_rows[name];client_inputs[name]=read(row["path"],row)
 for name in("expected_current","prior_complete","complete_two_client_inverse","prior47_expected_current","current_source_relation"):
  row=client_rows[name];client_inputs[name]=current_decode(read(row["compressed"]["path"],row["compressed"]),row["decoded"])
 original_support=json.loads(client_inputs["support"])
 for role in("client14","canonical_client14"):
  need(set(original_support[role])==set(groups[role]),"all14 current diagnostic support names")
  for name,raw in groups[role].items():need(ident(original_support[role][name])==pin(raw),"complete actual diagnostic support member "+role+"/"+name)
 prior_index=json.loads(client_inputs["prior47_index"]);prior_groups={g:context["current_prior47_after"][g]for g in("client14","canonical_client14")}
 for g in("client14","canonical_client14"):
  need(set(prior_groups[g])==set(prior_index[g])==set(groups[g])and len(prior_groups[g])==14,"all prior47 and actual current client members")
  for name,raw in prior_groups[g].items():need(type(raw)is bytes and pin(raw)==ident(prior_index[g][name]),"complete prior47 support source bytes")
 source_relation=dict(
  schema="heptatorch.current110.current147-owner-complete-source-relation.v1",
  original_e09_spec=dict(pin(combined_raw),whole_utf8=combined_raw.decode()),
  current_spec=dict(pin(layer_inputs["union"]),whole_utf8=layer_inputs["union"].decode()),
  prior47_spec=dict(pin(inputs["union"]),whole_utf8=inputs["union"].decode()),
  original4456_baseline=dict(pin(owner_base),whole_utf8=owner_base.decode()),
  complete_current_semantic=dict(pin(reference_semantic),whole_utf8=reference_semantic.decode()),
  exact_function_and_helper_positional_inverse=inverse,all4470_definitions_equal_current=True,
  owner_function_rows=147,owner_helper_rows=14,all_current_physical_helper_owner_ABIs=owner_abi,
  reference_physical_runtime=pin(fresh["reference_physical"]),original_verifier=pin(fixed["OWNER_MODEL.py"]),
  original_current130_spec=dict(pin(prior130_inputs["union"]),whole_utf8=prior130_inputs["union"].decode()),
  complete_actual_reference_bridge_preparation=reference_bridge_summary,
  source_qualification_requires_parent_full_projection=True)
 # Bind the complete new semantic dictionary and all actual helper owners before the parent grant.
 reference_current=current
 new_current=M.parse_source(semantic);new_union=json.loads(fresh["current_owner_union"])
 need(len(new_current["definitions"])==4483 and len(new_union["functions"])==157
      and len(new_union["new_helpers"])==27,"entire new4483/157/27 source population")
 need(pin(owner_base)==ident(new_union["parent_runtime"])
      and apply_dictionary(baseline["definitions"],new_union)==new_current["definitions"],
      "every new4483 definition reconstructed from complete original4456 baseline")
 current_inverse=positioned_union_inverse_current4483(semantic,new_union,owner_base)
 physical=M.parse_source(groups["source82"][RP])
 need(set(physical["definitions"])==set(new_current["definitions"]),"all actual current physical and semantic names")
 new_owner_abi=[]
 for name,row in new_union["new_helpers"].items():
  body=row["text"].encode();owners=[n for n,raw in units.items()if raw.count(body)==1]
  need(len(owners)==1 and sum(raw.count(body)for raw in units.values())==1,"one actual physical owner for each of27 helpers")
  path=owners[0];unit=M.parse_source(units[path],unit=True)
  need(unit["definitions"][name]==new_current["definitions"][name]==physical["definitions"][name]==body
       and name in unit["exports"]and unit["signatures"][name]==new_current["signatures"][name]
       and unit["signatures"][name]==physical["signatures"][name],"complete new helper owner/export/ABI")
  new_owner_abi.append(dict(name=name,source_path=path,body=pin(body),signature=context["G"].plain(physical["signatures"][name])))
 current_reference=json.loads(layer_inputs["current"])
 need(len(current_reference["complete_real_helpers"])==328,"whole original147 executed helper population")
 for name,row in current_reference["complete_real_helpers"].items():
  body=row["whole_utf8"].encode()
  need(body==reference_current["definitions"][name]==new_current["definitions"][name]
       and pin(body)==ident(row),"all328 observed original helper bodies remain complete and identical")
 need(fresh["owner_controller"][:len(layer_inputs["relation"])]==layer_inputs["relation"],
      "entire original147/134/132/130/70 Owner relation prefix unchanged")
 need(fresh["adjoint_controller"][:len(adjoint_raw)]==adjoint_raw,
      "entire original147 Adjoint relation prefix unchanged")
 Owner4483Relation=module("_current4483_owner_to_complete_original147",fresh["owner_controller"],
                         extension["manifest"]["inputs"]["owner_controller"]["path"])
 Adj4483=module("_current4483_adjoint_to_complete_original147",fresh["adjoint_controller"],
               extension["manifest"]["inputs"]["adjoint_controller"]["path"])
 owner4483_bridge=dict(baseline=owner_base,reference_physical=fresh["reference_physical"],
  reference_semantic=reference_semantic,reference_union=layer_inputs["union"],
  current_union=fresh["current_owner_union"],reference_result=layer_inputs["current"],
  getter_controller=getter_controller,current_source_bridge=extension["source_bridge"])
 need(set(owner4483_bridge)==set(Owner4483Relation.CI_OWNER4483_PINS)|{"current_source_bridge"},
      "all explicit new Owner source roles")
 for name,want in Owner4483Relation.CI_OWNER4483_PINS.items():
  need(pin(owner4483_bridge[name])==want,"all complete new Owner source identities "+name)
 adjoint4483_bridge=dict(getter_controller=getter_controller,
  reference_physical=fresh["reference_physical"],reference_result=fresh["reference_adjoint_result"],
  current_source_bridge=extension["source_bridge"])
 need(set(adjoint4483_bridge)==set(Adj4483.CURRENT4483_ADJOINT_PINS)|{"current_source_bridge"},
      "all explicit new Adjoint source roles")
 for name,want in Adj4483.CURRENT4483_ADJOINT_PINS.items():
  need(pin(adjoint4483_bridge[name])==want,"all complete new Adjoint source identities "+name)
 need(enc(adjoint_request)==enc(Adj4483.CURRENT4483_ADJOINT_ORIGINAL_REQUEST),
      "eight original Adjoint reads remain deferred to the original post-grant child")
 current_relation=dict(schema="heptatorch.current4483.complete-five-group-source-binding.v1",
  original_reference147_source_relation=source_relation,
  current_spec=dict(pin(fresh["current_owner_union"]),whole_utf8=fresh["current_owner_union"].decode()),
  current_semantic=dict(pin(semantic),whole_utf8=semantic.decode()),
  current_physical=pin(groups["source82"][RP]),complete_all4483_positional_inverse=current_inverse,
  all4483_definitions_equal_current=True,all27_helper_owner_ABIs=new_owner_abi,
  complete_getter_source_relation=getter_binding["relation"],
  fixed_new_manifest=dict(pin(extension["manifest_raw"]),whole_utf8=extension["manifest_raw"].decode()),
  fixed_original_manifest=dict(pin(manifest_raw),whole_utf8=manifest_raw.decode()),
  original_owner_and_Adjoint_relation_prefixes_unchanged=True,
  original1115_745_5_model_still_required=True,original_Getter4640_and3_still_required=True,
  original_complete_Owner_Client_Graph_populations_still_required=True,
  Core_grant=False,full_SOURCE_admission=None)
 asset_rows=current_asset_rows(manifest)
 for path,row in current_asset_rows(extension["manifest"]).items():
  need(path not in asset_rows or asset_rows[path]==row,"one unchanged identity for every original/new asset")
  asset_rows[path]=row
 for row in(controls["manifest"],extension["controls"]["manifest"]):
  need(row["path"]not in asset_rows or asset_rows[row["path"]]==dict(path=row["path"],**ident(row)),
       "manifest control paths cannot alias a different input")
  asset_rows[row["path"]]=dict(path=row["path"],**ident(row))
 return dict(controls=extension["controls"],manifest=extension["manifest"],manifest_raw=extension["manifest_raw"],
  reference_controls=controls,reference_manifest=manifest,reference_manifest_raw=manifest_raw,
  asset_rows=asset_rows,groups=groups,current=new_current,reference147_current=reference_current,
  owner_base=owner_base,union=new_union,union_raw=fresh["current_owner_union"],
  owner_reference=owner_inputs,OwnerRelation=OwnerRelation,old_spec_raw=combined_raw,
  prior47_current=prior47,prior47_union_raw=inputs["union"],current_owner_reference=layer_inputs,
  OwnerCurrentRelation=OwnerCurrentRelation,Owner4483Relation=Owner4483Relation,
  owner_bridge=owner_bridge,owner4483_bridge=owner4483_bridge,prior47_groups=prior_groups,
  old_current=old_current,owner_source_relation=current_relation,
  Adj=Adj,Adj4483=Adj4483,adjoint_request=adjoint_request,adjoint4483_bridge=adjoint4483_bridge,
  client=client_inputs,client_rows=client_rows,GetterRelation=GetterRelation,getter_binding=getter_binding)


class GraphTaskCurrent4483:
 def __init__(self,context,after_rows,fixed,root,out,read,put,packed,mark):
  self.read=read;self.put=put;self.packed=packed;self.root=Path(out)/"graph-model";self.after_rows=after_rows;self.collected=False;self.launch_clock=None;self.receipt=None
  self.child_source_path=Path(root).parent/"GRAPH_GROUP_CHILD.py";self.child_original_raw=read(self.child_source_path,GRAPH_CHILD)
  prior_unit=b"heptatorch-r47-c188-complex-real-export-copy-format-source-precision-v5a-followupv2.service"
  need(self.child_original_raw.count(prior_unit)==1,"one original graph child service binding")
  self.child_raw=self.child_original_raw.replace(prior_unit,CURRENT4483_UNIT.encode(),1)
  need(self.child_raw.count(CURRENT4483_UNIT.encode())==1 and self.child_raw.replace(CURRENT4483_UNIT.encode(),prior_unit,1)==self.child_original_raw,"entire graph child service-only inverse")
  self.child_identity=pin(self.child_raw)
  self.child_service_relation=dict(original=dict(GRAPH_CHILD,whole_utf8=self.child_original_raw.decode()),current=dict(self.child_identity,whole_utf8=self.child_raw.decode()),exact_before=prior_unit.decode(),exact_after=CURRENT4483_UNIT,whole_forward_inverse=True,original_model_and_all40and4_predicates_unchanged=True)
  self.observation_path=Path(root).parent/"GRAPH_ISOLATED_ORIGINAL_PROOF.json";self.observation_raw=read(self.observation_path,GRAPH_OBSERVATION_PROOF)
  M=context["M"];GS=json.loads(fixed["GRAPH_SPEC.json"]);ga=GS["whole_after_utf8"].encode();gb=GS["whole_before_utf8"].encode()
  need(pin(ga)==GS["after"]and pin(gb)==GS["before"]and len(ga)==638,"fixed graph request before/after")
  self.baseline_rows={g:{}for g,_,_ in GROUPS};self.baseline_rows["source82"]=copy.deepcopy(after_rows["source82"]);jobs=[];self.graph_relations=[]
  for g,directory,_ in GROUPS:
   if g=="source82":continue
   for n,b in context["after"][g].items():
    a,relation=graph_current_request_baseline(g,b,GS)if n=="heptatorch/_tensor.py"else(b,None)
    if n=="heptatorch/_tensor.py":
     need(relation["before"]["whole_utf8"].encode()==a and relation["after"]["whole_utf8"].encode()==b,"whole exact current graph request relation")
     self.graph_relations.append(relation)
    jobs.append((g,n,self.root/"baseline"/directory/n,a))
  import concurrent.futures
  def graph_write(job):
   g,n,p,b=job;return g,n,put(p,b)
  with concurrent.futures.ThreadPoolExecutor(max_workers=4)as pool:
   for g,n,row in pool.map(graph_write,jobs):self.baseline_rows[g][n]=row
  need(len(jobs)==28 and all(len(self.baseline_rows[g])==c for g,_,c in GROUPS),"all graph support110 identities")
  graph_index=dict(schema="r47.getw32-fp8.graph-lifecycle-baseline-support.v1",**self.baseline_rows,**context["counts"],limits=dict(M.LIMITS),actual_source=None,actual_model=None,actual_native=None)
  graph_index_entry=put(self.root/"BASELINE_CURRENT_SUPPORT_INDEX.json",graph_index)
  support=dict(schema="r47.getw32-fp8.current-physical-model-support-index.v1",**context["counts"],limits=dict(M.LIMITS),**after_rows,actual_structure=True,actual_source=None,actual_model=None,actual_cold=None,actual_native=None)
  self.support_raw=enc(support);self.support_entry=put(self.root/"CURRENT_PHYSICAL_SUPPORT_INDEX.json",self.support_raw)
  graph_input=dict(schema="r47.getw32-fp8.current-graph-model-input.v1",source_parent_index=graph_index_entry,client_files={g:after_rows[g]for g in("client14","canonical_client14")},current_physical_support=self.support_entry,original_graph_spec=pin(fixed["GRAPH_SPEC.json"]),input_binding_only=True,native_executed=False)
  graph_input_entry=put(self.root/"client-proposal-v1/REPORT.json",graph_input);put(self.root/"client-proposal-v1/HANDOFF.json",dict(report=graph_input_entry,input_binding_only=True))
  self.graph_program=put(self.root/"model-controls-v1/MODEL.py",fixed["GRAPH_MODEL.original.py"]);self.original_model=fixed["GRAPH_MODEL.original.py"];self.graph_spec=fixed["GRAPH_SPEC.json"]
  child_program=put(self.root/"GRAPH_GROUP_CHILD.py",self.child_raw);self.cg=source_cgroup()
  need(self.cg["memory_max"].strip()=="2147483648"and self.cg["path"].endswith("/"+CURRENT4483_UNIT),"actual current total180s/2GiB stage context")
  q=dict(schema="r47.getw32-fp8.graph-same-source-cgroup-inputs.v1",output=str(self.root/"child-actual"),controller=self.child_identity,model=self.graph_program,model_output=str(self.root/"result"),model_argv=[self.graph_program["path"],"--output",str(self.root/"result")],parent_cgroup=self.cg,outer_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),expected_proof=GRAPH_OBSERVATION_PROOF)
  self.qraw=enc(q);put(self.root/"CHILD_INPUTS.json",self.qraw)
  command=[sys.executable,"-I","-S","-B",child_program["path"],self.qraw.decode()];environment={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8","PYTHONHASHSEED":"0"}
  self.launch=dict(command=command,cwd=str(self.root),env=environment,stdin=None,stdout=str(self.root/"child.stdout.log"),stderr=str(self.root/"child.stderr.log"),same_parent_cgroup=self.cg,outer_resource=q["outer_resource"],original_model=self.graph_program,child_controller=child_program,original_model_argv=q["model_argv"],original_program_and_population_unmodified=True)
  put(self.root/"CHILD_LAUNCH.json",enc(self.launch));self.so=(self.root/"child.stdout.log").open("xb");self.se=(self.root/"child.stderr.log").open("xb");self.launch_clock=time.monotonic_ns()
  try:self.process=subprocess.Popen(command,cwd=self.root,env=environment,stdin=subprocess.DEVNULL,stdout=self.so,stderr=self.se)
  except BaseException:
   self.so.close();self.se.close();raise
 def wait(self,cancel=False):
  if self.collected:return self.wait_result
  pid=0;status=None;usage=None;terminated=False
  if cancel:
   pid,status,usage=os.wait4(self.process.pid,os.WNOHANG)
   if pid==0:os.kill(self.process.pid,signal.SIGTERM);terminated=True
  if pid==0:pid,status,usage=os.wait4(self.process.pid,0)
  need(pid==self.process.pid,"exact original group child wait4");self.process.returncode=os.waitstatus_to_exitcode(status)
  for stream in(self.so,self.se):stream.flush();os.fsync(stream.fileno());stream.close()
  self.wait_result=dict(pid=pid,status=status,exit_code=self.process.returncode,elapsed_since_launch_ns=time.monotonic_ns()-self.launch_clock,observed_wait_finished_ns=time.time_ns(),user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,maxrss_kib=usage.ru_maxrss,cancelled_due_to_parent_failure=cancel,terminated_by_parent=terminated,stdout=dict(path=str(self.root/"child.stdout.log"),**pin(self.read(self.root/"child.stdout.log"))),stderr=dict(path=str(self.root/"child.stderr.log"),**pin(self.read(self.root/"child.stderr.log"))),both_streams_EOF=True,source_cgroup_at_launch=self.cg)
  self.wait_pin=self.put(self.root/"CHILD_WAIT4.json",self.wait_result);self.collected=True;return self.wait_result
 def complete(self,support_entry):
  wait=self.wait();need(wait["exit_code"]==0 and not wait["cancelled_due_to_parent_failure"],"complete original graph child exit0")
  actual_raw=self.read(self.root/"child-actual/ACTUAL.json");actual=json.loads(actual_raw)
  need(actual["status"]=="PASS_ORIGINAL_GRAPH40_AND4_SAME_SOURCE_CGROUP"and actual["exit_code"]==0 and actual["pid"]==wait["pid"]and actual["ppid"]==os.getpid(),"complete original child actual")
  need(actual["initial_cgroup"]==actual["final_cgroup"]==self.cg and actual["outer_resource"]==dict(timeout_seconds=180,memory_max_bytes=2147483648),"one unchanged original total resource envelope")
  need(actual["original_model"]==self.graph_program and actual["original_argv"]==self.launch["original_model_argv"],"complete original model and CLI")
  need(self.read(support_entry["path"],support_entry)==self.support_raw,"graph and diagnostic complete physical support identical")
  rr=self.read(self.root/"result/REPORT.json");r=json.loads(rr)
  need(r["status"]=="PASS_DIFFERENTIAL_CLIENT_LIFECYCLE_MODEL"and r["comparison_count"]==40 and len(r["negative_controls"])==4,"all original40 lifecycle comparisons and four actual mutants")
  for k in("all_application_grad_mode_and_finalizer_effects_equal","all_owner_final_states_equal","original_per_frame_sync_unchanged","exact_original_client_methods_used"):need(r[k]is True,"complete original graph predicate "+k)
  gp=r["proof"];proof=self.read(Path(gp["path"]),gp);need(pin(proof)==GRAPH_OBSERVATION_PROOF and proof==self.observation_raw,"complete current original result equals fixed same-input observation")
  stdout=self.read(self.root/"child.stdout.log");printed=json.loads(stdout);hraw=self.read(printed["handoff"]["path"],printed["handoff"]);h=json.loads(hraw)
  need(printed["status"]==r["status"]and self.read(h["report"]["path"],h["report"])==rr,"whole original stdout/handoff/report")
  self.put(self.root/"OUTPUT.txt",stdout)
  need(self.read(self.child_source_path,GRAPH_CHILD)==self.child_original_raw and self.read(self.observation_path,GRAPH_OBSERVATION_PROOF)==self.observation_raw and self.read(self.graph_program["path"],self.graph_program)==self.original_model,"all original executable/proof inputs unchanged")
  self.receipt=dict(actual=dict(path=str(self.root/"child-actual/ACTUAL.json"),**pin(actual_raw)),wait4=self.wait_pin,launch=dict(path=str(self.root/"CHILD_LAUNCH.json"),**pin(enc(self.launch))),same_original_cgroup=True,original180_seconds_total=True,memory_max_bytes=2147483648)
  relation=self.packed(self.root.parent/"GRAPH_COMPLETE_SOURCE_RELATION.json.zlib",dict(original_model=pin(self.original_model),original_graph_spec=pin(self.graph_spec),graph_child_service_only_whole_inverse=self.child_service_relation,all28_baseline_support=self.baseline_rows,current_physical_support=self.after_rows,whole_two_method_inverses=self.graph_relations,original40_and4_executed=True,same_cgroup_child=self.receipt,complete_original_result_equal_fixed_observation=GRAPH_OBSERVATION_PROOF))
  return rr,r,gp,relation
 def cleanup(self):
  if not self.collected:self.wait(cancel=True)


class ThreeGroupTaskCurrent4483:
 def __init__(self,work,context,semantic,after_rows,fixed,root,out,read,put,mark):
  self.root=Path(out)/"three-group-child";self.root.mkdir(parents=True,exist_ok=False);self.read=read;self.put=put;self.fixed=fixed;self.fixed_root=Path(root);self.collected=False;self.receipt=None
  self.controller_path=Path(__file__);self.controller_raw=read(self.controller_path);self.cg=source_cgroup()
  need(self.cg["memory_max"].strip()=="2147483648"and self.cg["path"].endswith("/"+CURRENT4483_UNIT),"current total180s/2GiB source unit")
  need(pin(current4483_full_toplevel(self.controller_raw,"three_original_groups_current4483"))==CURRENT4483_THREE_FUNCTION,
       "actual complete derived three-group callable matches its frozen descriptor")
  need(pin(current4483_full_toplevel(self.controller_raw,"three_original_groups"))==CURRENT4483_ORIGINAL_THREE_ACTUAL,
       "entire actual original three-group source is retained independently of historical metadata")
  self.memory_at_launch=source_memory(self.cg);self.environment=dict(os.environ);self.original_argv=list(sys.orig_argv)
  self.q=dict(schema="r47.getw32-fp8.three-original-groups-fork-inputs.v1",controller=dict(path=str(self.controller_path),**pin(self.controller_raw)),callable=dict(name="three_original_groups_current4483",source=CURRENT4483_THREE_FUNCTION,reference_original_descriptor=THREE_FUNCTION,observed_original_full_function=CURRENT4483_ORIGINAL_THREE_ACTUAL,historical_original_span=THREE_ORIGINAL_SPAN,original_Adjoint_and_Getter_callables_unchanged=True,current_getter_contract=CURRENT4483_INPUT_PINS["getter_controller"],current_getter_derived_callable=pin(context["current_binding"]["getter_binding"]["model"]),current_client_callable=pin(context["current_binding"]["client"]["model"]),current_warning_fixture=pin(context["current_binding"]["client"]["warning_fixture"])),execution="fork_frozen_complete_callable",current_semantic_runtime=pin(semantic),parent_runtime=pin(context["parent"]["source82"][RP]),physical_all110=after_rows,counts=context["counts"],current_controls=context["current_binding"]["controls"],all_current_inputs=context["current_binding"]["asset_rows"],all35_original_inputs={n:dict(path=str(self.fixed_root/n),**pin(b))for n,b in fixed.items()},parent_cgroup=self.cg,parent_memory=self.memory_at_launch,parent_argv=self.original_argv,env=self.environment,outer_resource=dict(timeout_seconds=180,memory_max_bytes=2147483648),populations=dict(adjoint_controls=1115,legacy_traces=745,getter_states=4640,getter_mutations=3,client_cases_each=160,client_backward_each=480,client_all_original_negatives=True),all_original_populations_and_result_predicates_retained=True,current_client_derived_callable_explicit=True,no_model_result_reused=True)
  self.qraw=enc(self.q);self.input_pin=put(self.root/"INPUTS.json",self.qraw)
  self.launch=dict(schema="r47.getw32-fp8.three-original-groups-fork-launch.v1",operation="os.fork",command=self.original_argv,cwd=os.getcwd(),env=self.environment,stdin="inherited_original_source_stdin",stdout=str(self.root/"stdout.log"),stderr=str(self.root/"stderr.log"),controller=self.q["controller"],callable=self.q["callable"],input=self.input_pin,same_parent_cgroup=self.cg,outer_resource=self.q["outer_resource"],no_independent_deadline_or_memory_allowance=True)
  self.launch_pin=put(self.root/"LAUNCH.json",self.launch)
  self.so=(self.root/"stdout.log").open("xb");self.se=(self.root/"stderr.log").open("xb")
  sys.stdout.flush();sys.stderr.flush();self.launch_clock=time.monotonic_ns();self.parent_pid=os.getpid()
  try:self.pid=os.fork()
  except BaseException:self.so.close();self.se.close();raise
  if self.pid==0:
   os.dup2(self.so.fileno(),1);os.dup2(self.se.fileno(),2);self.so.close();self.se.close()
   started=time.time_ns();clock=time.monotonic_ns();cpu=time.process_time_ns();phases=[];exit_code=1;R=dict(schema="r47.getw32-fp8.three-original-groups-child.v1",status="FAIL_THREE_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP",started_ns=started,pid=os.getpid(),ppid=os.getppid(),uid=os.getuid(),gid=os.getgid(),input=self.input_pin,launch=self.launch_pin,controller=self.q["controller"],callable=self.q["callable"],all_original_populations_and_result_predicates_retained=True,current_client_derived_callable_explicit=True,outer_resource=self.q["outer_resource"],compiler_executed=False,native_executed=False)
   def child_mark(name):
    row=dict(name=name,elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu);phases.append(row);print(json.dumps(dict(three_group_phase=row),sort_keys=True),flush=True)
   try:
    R["initial_cgroup"]=source_cgroup();R["initial_memory"]=source_memory(R["initial_cgroup"])
    need(os.getppid()==self.parent_pid and R["initial_cgroup"]==self.cg and dict(os.environ)==self.environment and list(sys.orig_argv)==self.original_argv,"fork child unchanged parent identity and resource envelope")
    need(read(self.controller_path)==self.controller_raw and read(self.input_pin["path"],self.input_pin)==self.qraw,"complete frozen child controller and invocation")
    result=work(child_mark)
    need(type(result)is dict and set(result)==set(THREE_RESULT_KEYS),"complete three-group result fields")
    result_pin=put(self.root/"RESULT.json",result)
    for n,b in fixed.items():need(read(self.fixed_root/n,pin(b))==b,"all35 original semantic inputs unchanged in child")
    need(read(self.controller_path)==self.controller_raw and read(self.input_pin["path"],self.input_pin)==self.qraw,"final unchanged complete child control")
    R["final_cgroup"]=source_cgroup();R["final_memory"]=source_memory(R["final_cgroup"])
    need(R["initial_cgroup"]==R["final_cgroup"]==self.cg and dict(os.environ)==self.environment,"same original cgroup and environment throughout")
    R.update(status="PASS_THREE_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP",result=result_pin,all_original_populations_retained=True,full_original_results_written=True);exit_code=0
   except BaseException as e:
    import traceback
    R["error"]=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
   R.update(finished_ns=time.time_ns(),elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,exit_code=exit_code,phases=phases)
   try:
    actual_pin=put(self.root/"ACTUAL.json",R);print(json.dumps(dict(status=R["status"],actual=actual_pin),sort_keys=True),flush=True);sys.stderr.flush();os.fsync(1);os.fsync(2)
   except BaseException:
    import traceback
    traceback.print_exc();sys.stderr.flush();exit_code=1
   os._exit(exit_code)
  need(self.pid>0,"one real fork child")
  mark("three_original_groups_child_started_same180s2GiB_cgroup")
 def wait(self,cancel=False):
  if self.collected:return self.wait_result
  pid=0;status=None;usage=None;terminated=False
  if cancel:
   pid,status,usage=os.wait4(self.pid,os.WNOHANG)
   if pid==0:os.kill(self.pid,signal.SIGTERM);terminated=True
  if pid==0:pid,status,usage=os.wait4(self.pid,0)
  need(pid==self.pid,"exact three-group child wait4")
  for stream in(self.so,self.se):stream.flush();os.fsync(stream.fileno());stream.close()
  self.wait_result=dict(pid=pid,status=status,exit_code=os.waitstatus_to_exitcode(status),elapsed_since_launch_ns=time.monotonic_ns()-self.launch_clock,observed_wait_finished_ns=time.time_ns(),user_cpu_seconds=usage.ru_utime,system_cpu_seconds=usage.ru_stime,maxrss_kib=usage.ru_maxrss,cancelled_due_to_parent_failure=cancel,terminated_by_parent=terminated,stdout=dict(path=str(self.root/"stdout.log"),**pin(self.read(self.root/"stdout.log"))),stderr=dict(path=str(self.root/"stderr.log"),**pin(self.read(self.root/"stderr.log"))),both_streams_EOF=True,source_cgroup_at_launch=self.cg,memory_at_launch=self.memory_at_launch,memory_at_collection=source_memory(self.cg))
  self.wait_pin=self.put(self.root/"WAIT4.json",self.wait_result);self.collected=True;return self.wait_result
 def complete(self):
  waited=self.wait();need(waited["exit_code"]==0 and not waited["cancelled_due_to_parent_failure"],"original three-group child complete exit0")
  actual_raw=self.read(self.root/"ACTUAL.json");actual=json.loads(actual_raw)
  need(actual["status"]=="PASS_THREE_ORIGINAL_GROUPS_SAME_SOURCE_CGROUP"and actual["exit_code"]==0 and actual["pid"]==self.pid and actual["ppid"]==self.parent_pid,"exact original child terminal identity")
  need(actual["initial_cgroup"]==actual["final_cgroup"]==self.cg and actual["outer_resource"]==self.q["outer_resource"]and actual["input"]==self.input_pin and actual["launch"]==self.launch_pin,"complete original same-cgroup invocation")
  need(actual["controller"]==self.q["controller"]and actual["callable"]==self.q["callable"]and actual["all_original_populations_retained"]is True and actual["full_original_results_written"]is True,"complete original three-group execution")
  names=[r["name"]for r in actual["phases"]]
  need(names==["full_original_adjoint1115_legacy745_executed","full_original_integer_getter4640_and3_executed","full_original_client160_480_each_and_all_negatives_executed"],"all three original population phase markers")
  stdout=self.read(self.root/"stdout.log");printed=[json.loads(line)for line in stdout.splitlines()]
  need(len(printed)==4 and [r["three_group_phase"]for r in printed[:-1]]==actual["phases"],"complete child phase stream")
  last=printed[-1];need(last["status"]==actual["status"]and self.read(last["actual"]["path"],last["actual"])==actual_raw,"complete child terminal stdout")
  need(self.read(self.root/"stderr.log")==b"","complete original successful three-group stderr")
  result_raw=self.read(actual["result"]["path"],actual["result"]);result=json.loads(result_raw)
  need(type(result)is dict and set(result)==set(THREE_RESULT_KEYS),"complete three-group returned result")
  artifacts=[]
  def check(v):
   if type(v)is dict:
    if {"path","bytes","sha256"}<=set(v):
     b=self.read(v["path"],v);artifacts.append(dict(path=v["path"],**pin(b)))
    for x in v.values():check(x)
   elif type(v)is list:
    for x in v:check(x)
  check(result)
  need(result["client_counts"]["client14"]["original_cases"]==result["client_counts"]["canonical_client14"]["original_cases"]==160 and result["client_counts"]["client14"]["original_backward_calls"]==result["client_counts"]["canonical_client14"]["original_backward_calls"]==480,"complete original two-client case counts")
  for n,b in self.fixed.items():need(self.read(self.fixed_root/n,pin(b))==b,"all35 original semantic input bytes unchanged after child")
  need(self.read(self.controller_path)==self.controller_raw and self.read(self.input_pin["path"],self.input_pin)==self.qraw,"entire child controller and input unchanged")
  self.receipt=dict(actual=dict(path=str(self.root/"ACTUAL.json"),**pin(actual_raw)),result=actual["result"],wait4=self.wait_pin,launch=self.launch_pin,input=self.input_pin,complete_result_artifacts=artifacts,same_original_cgroup=True,original180_seconds_total=True,memory_max_bytes=2147483648,memory_peak_within_original_limit=True)
  return result
 def cleanup(self):
  if not self.collected:self.wait(cancel=True)


def three_original_groups_current4483(context,semantic,after_rows,fixed,root,out,read,put,packed,mark,M,current,A,parent,getter_after,getter_before,old_adjoint,previous):
 binding=context["current_binding"];Adj=binding["Adj4483"]
 prepared=Adj.prepare_current4483(read,binding["adjoint_request"],binding["adjoint4483_bridge"])
 need(prepared["semantic_raw"]==semantic and prepared["model_raw"]==fixed["ADJOINT_MODEL.py"]
      and prepared["vm_raw"]==fixed["READ_MODEL.multi.py"],"complete actual current Adjoint source and unchanged original model/VM")
 adjoint_base=prepared["runtime_raw"];adjoint_spec=prepared["spec_raw"]
 old_adj_base=once(inverse_functions(parent,A),getter_after,getter_before)
 need(pin(old_adj_base)==old_adjoint["runtime"],"complete historical adjoint baseline")
 old_a=copy.deepcopy(A);old_a["parent_runtime"]=pin(old_adj_base)
 need(pin(enc(old_a))==ident(previous["adjoint_effective_spec"])==old_adjoint["spec"],"whole original adjoint data spec")
 need(apply_dictionary(M.parse_source(adjoint_base)["definitions"],json.loads(adjoint_spec))==current["definitions"],
      "all4483 adjoint definitions reconstruct exact current semantic runtime")
 adjoint_spec_entry=put(out/"ADJOINT_CURRENT_COMPOSED_SPEC.json",adjoint_spec)
 adjoint_relation=packed(out/"ADJOINT_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",prepared["source_relation"])
 AM=module("_joint_original_adjoint_model",fixed["ADJOINT_MODEL.py"],root/"ADJOINT_MODEL.py")
 am=AM.verify(adjoint_base,adjoint_spec,fixed["READ_MODEL.multi.py"])
 need(am["status"]==old_adjoint["status"]=="PASS_ISOLATED_COMPLEX_VIEW_ADJOINT_SOURCE_MODEL"
      and am["total_controls"]==1115 and am["legacy_complete_trace_matches"]==745,"complete original1115/745")
 e09,adjoint_proof=Adj.normalize_current4483(am,prepared)
 adjoint_negatives=Adj.negative_controls_current4483(prepared,am)
 ac=copy.deepcopy(e09);adjoint_identities=[]
 for field,new_pin,old_pin in(("runtime",prepared["reference_context"]["prior_results"]["current"]["runtime"],pin(old_adj_base)),
                            ("spec",prepared["reference_context"]["prior_results"]["current"]["spec"],pin(enc(old_a)))):
  need(ac[field]==new_pin and old_adjoint[field]==old_pin,"whole original e09-to-historical Adjoint source identities")
  adjoint_identities.append(dict(path="/"+field,before=old_pin,after=new_pin));ac[field]=old_pin
 need(ac==old_adjoint,"entire original adjoint result, including all counts/traces/numeric data")
 for n,row in am["primitives"].items():need(row["whole_utf8"].encode()==current["definitions"][n],"every current Adjoint cutpoint complete source body bound")
 adjoint_result=packed(out/"COMPLETE_ORIGINAL_ADJOINT_CURRENT_RESULT.json.zlib",dict(
  current=am,normalized_e09_current=e09,original=old_adjoint,
  e09_only_source_identities_changed=adjoint_identities,current_to_e09_complete_relation=adjoint_proof,
  all17_current_relation_negatives=adjoint_negatives["original17_controls"],all14_current4483_relation_negatives=adjoint_negatives["current14_controls"],all_current_to_e09_to_historical_fields_compared=True))
 mark("full_original_adjoint1115_legacy745_executed")
 extraction=[]
 for original,helper,proof,core_key,pin_key,indent in(
  ("component/models/HIA_GETTER_MODEL.py","GETTER_SEMANTICS.py","GETTER_SEMANTICS_PROOF.json","whole_original_semantic_core","semantic_core",True),
  ("component/models/CLIENT_MODEL.py","CLIENT_SEMANTICS.py","CLIENT_SEMANTICS_PROOF.json","whole_main_predicate_core","core",False)):
  ep=json.loads(fixed[proof]);core=ep[core_key].encode();orig=fixed[original];replay=fixed[helper]
  need(pin(orig)==ep["original"]and pin(core)==ep[pin_key]and orig.count(core)==1,"entire original semantic predicate core")
  expected=b"".join(b" "+line if line.strip()else line for line in core.splitlines(keepends=True))if indent else core
  need(replay.count(expected)==1,"every original predicate retained in callable")
  extraction.append(dict(original=pin(orig),helper=pin(replay),core=pin(core),entire_original_core=True,standalone_budget_replaced_by_original_outer180_seconds_2GiB=True))
 getter_report=json.loads(fixed["component/actual/HIA_REPORT.json"])
 old_getter=unpack(fixed["component/actual/HIA_COMPLETE_MODEL.json.zlib.b64"],getter_report["compressed"],getter_report["model"])
 Get=module("_joint_original_getter_semantics",fixed["GETTER_SEMANTICS.py"],root/"GETTER_SEMANTICS.py")
 getter=Get.verify(fixed["component/HIA_PATCH_SPEC.json"].decode(),fixed["component/FROZEN_HIA_VM.py"].decode())
 need(enc(getter)==old_getter and len(getter["states"])==4640 and len(getter["mutations"])==3,"all original4640 getter states and three mutations exactly equal")
 getter_result=packed(out/"COMPLETE_ORIGINAL_GETTER_CURRENT_RESULT.json.zlib",getter)
 current_getter_proof=binding["GetterRelation"].verify_current4483(binding["getter_binding"],fixed["component/FROZEN_HIA_VM.py"],getter)
 getter_current_relation=packed(out/"COMPLETE_CURRENT_GETTER_RELATION.json.zlib",current_getter_proof)
 del current_getter_proof
 mark("full_original_integer_getter4640_and3_executed")
 prep=json.loads(fixed["component/inputs/diagnostics160/REPORT.json"])
 selected=unpack(fixed["component/inputs/diagnostics160/SELECTED_ORIGINAL_RECORDS.json.zlib.b64"],prep["SELECTED_ORIGINAL_RECORDS.json"]["compressed"],prep["records"])
 fields=unpack(fixed["component/inputs/diagnostics160/ORIGINAL_1428_FIELDS.json.zlib.b64"],prep["ORIGINAL_1428_FIELDS.json"]["compressed"],prep["fields"])
 need(selected==binding["client"]["selected"]and fields==binding["client"]["fields"],
      "all original selected records and all1428 error fields byte-identical")
 selected_entry=put(out/"client-inputs/SELECTED_ORIGINAL_RECORDS.json",selected);put(out/"client-inputs/ORIGINAL_1428_FIELDS.json",fields)
 prior_envelope=json.loads(binding["client"]["prior_complete"])
 legacy_support={row["role"]:row["support_inputs"]for row in prior_envelope["current"]["clients"]}
 DS,old_support,legacy_spec,legacy_relations,legacy_baselines=legacy_client_inputs(context,fixed,root,legacy_support)
 support=dict(schema="r47.getw32-fp8.current-physical-model-support-index.v1",**context["counts"],limits=dict(M.LIMITS),**after_rows,actual_structure=True,actual_source=None,actual_model=None,actual_cold=None,actual_native=None)
 support_entry=put(out/"CLIENT_CURRENT_PHYSICAL_SUPPORT_INDEX.json",support)
 E=json.loads(binding["client"]["spec"]);E["parent_source_index"]=support_entry;client_relations=[];client_baselines={}
 need(set(E["clients"])==set(DS["clients"])=={"client14","canonical_client14"},"both current complete client roles")
 for role,row in E["clients"].items():
  physical=binding["groups"][role]["heptatorch/_tensor.py"]
  for method in("backward","physical_backward_metadata"):
   need(row[method]["before"]==DS["clients"][role][method]["before"],"whole original160 before-method retained")
   for endpoint in("before","after"):
    value=row[method][endpoint];need(pin(value["whole_utf8"].encode())==ident(value),"entire current client method endpoint")
  baseline=physical
  for method in reversed(("backward","physical_backward_metadata")):
   baseline=once(baseline,row[method]["after"]["whole_utf8"].encode(),row[method]["before"]["whole_utf8"].encode())
  need(pin(baseline)==ident(row["source_file"]),"complete current baseline equals the independently frozen spec factory endpoint")
  replay=baseline
  for method in("backward","physical_backward_metadata"):
   replay=once(replay,row[method]["before"]["whole_utf8"].encode(),row[method]["after"]["whole_utf8"].encode())
  need(replay==physical,"full actual current Tensor module forward/inverse")
  row["source_file"]=put(out/("client-inputs/"+role+"/_tensor.py"),baseline);client_baselines[role]=baseline
  members={}
  for name,raw in binding["groups"][role].items():
   old=context["after"][role][name];need(pin(raw)==ident(after_rows[role][name]),"actual complete current model support")
   members[name]=dict(before=dict(pin(old),whole_utf8=old.decode()),after=dict(pin(raw),whole_utf8=raw.decode()))
  client_relations.append(dict(role=role,current_model_baseline=dict(pin(baseline),whole_utf8=baseline.decode()),
   current_module=dict(pin(physical),whole_utf8=physical.decode()),all14_complete_support_before_after=members,
   both_complete_method_inverses=True,original_before_method_bytes_unchanged=True))
 Eraw=enc(E);client_spec_entry=put(out/"CLIENT_CURRENT_COMPOSED_SPEC.json",Eraw)
 client_relation=packed(out/"CLIENT_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",dict(
  original_spec=dict(pin(fixed["component/PATCH_SPEC.json"]),whole_utf8=fixed["component/PATCH_SPEC.json"].decode()),
  independently_frozen_current_spec=dict(pin(binding["client"]["spec"]),whole_utf8=binding["client"]["spec"].decode()),
  actual_current_spec=dict(pin(Eraw),whole_utf8=Eraw.decode()),
  complete_two_current_client_relations=client_relations,complete_two_legacy_e09_relations=legacy_relations,
  current_all28_physical_support=support_entry,original_reference_records=pin(selected),original1428_fields=pin(fields),
  current_model=pin(binding["client"]["model"]),current_warning_fixture=pin(binding["client"]["warning_fixture"]),
  entire_original_population_retained=True))
 Client=module("_joint_current_client_semantics",binding["client"]["model"],binding["client_rows"]["model"]["path"])
 Warning=module("_joint_current_warning_fixture",binding["client"]["warning_fixture"],binding["client_rows"]["warning_fixture"]["path"])
 Client.WARNING_ADAPTER=Warning
 client_raw,client_counts,client_changes=Client.verify(Eraw.decode(),fields.decode(),selected_entry,out/"client-diagnostics-model")
 crpt=json.loads(fixed["component/actual/CLIENT_REPORT.json"])
 prior_client_raw=unpack(fixed["component/actual/CLIENT_MODEL_COMPLETE.json.zlib.b64"],crpt["compressed"],crpt["complete_model"])
 need(client_counts==crpt["counts"],"all original160/480/1428/216 and every original negative/malformed/mutation count")
 CurrentClientRelation=module("_joint_current8_to_prior47_complete_client_relation",binding["client"]["result_relation"],binding["client_rows"]["result_relation"]["path"])
 ClientRelation=module("_joint_prior47_to_e09_complete_client_relation",binding["client"]["prior_result_relation"],binding["client_rows"]["prior_result_relation"]["path"])
 legacy_groups={g:context["after"][g]for g in("client14","canonical_client14")}
 current_groups={g:binding["groups"][g]for g in("client14","canonical_client14")}
 prior47_raw,current8_proof=CurrentClientRelation.verify(
  client_raw,binding["client"]["expected_current"],binding["client"]["prior47_expected_current"],binding["prior47_groups"],current_groups,
  binding["client"]["prior47_spec"],binding["client"]["spec"],binding["client"]["current_source_relation"])
 normalized,prior47_prefix_proof=ClientRelation.verify(
  prior47_raw,binding["client"]["prior47_expected_current"],binding["client"]["prior_complete"],legacy_groups,binding["prior47_groups"])
 client_prefix_proof=dict(schema="r54.c8fd.complete-current-client-to-prior47-to-e09-relation.v1",
  current8_support_relation=current8_proof,prior47_complete_warning_prefix_relation=prior47_prefix_proof,
  every_original_observation_error_warning_lease_trace_mutation_compared=True)
 need(enc(normalized)==enc(prior_envelope["current"]),"entire current original-population result normalizes to complete e09 current")
 clients=json.loads(client_raw);prior_clients=json.loads(prior_client_raw);cc=copy.deepcopy(normalized);support_changes=[]
 need(len(cc["clients"])==len(prior_clients["clients"])==2,"both original client populations")
 for now,old in zip(cc["clients"],prior_clients["clients"]):
  role=now["role"];need(role==old["role"]and role in("client14","canonical_client14"),"original client role order")
  need(set(now["support_inputs"])==set(old["support_inputs"])==set(after_rows[role]),"all14 support members")
  for n in now["support_inputs"]:
   a=now["support_inputs"][n];b=old["support_inputs"][n]
   need(a==pin(context["after"][role][n])and b==ident(old_support[role][n]),"exact e09 and historical full support body identities")
   if a!=b:
    need(n=="heptatorch/_tensor.py","only exact e09 Tensor module support differs from the historical model")
    support_changes.append(dict(role=role,name=n,before=b,after=a,whole_file_inverse=next(x for x in legacy_relations if x["role"]==role)))
    now["support_inputs"][n]=b
  need(prior_envelope["current_module_changes"][role]==dict(before=pin(legacy_baselines[role]),after=pin(context["after"][role]["heptatorch/_tensor.py"]),whole_inverse=True),
       "both complete original e09 generated client outputs match the whole historical source reconstruction")
  need(client_changes[role]==dict(before=pin(client_baselines[role]),after=pin(binding["groups"][role]["heptatorch/_tensor.py"]),whole_inverse=True),
       "both complete fresh current generated client outputs equal actual physical files")
 need(enc(cc)==prior_client_raw,"entire original diagnostic result unchanged after exact current/e09/full support and prefix relations")
 client_result=packed(out/"COMPLETE_ORIGINAL_CLIENT_CURRENT_RESULT.json.zlib",dict(
  current=clients,normalized_e09_current=normalized,original=prior_clients,counts=client_counts,
  current_module_changes=client_changes,complete_current_prefix_and_support_relation=client_prefix_proof,
  complete_e09_to_historical_support_identity_changes=support_changes,
  all_original_trace_error_warning_negative_mutation_records_equal=True,
  every_additional_warning_prefix_frame_and_temporary_lease_retained=True))
 mark("full_original_client160_480_each_and_all_negatives_executed")
 return dict(adjoint_spec_entry=adjoint_spec_entry,adjoint_relation=adjoint_relation,adjoint_result=adjoint_result,
  extraction=extraction,getter_result=getter_result,client_result=client_result,client_relation=client_relation,
  client_spec_entry=client_spec_entry,client_counts=client_counts,support_entry=support_entry,z_current_getter_relation=getter_current_relation)


def _verify_current4483(context,semantic,after_rows,fixed,root,out,read,put,packed,mark,tasks,before_models):
 out=Path(out);out.mkdir(parents=True,exist_ok=False)
 current_semantic=semantic;semantic=context["fp8"]["source82"][RP]
 M=context["M"];physical=context["physical_parsed"];parent=context["parent"][ "source82"][RP]
 current=M.parse_source(semantic);parent_parsed=context["getw"]["donor_parsed"]
 need(semantic==context["fp8"]["source82"][RP]and len(current["definitions"])==4460,"complete exact32 projected current endpoint")
 need(set(physical["definitions"])==set(current["definitions"]),"same physical/model function set")
 for n,b in physical["definitions"].items():
  if n not in context["getter_names"]:need(b==current["definitions"][n]and physical["calls"][n]==current["calls"][n],"all4428 ordinary bodies and calls remain physical")
 F=context["S"];frows={r["name"]:r for r in F["functions"]};fresh=F["new_functions"][0]
 need(len(frows)==10 and len(F["new_functions"])==1 and set(frows)==context["ordinary_feature_names"]and set(context["root_names"])=={"cast_public_to_copy_r48_v1","normalization_cast_complex_export_r47_v1","normalization_cast_backward_r46_v1","to_tensor"}and context["root_component"]["combined_functions"]==10,"original FP8 seven with public whole-body composition and exactly three added root rows")
 parent_report=json.loads(fixed["PARENT_REPORT.json"]);me=parent_report["model_proof"]
 original_models=unpack(fixed["PARENT_MODELS.json.zlib.b64"],me["file"],me["decoded"]);previous=json.loads(original_models)
 del original_models,parent_report,me
 old_owner=previous["owner"];old_adjoint=previous["adjoint"]
 O=json.loads(fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"]);A=json.loads(fixed["MODEL_ADJOINT_EFFECTIVE_SPEC.original.json"]);dead=json.loads(fixed["DEAD_BLOCK_SPEC.json"])
 leaf=dead["function"];need(leaf=="native_complex_named_leaf_valid_r47_v1"and O["new_helpers"][leaf]["text"]==dead["before"]["whole_utf8"],"exact prior unreachable-block correction")
 O["new_helpers"][leaf].update(text=dead["after"]["whole_utf8"],**pin(dead["after"]["whole_utf8"].encode()))
 need(pin(enc(O))==ident(previous["owner_effective_spec"]),"complete original effective Owner spec")
 need(len(O["functions"])==9 and len(O["new_helpers"])==3 and not(set(O["functions"])&set(frows))and fresh["name"]not in O["new_helpers"],"disjoint original nine/current ten and original three/one helpers")
 HS=json.loads(fixed["component/HIA_PATCH_SPEC.json"]);getter_before=HS["before"]["whole_utf8"].encode();getter_after=HS["after"]["whole_utf8"].encode()
 need(current["definitions"][TARGET]==parent_parsed["definitions"][TARGET]==getter_after,"complete actual integer getter identity")
 owner_base=inverse_functions(parent,O,True);base_parsed=M.parse_source(owner_base)
 need(len(base_parsed["definitions"])==4456,"complete original Owner baseline population")
 old_base=once(owner_base,getter_after,getter_before)
 old_base_pin=pin(old_base)
 need(old_base_pin==ident(O["parent_runtime"])==old_owner["runtime"],"whole historical baseline differs only by the already modeled getter")
 del old_base
 combined=copy.deepcopy(O);combined["parent_runtime"]=pin(owner_base)
 for n,row in frows.items():
  combined["functions"][n]=dict(before=dict(text=row["whole_before"],**row["before"]),after=dict(text=row["whole_after"],**row["after"]),exact_edits=copy.deepcopy(row["edits"]))
 combined["new_helpers"][fresh["name"]]=dict(text=fresh["whole_after"],**fresh["after"])
 combined_raw=enc(combined)
 produced=apply_dictionary(base_parsed["definitions"],combined)
 need(produced==current["definitions"]and len(produced)==4460,"every current projected definition equals complete original-baseline composition")
 need(inverse_functions(semantic,combined,True)==owner_base,"whole current semantic runtime inverses exactly to the 4456 baseline")
 del base_parsed,produced
 abi=[]
 for r in F["new_functions"]:
  owner=r["owner"];path=context["owner_paths"][owner];unit=M.parse_source(context["after"]["source82"][path],unit=True)
  need(unit["definitions"][r["name"]]==current["definitions"][r["name"]]==r["whole_after"].encode()and r["name"]in unit["exports"],"physical helper owner and exact export")
  need(unit["signatures"][r["name"]]==physical["signatures"][r["name"]],"physical helper ABI")
  abi.append(dict(name=r["name"],owner=owner,source_path=path,body=pin(current["definitions"][r["name"]]),signature=context["G"].plain(physical["signatures"][r["name"]])))
 del unit
 owner_spec_entry=put(out/"OWNER_CURRENT_COMPOSED_SPEC.json",combined_raw)
 owner_relation=packed(out/"OWNER_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",dict(schema="r47.getw32-fp8.complete-owner-source-spec-relation.v1",historical_owner_spec=dict(pin(fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"]),whole_utf8=fixed["MODEL_OWNER_EFFECTIVE_SPEC.original.json"].decode()),effective_original_spec=dict(pin(enc(O)),whole_utf8=enc(O).decode()),current_spec=dict(pin(combined_raw),whole_utf8=combined_raw.decode()),baseline=dict(pin(owner_base),whole_utf8=owner_base.decode()),complete_current_semantic_runtime=dict(pin(semantic),whole_utf8=semantic.decode()),all4456_baseline_definitions=True,all4460_new_definitions_equal_current=True,all19_old_function_inverses=True,original9_rows_unchanged=True,original7_FP8_rows_composed_with_exact_root4=True,root_component=context["root_component"],new4_helper_definitions=True,physical_FP8_helper_ABI_and_owner=abi,original_verifier=pin(fixed["OWNER_MODEL.py"]),getter32_projection_is_complete_body_only=True))
 binding=bind_current4483(context,current_semantic,after_rows,fixed,root,out,read,put,packed,M,owner_base,combined_raw,current)
 current_owner_source_relation=packed(out/"CURRENT_OWNER4483_COMPLETE_SOURCE_SPEC_RELATION.json.zlib",binding["owner_source_relation"])
 del binding["owner_source_relation"]
 current_context=dict(context);current_context["current_binding"]=binding
 before_models()
 expected=binding["manifest"]["physical_expected"]
 need(all(context["counts"][key]==expected[key]for key in("functions","blocks","instructions","external_calls","unit_count")),"actual current physical gate count authority")
 current_context["counts"]=dict(context["counts"]);graph_context=dict(current_context);graph_context["after"]=binding["groups"]
 graph_task=GraphTaskCurrent4483(graph_context,after_rows,fixed,root,out,read,put,packed,mark);tasks.append(graph_task)
 mark("original_graph40and4_child_started_same180s2GiB_cgroup")
 three_task=ThreeGroupTaskCurrent4483(lambda child_mark:three_original_groups_current4483(current_context,current_semantic,after_rows,fixed,root,out,read,put,packed,child_mark,M,binding["current"],A,parent,getter_after,getter_before,old_adjoint,previous),current_context,current_semantic,after_rows,fixed,root,out,read,put,mark);tasks.append(three_task)
 OM=module("_joint_original_owner_model",fixed["OWNER_MODEL.py"],root/"OWNER_MODEL.py")
 mark("full_original_owner_callable_start")
 current_om=OM.verify(owner_base,binding["union_raw"],fixed["SOURCE_MODEL.original.py"],fixed["ACTUAL_CASE991_SNAPSHOT.json"],fixed["ACTUAL_CASE991_WIRE.json"],fixed["ACTUAL_NAMED_CASES.json"])
 mark("full_original_owner_callable_return")
 owner_raw=packed(out/"COMPLETE_ORIGINAL_OWNER_CURRENT_RESULT.json.zlib",current_om)
 prior47_om,current134_proof=binding["Owner4483Relation"].verify_current4483(
  current_om,binding["current_owner_reference"]["current"],binding["owner_reference"]["current"],binding["current_owner_reference"]["difference"],
  binding["current_owner_reference"]["union"],binding["prior47_union_raw"],binding["prior47_current"]["definitions"],
  binding["reference147_current"]["definitions"],binding["owner_bridge"],binding["owner4483_bridge"])
 e09_om,prior70_proof=binding["OwnerRelation"].verify(
  prior47_om,binding["owner_reference"]["current"],binding["owner_reference"]["old"],binding["owner_reference"]["difference"],
  binding["prior47_union_raw"],binding["old_spec_raw"],current["definitions"],binding["prior47_current"]["definitions"])
 current_owner_proof=dict(schema="heptatorch.current4483.complete-original-owner-prior147-prior134-prior130-prior70-e09-relation.v1",
  current4483_to_prior70=current134_proof,prior70_to_e09=prior70_proof,
  all_complete_source_step_call_memory_error_lifetime_fields_compared=True)
 om,restored_integer_keys=restore_original_owner_integer_keys(e09_om,binding["owner_reference"]["old"])
 current_owner_proof["exact_original_integer_key_restoration"]=restored_integer_keys
 current_owner_relation=packed(out/"CURRENT_OWNER4483_TO_E09_COMPLETE_RELATION.json.zlib",current_owner_proof)
 current_owner_spec_entry=put(out/"CURRENT_OWNER4483_COMPOSED_SPEC.json",binding["union_raw"])
 need(om["status"]==old_owner["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT","all original Owner predicates on current exact HIA")
 mark("full_original_owner_population_executed")
 comparable=copy.deepcopy(om);identity_changes=[];body_changes=[];counter_changes=[];serialization=[]
 for field,current_pin,historical_pin in(("runtime",pin(owner_base),old_base_pin),("spec",pin(combined_raw),pin(enc(O)))):
  need(comparable[field]==current_pin and old_owner[field]==historical_pin,"all complete Owner source identities")
  identity_changes.append(dict(path="/"+field,before=historical_pin,after=current_pin));comparable[field]=historical_pin
 expected_inverse={n:dict(before=ident(r["before"]),after=ident(r["after"]),whole_inverse=True)for n,r in combined["functions"].items()}
 need(comparable["full_function_inverses"]==expected_inverse and {n:expected_inverse[n]for n in O["functions"]}==old_owner["full_function_inverses"],"entire19 inverse records include unchanged original nine")
 for n in frows:
  body_changes.append(dict(path="/full_function_inverses/"+n,before=None,after=comparable["full_function_inverses"].pop(n),covered_by_complete_source_spec_relation=True))
 need(comparable["new_helpers"]=={n:ident(r)for n,r in combined["new_helpers"].items()},"entire4 new-helper identity table")
 helper_identity=comparable["new_helpers"].pop(fresh["name"]);need(comparable["new_helpers"]==old_owner["new_helpers"],"all three original helpers unchanged")
 body_changes.append(dict(path="/new_helpers/"+fresh["name"],before=None,after=helper_identity,physical_owner_ABI=abi[0]))
 need(set(comparable["complete_real_helpers"])==set(old_owner["complete_real_helpers"]),"original Owner population has identical complete called-function set")
 for n,row in comparable["complete_real_helpers"].items():
  need(row["whole_utf8"].encode()==current["definitions"][n]and ident(row)==pin(current["definitions"][n]),"every actually executed current helper body")
  oldrow=old_owner["complete_real_helpers"][n]
  if row!=oldrow:
   need(n in frows and oldrow["whole_utf8"]==frows[n]["whole_before"]and row["whole_utf8"]==frows[n]["whole_after"],"only the ten explicitly composed feature helper body changes in old population")
   body_changes.append(dict(path="/complete_real_helpers/"+n,before=oldrow,after=copy.deepcopy(row),complete_current_feature_function_inverse=True))
   comparable["complete_real_helpers"][n]=copy.deepcopy(oldrow)
 need(fresh["name"]not in om["complete_real_helpers"],"original complex Owner population does not shortcut through new FP8 helper")
 need(len(comparable["lifecycles"])==len(old_owner["lifecycles"])==2,"both original release orders")
 for order in range(2):
  need(len(comparable["lifecycles"][order]["events"])==len(old_owner["lifecycles"][order]["events"])==2,"both original release events")
  for event in range(2):
   row=comparable["lifecycles"][order]["events"][event]["descriptors84"];prior=old_owner["lifecycles"][order]["events"][event]["descriptors84"]
   need(set(row)=={3,4}and all(type(k)is int for k in row)and set(prior)=={"3","4"},"only original integer JSON keys")
   need(all(type(row[n])is list and len(row[n])==84 and row[n]==prior[str(n)]for n in(3,4)),"all168 original descriptor words identical")
   comparable["lifecycles"][order]["events"][event]["descriptors84"]={str(n):row[n]for n in(3,4)}
   serialization.append(dict(path="/lifecycles/"+str(order)+"/events/"+str(event)+"/descriptors84",all168_original_values_identical=True))
 def counters(now,old,path):
  need(type(now)is type(old),"strict result type "+path)
  if type(now)is dict:
   need(set(now)==set(old),"complete result keys "+path)
   if "calls"in now:need(now["calls"]==old["calls"],"complete original dynamic call counts "+path)
   if "steps"in now and now["steps"]!=old["steps"]:
    need("calls"in now and type(now["steps"])is int and type(old["steps"])is int,"exact counter-bearing result")
    added=now["calls"].get(ADMIT,0)
    need(added>0 and now["steps"]-old["steps"]==added,"one complete additional prior block per original successful complex admission")
    counter_changes.append(dict(path=path+"/steps",before=old["steps"],after=now["steps"],delta=added,complete_unchanged_calls=copy.deepcopy(now["calls"]),complete_changed_function=dict(name=ADMIT,before=frows[ADMIT]["before"],after=frows[ADMIT]["after"]),reason="Original complex7/8 successful admission now branches to the existing pure true-return prior block. Each accounted admission adds exactly one original-VM block step; all dynamic call counts and every other result/state field remain identical.",no_steps_or_calls_discarded=True))
    now["steps"]=old["steps"]
   for k in now:counters(now[k],old[k],path+"/"+str(k))
  elif type(now)is list:
   need(len(now)==len(old),"complete result list "+path)
   for i,(a,b)in enumerate(zip(now,old)):counters(a,b,path+"/"+str(i))
  else:need(now==old,"complete original result value "+path)
 counters(comparable,old_owner,"")
 need(comparable==old_owner,"entire original Owner result after exact source and individually accounted counter relations")
 owner_comparison=packed(out/"OWNER_COMPLETE_HISTORICAL_COMPARISON.json.zlib",dict(original_model=old_owner,current_model=om,source_identity_changes=identity_changes,exact_composed_feature_body_metadata=body_changes,original19_source_relation=owner_relation,exact_integer_key_serialization=serialization,individually_accounted_counter_changes=counter_changes,all_original_dynamic_call_counts_identical=True,all_original_return_error_memory_and_lifetime_fields_identical=True,full_original_population_and_verifier_retained=True))
 three_result=three_task.complete()
 adjoint_spec_entry=three_result["adjoint_spec_entry"]
 adjoint_relation=three_result["adjoint_relation"]
 adjoint_result=three_result["adjoint_result"]
 extraction=three_result["extraction"]
 getter_result=three_result["getter_result"]
 getter_current_relation=three_result["z_current_getter_relation"]
 client_result=three_result["client_result"]
 client_relation=three_result["client_relation"]
 client_spec_entry=three_result["client_spec_entry"]
 client_counts=three_result["client_counts"]
 support_entry=three_result["support_entry"]
 mark("all_three_original_groups_complete_and_every_result_reverified")
 graph_report_raw,graph_report,gp,graph_relation=graph_task.complete(support_entry);graph_root=graph_task.root
 mark("full_original_graph40_and4_executed")
 need(set(context["root_names"])<=set(binding["union"]["functions"]),"all four historical root functions remain explicitly composed in the current union")
 asset_readback=[]
 for path,row in sorted(binding["asset_rows"].items()):
  raw=read(path,row);asset_readback.append(dict(path=path,**pin(raw)))
 need(read(binding["controls"]["manifest"]["path"],binding["controls"]["manifest"])==binding["manifest_raw"],
      "entire current asset manifest unchanged after every model")
 current_input_readback=put(out/"CURRENT_COMPLETE_ASSET_READBACK.json",dict(
  schema="r47.current47.complete-model-input-readback.v1",all_complete_current_assets_unchanged=True,
  manifest=binding["controls"]["manifest"],assets=asset_readback,complete_current_control_binding=binding["controls"]))
 root_relations={n:dict(before=pin(current["definitions"][n]),after=pin(binding["current"]["definitions"][n]),
                       complete_current_union_row=True)for n in sorted(context["root_names"])}
 final=dict(schema="heptatorch.current4483.five-complete-original-populations.v1",
  status="PASS_ALL_FIVE_CURRENT_SOURCE_ORIGINAL_POPULATIONS",
  physical_runtime=pin(binding["groups"]["source82"][RP]),exact35_projected_runtime=pin(current_semantic),
  current_function_count=4483,original_Owner_baseline_function_count=4456,
  original_owner_verifier=pin(fixed["OWNER_MODEL.py"]),original_adjoint_verifier=pin(fixed["ADJOINT_MODEL.py"]),
  original_getter_verifier=pin(fixed["GETTER_SEMANTICS.py"]),original_client_verifier=pin(fixed["CLIENT_SEMANTICS.py"]),
  original_graph_verifier=pin(fixed["GRAPH_MODEL.original.py"]),
  current_client_verifier=pin(binding["client"]["model"]),current_client_warning_fixture=pin(binding["client"]["warning_fixture"]),
  current_client_result_relation=pin(binding["client"]["result_relation"]),
  current_asset_manifest=pin(binding["manifest_raw"]),current_input_readback=current_input_readback,
  owner=dict(result=owner_raw,comparison=owner_comparison,source_spec_relation=current_owner_source_relation,effective_spec=current_owner_spec_entry,
             current_to_e09_relation=current_owner_relation,prior_e09_source_spec_relation=owner_relation,prior_e09_effective_spec=owner_spec_entry),
  adjoint=dict(result=adjoint_result,source_spec_relation=adjoint_relation,effective_spec=adjoint_spec_entry,total_controls=1115,legacy_complete_trace_matches=745),
  integer_getter=dict(result=getter_result,total_states=4640,mutations=3,actual_function=pin(binding["current"]["definitions"][TARGET]),synthetic_external_contracts_preserved=True,current_relation=getter_current_relation,current_states=4640,current_mutations=3,current_contract_controller=CURRENT4483_INPUT_PINS["getter_controller"],current_derived_verifier=pin(binding["getter_binding"]["model"]),current_helper_bounded_contract_explicit=True,current_copy54_bounded_states=2640,current_copy54_guard_rejections=15,current_checked_intrinsic_rejections=5,whole_getter_readonly_claimed=False),
  client_diagnostics=dict(result=client_result,source_spec_relation=client_relation,effective_spec=client_spec_entry,counts=client_counts),
  graph_lifecycle=dict(report=dict(path=str(graph_root/"result/REPORT.json"),**pin(graph_report_raw)),proof=gp,source_relation=graph_relation,comparisons=40,mutants=4,child=graph_task.receipt),
  complete_original_semantic_core_extraction=extraction,three_group_execution=three_task.receipt,
  all_original_populations_retained=True,all_original_population_results_compared=True,
  all_verifier_callables_original=False,original_owner_adjoint_getter_graph_callables_unchanged=True,
  legacy_e09_ordinary_body_and_source_relations_rechecked=True,
  all_current110_physical_bytes_bound=True,all4483_current_semantic_definitions_reconstructed=True,
  current_physical_and_model_endpoints_bound=True,current_root_function_source_relations=root_relations,
  owner_function_rows=157,owner_helper_rows=27,root_component=context["root_component"],
  root_component_scope="Historical e09, prior47 and complete original130/132/134/147 relations retained; current157+27 reconstructs all4483 semantic definitions with the explicit35 physical source projection.",
  complete_physical_SOURCE_gate_required=True,compiler_executed=False,native_executed=False,prior_qualification_transferred=False)
 return final


def verify_current4483(context,semantic,after_rows,fixed,root,out,read,put,packed,mark,before_models):
 need(callable(before_models),"one explicit actual physical gate authorization callback")
 tasks=[]
 try:return _verify_current4483(context,semantic,after_rows,fixed,root,out,read,put,packed,mark,tasks,before_models)
 finally:
  cleanup_errors=[]
  for task in tasks:
   try:task.cleanup()
   except BaseException as e:cleanup_errors.append(e)
  if cleanup_errors:raise cleanup_errors[0]
