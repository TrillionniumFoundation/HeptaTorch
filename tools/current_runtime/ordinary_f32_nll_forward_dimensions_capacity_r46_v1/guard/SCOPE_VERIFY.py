import copy,hashlib,itertools,json,re
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def artifact_projection(value):
 if isinstance(value,dict):
  artifact={"path","bytes","sha256"}<=set(value)
  return {k:artifact_projection(v)for k,v in value.items()if not(artifact and k=="path")}
 if isinstance(value,(list,tuple)):return [artifact_projection(v)for v in value]
 return value
def verify_scope(T,definitions,scope,oldscope,bodies,parameters):
 assert set(bodies)=={"common","fixed3e"}and all(len(v)==55 for v in bodies.values())
 SRC={label:{n:b.decode()for n,b in entries.items()}for label,entries in bodies.items()};src=SRC["common"]
 for n,b in bodies["fixed3e"].items():assert definitions[n]==b
 assert set(scope["complete_scope_functions"])==set(bodies)
 lookup={}
 for label,entries in bodies.items():
  assert set(entries)==set(scope["complete_scope_functions"][label])
  for n,b in entries.items():
   assert pin(b)==scope["complete_scope_functions"][label][n]
   key=pin(b)["sha256"];assert key not in lookup or lookup[key]==b;lookup[key]=b
 def bind(v):
  if isinstance(v,dict):
   r={k:bind(x)for k,x in v.items()}
   if {"bytes","sha256"}<=set(r)and r["sha256"]in lookup:
    assert pin(lookup[r["sha256"]])=={k:r[k]for k in("bytes","sha256")};r["path"]="scope-body/"+r["sha256"]
   return r
  if isinstance(v,list):return [bind(x)for x in v]
  return v
 def read(path,e):
  assert path=="scope-body/"+e["sha256"];b=lookup[e["sha256"]];assert pin(b)=={k:e[k]for k in("bytes","sha256")};return b
 oldscope=bind(oldscope);bound=bind(scope)
 I={"complete_scope_functions":bound["complete_scope_functions"],"targets":{n:{"parents":e}for n,e in bound["actual_unit_qualified_callers"].items()}}
 q={k:copy.deepcopy(parameters[k])for k in("names","gate_specs","excluded")}
 for k in("intake","old_scope","old_root_review"):q[k]=copy.deepcopy(scope[k])
 assert len(q["names"])==23 and len(q["excluded"])==2 and set(q["names"])==set(I["targets"])
 assert all(src[n]==SRC["fixed3e"][n]for n in q["names"]+list(q["excluded"]))
 def rows(text):
  h,r=T.split_function(text);return h,{n:{"params":ps,"lines":ls}for n,ps,ls in r}
 def entry_of(text):return re.search(r" entry\((\w+)\)$",text.split("\n",1)[0])[1]
 def reach(bs,start,omit=None):
  found=set();todo=[start]
  while todo:
   name=todo.pop()
   if name in found:continue
   found.add(name);term=T.parse_terminator(bs[name]["lines"][-1])
   for i,(d,a)in enumerate(term.get("edges",[])):
    if omit!=(name,i):todo.append(d)
  return found
 def env_origins(text):
  h,bs=rows(text);entry=entry_of(text)
  state={n:[{("entry",i)}if n==entry else set()for i,p in enumerate(b["params"])]for n,b in bs.items()}
  def env(n):
   b=bs[n];e={p:set(v)for(p,t),v in zip(b["params"],state[n])}
   for line in b["lines"][1:-1]:
    dst,ty,op,args,attrs,_=T.instruction(line);e[dst]={("local",n,dst)}
   return e
  iteration=0
  while True:
   iteration+=1;assert iteration<1000
   previous=copy.deepcopy(state)
   for n,b in bs.items():
    e=env(n)
    for d,args in T.parse_terminator(b["lines"][-1]).get("edges",[]):
     assert len(args)==len(state[d])
     for i,a in enumerate(args):state[d][i]|=e[a]
   if previous==state:break
  return bs,{n:env(n)for n in bs},iteration
 def gate(text,block_name,callee,success,required_atoms=()):
  h,bs=rows(text);B=bs[block_name];ins=[T.instruction(l)for l in B["lines"][1:-1]];defs={r[0]:r for r in ins}
  sites=[r for r in ins if r[2]=="call"and r[4]=={"function":callee}];assert len(sites)==1,(block_name,callee)
  call=sites[0];comparisons=[]
  for r in ins:
   if r[2]not in("compare.eq","compare.ne")or call[0]not in r[3]:continue
   other=r[3][1-r[3].index(call[0])]
   if other in defs and defs[other][2]=="const"and defs[other][4].get("value")in(0,1):comparisons.append((r,defs[other][4]["value"]))
  assert len(comparisons)==1,(block_name,callee,comparisons)
  comparison,cvalue=comparisons[0];term=T.parse_terminator(B["lines"][-1]);assert term["kind"]=="branch"
  dests=[i for i,(d,a)in enumerate(term["edges"])if d==success];assert len(dests)==1;success_edge=dests[0]
  atoms=set()
  def formula(v):
   if v==comparison[0]:return("gate",)
   d=defs.get(v)
   if d is not None and d[2]in("bool.and","bool.or","bool.not"):return(d[2],*[formula(a)for a in d[3]])
   atoms.add(v);return("atom",v)
  expr=formula(term["condition"])
  assert set(required_atoms)<=atoms
  def evaluate(e,gv,values):
   if e[0]=="gate":return gv
   if e[0]=="atom":return values[e[1]]
   a=[evaluate(x,gv,values)for x in e[1:]]
   if e[0]=="bool.and":return all(a)
   if e[0]=="bool.or":return any(a)
   assert e[0]=="bool.not"and len(a)==1;return not a[0]
  partitions=[]
  for result_range,result in(("0",0),("1",1),("2..18446744073709551615",2)):
   gv=(result==cvalue)if comparison[2]=="compare.eq"else(result!=cvalue)
   for vals in itertools.product((False,True),repeat=len(atoms)):
    values=dict(zip(sorted(atoms),vals));truth=evaluate(expr,gv,values);edge=0 if truth else 1
    if edge==success_edge:assert result!=0 and all(values[v]for v in required_atoms)
    partitions.append(dict(callee_result_u64_partition=result_range,other_bool_atoms=values,condition=truth,edge=edge,destination=term["edges"][edge][0]))
  entry=entry_of(text)
  assert success in reach(bs,entry)and success not in reach(bs,entry,(block_name,success_edge)),(block_name,success)
  return dict(block=block_name,callee=callee,call_line=next(l for l in B["lines"]if l.strip().startswith(call[0]+":")),complete_block="\n".join(B["lines"])+"\n",call_arguments=call[3],success=success,success_edge=success_edge,partitions=partitions,all_u64_return_values_and_all_other_boolean_values_covered=True,successful_edge_dominates_success_block=True,required_atoms=list(required_atoms))
 primitives={}
 for name in("valid_f32","valid","terror","tensor_dtype","dptr","classnd3595_admit","classnd3595_previous_classnll3410_admit","classnll3410_admit"):
  old=oldscope["full_bound_guard_and_callers"][name];body=read(old["path"],old)
  assert body==src[name].encode()==SRC["fixed3e"][name].encode(),name
  primitives[name]=dict(original_eight_scope_body=old,current=I["complete_scope_functions"]["common"][name],whole_equal=True)
 _,vf=rows(src["valid_f32"]);assert vf["b2"]["lines"]==['block b2(v7:mutbuf,v8:u64)','  v10:u64 = call(v7,v8) {"function":"tensor_dtype"}','  v11:u64 = const() {"value":0}','  v12:bool = compare.ne(v10,v11)','  branch v12 b3(v7) b4(v7)']
 assert vf["b3"]["lines"]==['block b3(v13:mutbuf)','  v17:u64 = const() {"value":7}','  v18:u64 = call(v13,v17) {"function":"terror"}','  ret(v18)']
 assert vf["b4"]["lines"]==['block b4(v15:mutbuf)','  v19:u64 = const() {"value":1}','  ret(v19)']
 assert 'v6:u64 = const() {"value":4}'in src["valid"]and 'v7:bool = compare.gt(v5,v6)'in src["valid"]
 assert 'branch v7 refuse(s_inspect) resize_valid_geometry(s_inspect,v4,r_inspect)'in src["valid"]
 assert 'v9:u64 = call(s_refuse,v8) {"function":"terror"}'in src["valid"]and 'ret(v9)'in src["valid"]
 _,tb=rows(src["terror"]);last=next(reversed(tb.values()))["lines"];assert len(last)==3
 rr=T.instruction(last[1]);assert rr[1:5]==("u64","const",[],{"value":0})and last[-1]=="  ret("+rr[0]+")"
 readers=["getw"]+["r43_local_getw_scan3920v1_"+s for s in("11","12","14","15","19","21","27")]
 reader_suffix=src["getw"].split("(",1)[1];assert all(src[n].split("(",1)[1]==reader_suffix for n in readers)
 actual_readers=set()
 for name in q["names"]:
  for callee in re.findall(r'"function":"([^"]+)"',src[name]):
   if "getw"in callee or"state_word"in callee:actual_readers.add(callee)
 assert actual_readers==set(readers)
 assert all(src[n]==SRC["fixed3e"][n]for n in readers)
 contracts={n:[gate(src[n],*spec[:3],required_atoms=spec[3]if len(spec)>3 else())for spec in specs]for n,specs in q["gate_specs"].items()}
 assert set(contracts)==set(q["names"])-{"classnd3595_admit_optional"}
 # The optional NLL admission preserves both actual input/target contracts.
 optional="classnd3595_admit_optional";bs,oe,it=env_origins(src[optional]);assert set(bs)=={"start","weighted","plain"}
 optional_sites=[]
 for bn,callee,expected in(("weighted","classweight3471_admit",[0,1,2,3,4,5]),("plain","classnd3595_admit",[0,1,2,4,5])):
  ls=bs[bn]["lines"];assert len(ls)==3
  r=T.instruction(ls[1]);assert r[1:3]==("u64","call")and r[4]=={"function":callee}and ls[-1]=="  ret("+r[0]+")"
  assert [oe[bn][a]for a in r[3]]==[{("entry",i)}for i in expected]
  optional_sites.append(dict(whole_block="\n".join(ls)+"\n",callee=callee,exact_entry_argument_indices=expected,return_is_exact_guard_result=True))
 sl=bs["start"]["lines"];assert len(sl)==4
 z=T.instruction(sl[1]);co=T.instruction(sl[2]);assert z[1:5]==("u64","const",[],{"value":0})and co[2]=="compare.ne"and co[3]==[bs["start"]["params"][3][0],z[0]]
 ot=T.parse_terminator(sl[-1]);assert ot["condition"]==co[0]and [d for d,a in ot["edges"]]==["weighted","plain"]
 contracts[optional]=dict(complete_start_block="\n".join(sl)+"\n",weighted_or_plain_zero_nonzero_weight_partition=True,sites=optional_sites,iterations=it,input_F32_and_existing_Long_target_guards_bound_in_full=True)
 # Upstream F32 input of rank-one probability loss is the exact admitted input.
 name="cross_entropy_probs";bs,en,it=env_origins(src[name]);cg=contracts[name][0];sites=[]
 for bn,B in bs.items():
  for l in B["lines"][1:-1]:
   r=T.instruction(l)
   if r[2]=="call"and r[4]=={"function":"classnll3410_probability_rank1"}:
    assert en[bn][r[3][0]]=={("entry",0)}and en[bn][r[3][1]]=={("entry",1)}
    assert bn not in reach(bs,entry_of(src[name]),(cg["block"],cg["success_edge"]))
    sites.append(dict(block=bn,line=l,buffer_origin=sorted(en[bn][r[3][0]]),input_origin=sorted(en[bn][r[3][1]])))
 actual_prob=I["targets"]["classnll3410_probability_rank1"]["parents"]["common"]["all_actual_unit_callers"]
 assert len(sites)==1 and len(actual_prob)==1 and next(iter(actual_prob)).split("::")[1]==name
 upstream_probability=dict(caller=I["complete_scope_functions"]["common"][name],sites=sites,iterations=it,rank_one_target_has_its_own_F32_gate=True)
 # Targeted backward passes original output node to seed_shape, not edge's return alias.
 name="native_softmin_protocol_targeted";bs,en,it=env_origins(src[name]);edgegate=gate(src[name],"edge","native_softmin_protocol_edge","seed")
 er=T.instruction(bs["edge"]["lines"][1]);source_origin=en["edge"][er[3][1]];sites=[]
 for bn,B in bs.items():
  for l in B["lines"][1:-1]:
   r=T.instruction(l)
   if r[2]=="call"and r[4]=={"function":"native_softmin_protocol_seed_shape"}:
    assert en[bn][r[3][1]]==source_origin and source_origin=={("local","output","v37")}
    assert en[bn][r[3][0]]=={("entry",0)}
    assert bn not in reach(bs,entry_of(src[name]),("edge",edgegate["success_edge"]))
    sites.append(dict(block=bn,line=l,output_node_origin=sorted(en[bn][r[3][1]]),upstream_edge_input_origin=sorted(source_origin),seed_origin=sorted(en[bn][r[3][2]])))
 actual_seed=I["targets"]["native_softmin_protocol_seed_shape"]["parents"]["common"]["all_actual_unit_callers"]
 assert len(sites)==1 and len(actual_seed)==1 and next(iter(actual_seed)).split("::")[1]==name
 upstream_seed=dict(caller=I["complete_scope_functions"]["common"][name],edge_gate=edgegate,sites=sites,iterations=it,edge_original_node_not_assumed_equal_to_return_alias=True,seed_has_its_own_F32_gate=True)
 # Scope preserves the original input F32 and pre-existing Long target distinctions,
 # including all reads that occur before the target dtype predicate.
 long_targets=oldscope["NLL_target_contracts"]
 for name,record in long_targets.items():
  _,b=rows(src[name]);assert record["full_target_and_dtype_blocks"]=="\n".join(b["target"]["lines"]+b["dtype"]["lines"])+"\n"
 # sd_sum's raw handle is resolved first; only that exact resolved node is admitted.
 _,sb=rows(src["sd_sum_tensor"]);resolve=T.instruction(sb["b2"]["lines"][1]);validate=T.instruction(sb["b2"]["lines"][2])
 assert resolve[2:5]==("call",["v19","v20"],{"function":"to_view_public"})
 assert validate[2:5]==("call",["v19",resolve[0]],{"function":"valid_f32"})
 dtypeblock="\n".join(sb["b0"]["lines"])+"\n"
 assert 'const() {"value":18446744073709551615}'in dtypeblock and 'branch v11 b1(v0) b2(v0,v1,v2,v3,v4,v6)'in dtypeblock
 scope_common=dict(status="PASS_COMPLETE_BOUNDED_F32_EXISTING_LONG_AND_UNCHANGED_REJECTION_SCOPE",intake=q["intake"],old_scope=q["old_scope"],old_root_review=q["old_root_review"],primitive_whole_bindings=primitives,contracts=contracts,complete_scope_functions=I["complete_scope_functions"],actual_unit_qualified_callers={n:I["targets"][n]["parents"]for n in q["names"]},reader_aliases_complete_body_equal=readers,existing_Long_target_contracts=long_targets,rank_one_probability_upstream_F32=upstream_probability,seed_shape_upstream_F32=upstream_seed,sd_sum_resolved_node_F32={"whole_dtype_request_block":dtypeblock,"resolution_line":sb["b2"]["lines"][1],"actual_guard_line":sb["b2"]["lines"][2],"raw_handle_not_assumed_equal_to_resolved_node":True},all_failure_and_pre_type_read_paths_retained=True,no_dtype2_target_mislabelled_as_dtype0=True,excluded=q["excluded"],other_shared_math_or_F64_callees_opaque_and_unchanged=True)
 
 computed=artifact_projection(scope_common)
 assert json.loads(enc(computed))==scope
 return {"complete_original_guard_region_recomputed":True,"whole_scope_JSON_sha256":pin(enc(computed))["sha256"],"functions_per_parent":55,"screened":23,"excluded":2,"existing_Long_contracts_preserved":True,"resolved_sd_sum_node_contract_preserved":True,"common_private_closure_bodies_retained_without_claiming_common_candidate_build":True}
