"""Conservative additional pure-source exclusion engine. Original guard remains unchanged."""
import hashlib,itertools,json,re,sys,types
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok,m):
 if not ok:raise ValueError("current audit source: "+m)
class Opaque:
 def __init__(self,kind,label):self.kind,self.label=kind,label
 def __repr__(self):return self.kind+":"+self.label
def semantic_exclusion(a,G,L,root,dtype,known,safe=None,return_zero=True):
 safe={}if safe is None else safe
 state=Opaque("buffer","original-owner");node=Opaque("word","original-node");pointer=("descriptor",0)
 readonly={};evidence=[];returns=[];steps=0;serial=0
 def unknown(kind,label):
  nonlocal serial
  serial+=1;return Opaque(kind,label+"-"+str(serial))
 def boolean(v):return type(v)is bool or isinstance(v,Opaque)and v.kind=="bool"
 def invoke(name,args):
  if name=="dptr":need(args==(state,node),"complete selected descriptor arguments");return pointer
  if name=="getw":
   need(args[0]is state,"same complete original owner")
   at=args[1];offset=at[1]if type(at)is tuple and at[0]=="descriptor"else None
   return dtype if offset==576 else unknown("word","arbitrary-field-"+repr(at))
  if name=="ua_family":
   need(args==(state,),"complete original family query");need("ua_family" in safe,"proved exact original family");return 0
  if name in safe:
   need(args==(state,node),"full proved original-domain same-node arguments")
   evidence.append(dict(domain_readonly_callee=name,certificate_sha256=sha(json.dumps(safe[name],sort_keys=True).encode()),argument_tuple=repr(args),all_effects_readonly=True))
   return unknown("word",name+"-domain-return")
  if name in known:
   need(args[:2]==(state,node)and (len(args)==2 or len(args)==3 and args[2]==0),"proved full predicate arguments")
   return known[name]
  if name=="ranknmmad3128_dtype":
   need(args==(dtype,),"same actual dtype");v=G.GuardVM(a,inline={name});result=v.run(name,args)
   evidence.append(dict(exact_scalar_callee=name,evidence=v.evidence()));return result
  if name not in readonly:
   try:readonly[name]=L.readonly_closure(a,name,G)
   except BaseException as error:raise ValueError("full pure callee closure "+repr((root,name,args))+" : "+str(error))from error
  _,entry,blocks=G.parse(a[name]);params=blocks[entry][0]
  need(len(params)==len(args),"complete pure callee arity")
  evidence.append(dict(pure_callee=name,argument_tuple=repr(args),return_range="arbitrary unsigned 64-bit value",all_effects_readonly=True))
  return unknown("word",name+"-return")
 name,entry,blocks=G.parse(a[root]);need(name==root,"whole actual declaration")
 parameters=blocks[entry][0];arguments=(state,node)
 if len(parameters)==3:
  need(root in("scanad3845_gradient","strided60015_gradient_valid","retainedlayout_gradient_valid"),"explicit original zero-scratch source root");arguments=(state,node,0)
 pending=[(entry,arguments,[])];forks=0
 while pending:
  label,incoming,path=pending.pop();params,lines=blocks[label];need(len(params)==len(incoming),"full block arity")
  values=dict(zip(params,incoming));path=path+[label]
  for pos,line in enumerate(lines):
   steps+=1;need(steps<=4096,"unchanged original total step limit")
   ret=re.fullmatch(r"  ret\(([A-Za-z_][A-Za-z_0-9]*)\)\n",line)
   if ret:
    need(pos==len(lines)-1,"terminal return");value=values[ret[1]]
    if return_zero:need(type(value)is int and value==0,"every source path returns exact zero: "+repr((root,dtype,path,value)))
    else:need(type(value)is int and 0<=value<=G.U64_MAX or isinstance(value,Opaque)and value.kind=="word","unsigned actual normal return")
    returns.append(dict(path=path,return_value=value if type(value)is int else repr(value)));break
   edge=G.EDGE.fullmatch(line)
   if edge:
    need(pos==len(lines)-1,"terminal complete edge")
    choices=[(edge[1],edge[2])]if edge[1]else None
    if choices is None:
     condition=values[edge[3]];need(boolean(condition),"sound Boolean branch")
     choices=[(edge[4],edge[5])]if condition is True else[(edge[6],edge[7])]if condition is False else[(edge[4],edge[5]),(edge[6],edge[7])]
     forks+=len(choices)-1
    for target,spelling in choices:
     xs=tuple(values[x]for x in spelling.split(",")if x);pending.append((target,xs,path))
    break
   m=G.ASSIGN.fullmatch(line);need(m is not None,"every actual instruction parsed")
   target,kind,op=m[1],m[2],m[3];args=tuple(values[x]for x in m[4].split(",")if x);extra=json.loads(m[5])if m[5]else{}
   if op=="const":need(set(extra)=={"value"}and type(extra["value"])is int,"literal integer");value=extra["value"]
   elif op=="call":need(set(extra)=={"function"},"one static callee");value=invoke(extra["function"],args)
   elif op=="int.add.wrap":
    if type(args[0])is tuple and args[0][0]=="descriptor"and type(args[1])is int:value=("descriptor",(args[0][1]+args[1])&G.U64_MAX)
    elif all(type(x)is int for x in args):value=sum(args)&G.U64_MAX
    else:raise ValueError("unresolved address arithmetic "+repr(args))
   elif op.startswith("compare."):
    need(len(args)==2 and not extra,"complete pure comparison")
    if all(type(x)is int for x in args):value=G.compare(op[8:],*args)
    else:value=unknown("bool","comparison")
   elif op in("bool.and","bool.or"):
    need(len(args)==2 and all(boolean(x)for x in args),"Boolean operands")
    if op=="bool.and":value=False if any(x is False for x in args)else True if all(x is True for x in args)else unknown("bool","conjunction")
    else:value=True if any(x is True for x in args)else False if all(x is False for x in args)else unknown("bool","disjunction")
   elif op=="bool.not":
    need(len(args)==1 and boolean(args[0]),"Boolean negation");value=not args[0]if type(args[0])is bool else unknown("bool","negation")
   elif op in("bit.or","bit.and"):
    need(len(args)==2 and all(type(x)is int or isinstance(x,Opaque)and x.kind=="word"for x in args),"unsigned word bitwise operands")
    value=(args[0]|args[1]if op=="bit.or"else args[0]&args[1])if all(type(x)is int for x in args)else unknown("word","bitwise")
   elif op=="select":
    need(len(args)==3 and boolean(args[0]),"pure selection")
    value=(args[1]if args[0]else args[2])if type(args[0])is bool else args[1]if type(args[1])is int and args[1]==args[2]else unknown(kind if kind=="bool"else"word","selection")
   elif op in("int.shl.checked","int.shr.checked"):
    need(len(args)==2 and type(args[1])is int and 0<=args[1]<64,"defined concrete shift amount")
    value=((args[0]<<args[1])&G.U64_MAX if op=="int.shl.checked"else args[0]>>args[1])if type(args[0])is int else unknown("word","shift")
   else:raise ValueError("unadmitted actual opcode "+op)
   values[target]=value
  else:raise ValueError("missing complete terminator")
 need(returns,"every actual source path terminated")
 return dict(root=root,actual_body_sha256=sha(a[root]),dtype=dtype,steps=steps,unknown_branches_fully_forked=forks,complete_return_paths=returns,complete_readonly_callee_closures=readonly,callee_evidence=evidence,other_owner_words_arbitrary=True,all_terminating_paths_return_zero=return_zero,actual_memory_traps_and_native_numeric_predicates_still_required=True)
def selector_range(a,G,L):
 name="scanad3845_selected";closure=L.readonly_closure(a,name,G);_,entry,blocks=G.parse(a[name]);returns=[]
 for label,(params,lines)in blocks.items():
  ret=re.fullmatch(r"  ret\(([A-Za-z_][A-Za-z_0-9]*)\)\n",lines[-1])
  if not ret:continue
  definitions={m[1]:m for line in lines[:-1]if(m:=G.ASSIGN.fullmatch(line))}
  m=definitions[ret[1]]
  if m[3]=="const":need(json.loads(m[5])["value"]in(0,1),"literal selector result")
  else:
   need(m[3]=="select","only Boolean selector result");arguments=m[4].split(",");need(len(arguments)==3,"selector arity")
   for arg in arguments[1:]:
    d=definitions[arg];need(d[3]=="const"and json.loads(d[5])["value"]in(0,1),"complete selector result endpoints")
  returns.append(dict(block=label,return_definition=m[0]))
 need(len(returns)==2,"all selector returns covered")
 return dict(actual_sha256=sha(a[name]),complete_readonly_closure=closure,return_values=[0,1],all_returns=returns)
def prove(a,h,G,contents):
 C=sys.modules["_heptatorch_original_command_v1_original_routes"];L=sys.modules["_heptatorch_original_command_v1_lemmas"]
 graph=sys.modules["_heptatorch_original_command_v1_graph_delta"].prove(a,h,G,C,L)
 D=sys.modules["_heptatorch_original_descriptor_original_rank_v1"];descriptor=D.prove(a,G,L)
 safe={"ua2019_rankn_descriptor_valid":descriptor,"ua_family":descriptor["original_family_evidence"]};contracts=[]
 for name in("tosgd_previous_descriptor_valid","strided60015_previous_rankn_descriptor_valid","rankn_clone_ad_previous_rankn_descriptor_valid","cloneoverlap_previous_rankn_descriptor_valid","typedclone2711_previous_rankn_descriptor_valid","typedview2765_previous_rankn_descriptor_valid","owned_rankn_adam_previous_rankn_descriptor_valid","scanad3845_previous_descriptor_valid"):
  rows=[semantic_exclusion(a,G,L,name,dtype,{},safe,return_zero=False)for dtype in(1,2,3)]
  contract=dict(function=name,whole_actual_original_domain_readonly=True,rows=rows);contracts.append(contract);safe[name]=contract
 roots=("scanad3845_basic","scanad3845_plain_body","scanad3845_plain","scanad3845_leaf_body","scanad3845_leaf_strict","scanad3845_view_state","scanad3845_leaf","scanad3845_node_local","scanad3845_chain","scanad3845_gradient","strided60015_header","rankn_clone_ad_previous_strided60015_leaf_structure","rankn_clone_ad_leaf_structure_without_view_bound","strided60015_leaf_structure","strided60015_leaf_valid","retainedlayout_leaf_valid","strided60015_gradient_valid","retainedlayout_gradient_valid","strided60015_view_valid","stridedchain2409_root_view_valid","stridedchain2409_previous_node_valid","stridedchain2409_chain_depth","stridedlayout60021_previous_node_valid","stridedlayout60021_chain_depth","stridedretain60025_previous_node_valid","stridedretain60025_readonly_root_structure","stridedretain60025_readonly_root_valid","stridedretain60025_readonly_chain_depth","stridedretain60025_readonly_view_valid","retainedlayout_previous_strided60015_node_valid","strided60015_node_valid")
 exclusions=[];known={}
 for root in roots:
  rows=[semantic_exclusion(a,G,L,root,dtype,known,safe)for dtype in(1,2,3)]
  exclusions.append(dict(function=root,rows=rows));known[root]=0;print(json.dumps(dict(complete_nonfloating_predicate=root,dtypes=[1,2,3])),flush=True)
 need(graph["status"]=="PASS_CURRENT_NON_F64_GRAPH_LEAF_POSTCONDITIONS"and all(name in graph["contracts"]for name in("f64history_private_geometry_v1","f64linear_graph_leaf_v1","f64binaryad_node_valid","f64ad_node_valid")),"entire current non-F64 graph contracts")
 for name in graph["contracts"]:known[name]=0
 state=G.Symbol("arbitrary-original-state");node=G.Symbol("arbitrary-original-node",minimum=1,maximum=65535)
 def geometry(args):need(args==(state,node),"same original non-F64 node");return 0
 vm=G.GuardVM(a,inline={"f64history_audit_v1"},delegates={"f64history_private_geometry_v1":geometry})
 need(vm.run("f64history_audit_v1",(state,node))==0,"entire actual history audit is zero")
 selected=selector_range(a,G,L)
 before=contents["predicates.py"];need(sha(before)=="8eda97beb3b040f697bf4e924141d454f44c97e403aeb3ef4aa73069ce1f14af","whole unchanged original twelve-domain source");anchor=b"        delegates['typedviewinline2776_header']=f64\n"
 addition=("        def selected_current(args):need(args==(state,node),'whole read-only selector same original node');return _CURRENT_SCAN_SELECTION\n"+"        delegates['scanad3845_selected']=selected_current\n"+"        delegates['f64history_audit_v1']=f64\n"+"        def zero_scratch_current(args):need(args==(state,node,0),'complete proved original zero-scratch gradient arguments');return 0\n"+"".join("        delegates["+repr(name)+"]="+("zero_scratch_current"if name in("scanad3845_gradient","strided60015_gradient_valid","retainedlayout_gradient_valid")else"f64")+"\n"for name in known)).encode()
 after=anchor+addition;need(before.count(anchor)==1 and after not in before,"one entire original predicate delegate anchor")
 derived=before.replace(anchor,after,1);need(derived.replace(after,anchor,1)==before,"whole original twelve partitions and every assertion retained")
 runs=[]
 for outcome in(0,1):
  module=types.ModuleType("_heptatorch_current_audit_predicates_"+str(outcome));module.__file__=str(Path(__file__).with_name("predicates.py"));module._CURRENT_SCAN_SELECTION=outcome;sys.modules[module.__name__]=module
  exec(compile(derived,module.__file__,"exec",dont_inherit=True,optimize=0),module.__dict__)
  result=module.prove(a,h,G);need(result["cases"]==12 and len(result["rows"])==12,"all original12 partitions per complete selector outcome");runs.append(result)
 rows=[]
 for i in range(12):
  left,right=runs[0]["rows"][i],runs[1]["rows"][i]
  need({k:v for k,v in left.items()if k!="evidence"}=={k:v for k,v in right.items()if k!="evidence"},"same complete original denominator")
  rows.append(dict(original_partition={k:v for k,v in left.items()if k!="evidence"},complete_selector_outcomes=[dict(outcome=o,evidence=runs[o]["rows"][i]["evidence"])for o in(0,1)]))
 return dict(status="PASS_ORIGINAL12_CURRENT_AUDIT_ALL_SELECTOR_OUTCOMES",cases=12,rows=rows,actual_expanded_partitions=24,entire_original_proof_runs=runs,complete_actual_history_audit=dict(evidence=vm.evidence(),whole_source=graph),complete_nonfloating_exclusions=exclusions,complete_same_node_descriptor_contracts=contracts,complete_original_rank_descriptor=descriptor,whole_selector_range=selected,whole_original_predicate_inverse=dict(original_sha256=sha(before),derived_sha256=sha(derived),before=anchor.decode(),after=after.decode(),complete_inverse_exact=True,original_predicates_removed=False),numerical_qualification=False)
