import ast,copy,hashlib,json,os,stat,struct,subprocess,sys,time,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);assert p.is_absolute() and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1,str(p);ph={k:str(getattr(st,k))for k in F};b=f.read();assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F},str(p)
 if isinstance(e,str):assert pin(b)["sha256"]==e,str(p)
 elif e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 v=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==v,str(p);watch[str(p)]=v;return b
def put(p,b):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
def finish_watch():
 for p,v in list(watch.items()):read(p,v)

import itertools,re
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
def j(e):return json.loads(read(e["path"],e))
I=j(q["intake"]);SRC={label:{n:read(e["path"],e).decode()for n,e in entries.items()}for label,entries in I["complete_scope_functions"].items()}
src=SRC["common"]
assert sorted(q["names"]+list(q["excluded"]))==sorted(I["targets"])
assert all(I["targets"][n]["whole_before_identical"]and SRC["fixed3e"][n]==src[n]for n in I["targets"])
oldscope=j(q["old_scope"]);oldreview=j(q["old_root_review"])
history=q["prior_failure"];A=history["authority"]
assert A["status"]["job_id"]==A["read"]["job_id"]==history["job_id"]and A["status"]["exit_code"]==1
assert A["status"]["output_complete"]and A["status"]["output_durable"]and A["status"]["terminal_publication_confirmed"]
assert not any(A["status"]["log_errors"].values())and not any(A["status"]["log_truncated"].values())
assert A["read"]["stdout"]["eof"]and A["read"]["stderr"]["eof"]and A["read"]["stdout"]["size"]==0
assert "KeyError: 'r43_local_getw_scan3920v1_22'"in A["read"]["stderr"]["text"]
old_program=read(history["controller"]["path"],history["controller"]).decode()
D=q["controller_repair"];assert old_program==D["before"]and q["program"]==D["after"]
forward=old_program
for e in D["edits"]:
 assert forward.count(e["before"])==1;forward=forward.replace(e["before"],e["after"],1)
assert forward==q["program"]
for e in reversed(D["edits"]):
 assert forward.count(e["after"])==1;forward=forward.replace(e["after"],e["before"],1)
assert forward==old_program
oldintake=j(history["intake"]);assert oldintake["parents"]==I["parents"]
for label in SRC:
 assert set(I["complete_scope_functions"][label])==set(oldintake["complete_scope_functions"][label])|{"r43_local_getw_scan3920v1_15"}
 for name,e in oldintake["complete_scope_functions"][label].items():assert read(e["path"],e)==SRC[label][name].encode()
for name,oldrow in oldintake["targets"].items():
 row=copy.deepcopy(I["targets"][name])
 for label in row["parents"]:row["parents"][label]["whole"]["path"]=oldrow["parents"][label]["whole"]["path"]
 assert row==oldrow
oldiq=json.loads(read(history["intake_request_path"]));newiq=json.loads(read(q["intake_request_path"]))
expect=copy.deepcopy(oldiq);expect["output"]=newiq["output"]
expect["guard_functions"]=["r43_local_getw_scan3920v1_15"if x=="r43_local_getw_scan3920v1_22"else x for x in expect["guard_functions"]]
assert expect==newiq
assert read(history["intake_controller_path"])==read(q["intake_controller_path"])
put(O/"PRIOR_FAILURE.json",enc(history));put(O/"COMPLETE_CONTROLLER_REPAIR_INVERSE.json",enc(D))
put(O/"INTAKE_REQUEST_REPAIR_INVERSE.json",enc(dict(before=oldiq,after=newiq,complete_original_controller_unchanged=True,only_output_and_actual_reader_name_changed=True)))
put(O/"ORCHESTRATION_HISTORY.json",enc(q["orchestration_history"]))
T=types.ModuleType("unchanged_complete_CFG_projection");T.__file__=q["transform"]["path"];tc=read(T.__file__,q["transform"]);exec(compile(tc,T.__file__,"exec"),T.__dict__);put(O/"ORIGINAL_TRANSFORM.py",tc)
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

effects={};changes={};statistics={};newdefs={}
for name in q["names"]:
 old=src[name];new,proof=T.full_local_cfg_projection(old)
 assert old.split("\n",1)[0]==new.split("\n",1)[0]
 stages=[(k,proof[k])for k in("forwarding","constant_parameters","pure_constant_cleanup","liveness1","terminal_blocks","liveness2")]
 cursor=old
 for stage,row in stages:assert row["whole_before"]==cursor;cursor=row["whole_after"]
 assert cursor==new
 for stage,row in reversed(stages):assert cursor==row["whole_after"];cursor=row["whole_before"]
 assert cursor==old
 bh,bb=T.split_function(old);ah,ab=T.split_function(new);assert bh==ah and bb[0][1]==ab[0][1]
 assert set(re.findall(r'"function":"([^"]+)"',old))==set(re.findall(r'"function":"([^"]+)"',new))
 before=put(O/"functions"/"before"/(name+".hepta"),old.encode());after=put(O/"functions"/"after"/(name+".hepta"),new.encode())
 effect=put(O/"effects"/(name+".json"),enc(proof));effects[name]=effect;newdefs[name]=new.encode()
 identity=I["targets"][name]["parents"]["common"]
 changes[name]=dict(before=before,after=after,owner=identity["owner"],ABI=identity["ABI"],changed=old!=new,six_stage_complete_forward_and_inverse=True)
 statistics[name]=dict(source_bytes_before=len(old.encode()),source_bytes_after=len(new.encode()),blocks_before=len(bb),blocks_after=len(ab),instructions_before=sum(len(ls)-2 for n,ps,ls in bb),instructions_after=sum(len(ls)-2 for n,ps,ls in ab),forwarding_removed=proof["forwarding"]["removed_instruction_free_blocks"],terminal_merged=sorted(proof["terminal_blocks"]["merged_blocks"]),pure_change_count=len(proof["pure_cleanup_changes"]),existing_common_symbol_bytes=I["targets"][name]["existing_common_object_symbol"]["bytes"],machine_code_delta=None)
# Reconstruct both complete parent trees in memory. Only exact whole
# function occurrences in aggregate runtime and their original unit change.
BR="tools/current_runtime/build.py";RR="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json";inverse={}
for label,p in I["parents"].items():
 S=j(p["source"]);C=Path(S["candidate"]);CP=Path(S["client14"])
 original={r:read(C/r,e)for r,e in S["after"].items()};client={r:read(CP/r,e)for r,e in S["client_after"].items()}
 assert {r:pin(b)for r,b in original.items()}==p["source82"]and {r:pin(b)for r,b in client.items()}==p["client14"]
 M=types.ModuleType("unchanged_"+label+"_builder");M.__file__=str(C/BR);exec(compile(original[BR],M.__file__,"exec"),M.__dict__)
 original_raw,original_units,original_summary=M.check_sources(json.loads(original[MR]),C/"tools/current_runtime/source",read)
 assert original_raw==original[RR]and original_summary==S["source_summary"]
 oldP=M.parse_source(original[RR]);candidate=dict(original);deltas={};seen={n:[]for n in q["names"]if newdefs[n]!=src[n].encode()}
 for r,b in original.items():
  edits=[]
  for n in seen:
   a=src[n].encode()
   if a not in b:continue
   assert b.count(a)==1
   old_at=b.index(a);edits.append({"function":n,"old_offset":old_at,"before":a.decode(),"after":newdefs[n].decode()});seen[n].append(r)
  if not edits:continue
  edits.sort(key=lambda x:x["old_offset"]);out=[];pos=0;shift=0
  for e in edits:
   start=e["old_offset"];a=e["before"].encode();z=e["after"].encode();assert start>=pos and b[start:start+len(a)]==a
   out.extend((b[pos:start],z));e["new_offset"]=start+shift;shift+=len(z)-len(a);pos=start+len(a)
  out.append(b[pos:]);nb=b"".join(out);back=nb
  for e in reversed(edits):
   at=e["new_offset"];a=e["before"].encode();z=e["after"].encode();assert back[at:at+len(z)]==z;back=back[:at]+a+back[at+len(z):]
  assert back==b
  candidate[r]=nb;deltas[r]={"before":pin(b),"after":pin(nb),"edits":edits,"whole_file_inverse_equal":True}
 for n,rs in seen.items():
  assert len(rs)==2 and RR in rs,(n,rs)
  assert sum(r.endswith("/"+changes[n]["owner"]+".hepta")for r in rs)==1,(n,rs)
 manifest_before=json.loads(original[MR]);manifest=copy.deepcopy(manifest_before)
 parsed_runtime=M.parse_source(candidate[RR])
 for k in("functions","blocks","instructions"):manifest["runtime"][k]=parsed_runtime[k]
 manifest["runtime"]["sha256"]=pin(candidate[RR])["sha256"]
 for u in manifest["units"]:
  rel="tools/current_runtime/source/"+u["path"]
  u["sha256"]=pin(candidate[rel])["sha256"]
 assert set(manifest)==set(manifest_before)
 manifest_bytes=enc(manifest);candidate[MR]=manifest_bytes
 deltas[MR]={"before":pin(original[MR]),"after":pin(manifest_bytes),"before_complete":original[MR].decode(),"after_complete":manifest_bytes.decode(),"only_actual_runtime_counts_and_actual_source_hashes_updated":True,"whole_file_inverse_equal":True}
 restored_manifest=copy.deepcopy(manifest)
 restored_manifest["runtime"]=copy.deepcopy(manifest_before["runtime"])
 restored_manifest["units"]=copy.deepcopy(manifest_before["units"])
 assert restored_manifest==manifest_before and json.loads(deltas[MR]["before_complete"])==manifest_before
 def virtual_read(path,expected=None):
  path=Path(path);assert path.is_relative_to(C);rel=str(path.relative_to(C));assert rel in candidate
  b=candidate[rel]
  if expected is not None:assert pin(b)["sha256"]==expected
  return b
 raw,units,sm=M.check_sources(manifest,C/"tools/current_runtime/source",virtual_read)
 assert raw==candidate[RR]and len(candidate)==82 and len(client)==14 and M.LIMITS==S["limits"]
 np=M.parse_source(raw);assert set(np["definitions"])==set(oldP["definitions"])and np["signatures"]==oldP["signatures"]
 expected=dict(oldP["definitions"]);expected.update(newdefs);assert np["definitions"]==expected
 for n in q["names"]:assert np["definitions"][n]==newdefs[n]
 candidate_owner={n:u["name"]for u,b,pu in units if u["name"]not in M.SUPPORT for n in pu["definitions"]}
 original_owner={n:u["name"]for u,b,pu in original_units if u["name"]not in M.SUPPORT for n in pu["definitions"]}
 assert candidate_owner==original_owner
 for (ou,ob,op),(nu,nb,npunit)in zip(original_units,units):
  assert ou["name"]==nu["name"]and op["signatures"]==npunit["signatures"]
  assert ob.split(b"fn ",1)[0]==nb.split(b"fn ",1)[0]
  assert set(M.CALL.findall(ob))==set(M.CALL.findall(nb))
 for n in q["excluded"]:assert np["definitions"][n]==oldP["definitions"][n]
 for n in q["names"]:assert candidate_owner[n]==changes[n]["owner"]
 inverse[label]={"source":p["source"],"before82":{r:pin(b)for r,b in original.items()},"after82":{r:pin(b)for r,b in candidate.items()},"client14_unchanged":{r:pin(b)for r,b in client.items()},"source_deltas":deltas,"all_other_source_bytes_equal":True,"preview_original_builder14limits":sm,"all_typed_ABIs_equal":True,"actual_scope_functions_only":list(q["names"]),"no_candidate_tree_written":True}

ipreview=put(O/"SOURCE_PREVIEWS_AND_WHOLE_INVERSES.json",enc(inverse))
scope=put(O/"F32_SCOPE.json",enc(scope_common))
totals={k:sum(s[k]for s in statistics.values())for k in("source_bytes_before","source_bytes_after","blocks_before","blocks_after","instructions_before","instructions_after")}
finish_watch();count=len(watch);ip=put(O/"ALL_INPUTS.json",enc(watch))
result=dict(status="PASS_TWENTY_THREE_WHOLE_FUNCTION_BOUNDED_READONLY_CFG_PROPOSAL",intake=q["intake"],scope=scope,original_transform=q["transform"],changes=changes,effects=effects,statistics=statistics,totals=totals,two_full_source82_client14_previews_and_inverses=ipreview,all_inputs=ip,input_snapshot_count=count,changed_names=[n for n,r in changes.items()if r["changed"]],unchanged_names=[n for n,r in changes.items()if not r["changed"]],excluded=q["excluded"],source_candidate_admission_or_compiler_linker_native_Torch_executed=False,machine_or_image_savings=None,future_source_requires_exact_whole_before_and_parent_admission=True)
rp=put(O/"REPORT.json",enc(result))
print(json.dumps(dict(report=rp,scope=scope,previews=ipreview,totals=totals,changed=result["changed_names"],unchanged=result["unchanged_names"],statistics=statistics),sort_keys=True),flush=True)
