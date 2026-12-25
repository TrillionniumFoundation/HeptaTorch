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

import re
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
put(O/"CONTROLLER.py",q["program"].encode());put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
def j(e):return json.loads(read(e["path"],e))
I=j(q["intake"]);src={n:read(e["path"],e).decode()for n,e in I["complete_scope_functions"].items()}
failure=q["prior_failure"];A=failure["authority"]
assert A["status"]["job_id"]==A["read"]["job_id"]==failure["job_id"]and A["status"]["exit_code"]==1
assert A["read"]["stdout"]["eof"]and A["read"]["stderr"]["eof"]and A["read"]["stdout"]["size"]==0
assert "runtime count mismatch: blocks" in A["read"]["stderr"]["text"]
old_controller=read(failure["controller"]["path"],failure["controller"]).decode()
old_request=json.loads(read(failure["request_path"]));assert old_request==failure["original_request"]
d=q["controller_delta"];at=d["offset"]
assert old_controller[at:at+len(d["before"])]==d["before"]
intermediate=old_controller[:at]+d["after"]+old_controller[at+len(d["before"]):]
assert intermediate==q["controller_delta"]["intermediate_after"]
assert intermediate[:at]+d["before"]+intermediate[at+len(d["after"]):]==old_controller
put(O/"PRIOR_FAILURE.json",enc(failure))
put(O/"CONTROLLER_MANIFEST_REPAIR_INVERSE.json",enc(d))
T=types.ModuleType("unchanged_complete_CFG_projection");T.__file__=q["transform"]["path"];code=read(T.__file__,q["transform"]);exec(compile(code,T.__file__,"exec"),T.__dict__)
put(O/"ORIGINAL_TRANSFORM.py",code)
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
effects={};changes={};statistics={};newdefs={}
for name in q["names"]:
 old=src[name];new,proof=T.full_local_cfg_projection(old);assert old.split("\n",1)[0]==new.split("\n",1)[0]
 seq=[("forwarding",proof["forwarding"]),("constant_parameters",proof["constant_parameters"]),("pure_constant_cleanup",proof["pure_constant_cleanup"]),("liveness1",proof["liveness1"]),("terminal_blocks",proof["terminal_blocks"]),("liveness2",proof["liveness2"])]
 cursor=old
 for stage,row in seq:assert row["whole_before"]==cursor;cursor=row["whole_after"]
 assert cursor==new
 for stage,row in reversed(seq):assert cursor==row["whole_after"];cursor=row["whole_before"]
 assert cursor==old
 bh,bb=T.split_function(old);ah,ab=T.split_function(new);assert bh==ah
 assert bb[0][2][1:-1]==ab[0][2][1:-1]
 assert set(re.findall(r'"function":"([^"]+)"',old))==set(re.findall(r'"function":"([^"]+)"',new))
 before=put(O/"functions"/"before"/(name+".hepta"),old.encode());after=put(O/"functions"/"after"/(name+".hepta"),new.encode())
 effect=put(O/"effects"/(name+".json"),enc(proof));effects[name]=effect;newdefs[name]=new.encode()
 changes[name]={"before":before,"after":after,"owner":I["targets"][name]["owner"],"ABI":I["targets"][name]["ABI"],"changed":old!=new,"six_stage_complete_forward_and_inverse":True}
 statistics[name]={"source_bytes_before":len(old.encode()),"source_bytes_after":len(new.encode()),"blocks_before":len(bb),"blocks_after":len(ab),"instructions_before":sum(len(ls)-2 for n,ps,ls in bb),"instructions_after":sum(len(ls)-2 for n,ps,ls in ab),"forwarding_removed":proof["forwarding"]["removed_instruction_free_blocks"],"terminal_merged":sorted(proof["terminal_blocks"]["merged_blocks"]),"pure_change_count":len(proof["pure_cleanup_changes"]),"existing_common_symbol_bytes":I["targets"][name]["existing_common_object_symbol"]["bytes"],"machine_code_delta":None}
# Reconstruct both complete parent trees in memory. Only exact whole
# function occurrences in aggregate runtime and their original unit change.
BR="tools/current_runtime/build.py";RR="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json";inverse={}
for label,p in I["parents"].items():
 S=j(p["source"]);C=Path(S["candidate"]);CP=Path(S["client14"])
 original={r:read(C/r,e)for r,e in S["after"].items()};client={r:read(CP/r,e)for r,e in S["client_after"].items()}
 assert {r:pin(b)for r,b in original.items()}==p["source82"]and {r:pin(b)for r,b in client.items()}==p["client14"]
 M=types.ModuleType("unchanged_"+label+"_builder");M.__file__=str(C/BR);exec(compile(original[BR],M.__file__,"exec"),M.__dict__)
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
 for n in q["names"]:assert candidate_owner[n]==changes[n]["owner"]
 inverse[label]={"source":p["source"],"before82":{r:pin(b)for r,b in original.items()},"after82":{r:pin(b)for r,b in candidate.items()},"client14_unchanged":{r:pin(b)for r,b in client.items()},"source_deltas":deltas,"all_other_source_bytes_equal":True,"preview_original_builder14limits":sm,"all_typed_ABIs_equal":True,"actual_scope_functions_only":list(q["names"]),"no_candidate_tree_written":True}
ipreview=put(O/"SOURCE_PREVIEWS_AND_WHOLE_INVERSES.json",enc(inverse))
scope=put(O/"F32_SCOPE.json",enc({"status":"PASS_COMPLETE_EXISTING_BOUNDED_F32_AND_NLL_LONG_SCOPE","intake":q["intake"],"contracts":contracts,"opt_parameter_gate":op_contract,"valid_f32_prefix":vf_contract,"valid_f32_actual_dtype_zero_tail_preserved":True,"valid_actual_rank_above_four_rejection_preserved":True,"terror_actual_all_paths_return_zero":True,"full_bound_guard_and_callers":I["complete_scope_functions"],"eight_byte_reader_aliases_exact_body_equal":readers,"opt_state_actual_callers_and_parameter_provenance":provenance,"NLL_target_contracts":long_contract,"all_guard_type_and_rank_reject_paths_preserved":True,"all_call_checked_FP_memory_and_rng_events_are_opaque_and_preserved_by_original_six_stage_proof":True,"all_actual_callers":{n:I["targets"][n]["all_actual_callers"]for n in q["names"]},"excluded_mixed_F64_functions":["reduce_axis","reduce","softmax","mse3602_tensor","wrapped_scalar_mul"],"no_shared_guards_or_F64_functions_modified":True}))
finish_watch();count=len(watch);ip=put(O/"ALL_INPUTS.json",enc(watch))
rp=put(O/"REPORT.json",enc({"status":"PASS_NINE_WHOLE_FUNCTION_READONLY_CFG_AND_PURE_PROPOSAL","intake":q["intake"],"scope":scope,"original_transform":q["transform"],"changes":changes,"effects":effects,"statistics":statistics,"two_full_source82_client14_previews_and_inverses":ipreview,"all_inputs":ip,"input_snapshot_count":count,"unchanged_names":[n for n,r in changes.items()if not r["changed"]],"source_candidate_admission_or_compiler_linker_native_Torch_executed":False,"machine_or_image_savings":None,"future_source_requires_exact_whole_before_and_parent_admission":True}))
print(json.dumps({"report":rp,"scope":scope,"previews":ipreview,"changes":changes,"statistics":statistics},sort_keys=True),flush=True)
