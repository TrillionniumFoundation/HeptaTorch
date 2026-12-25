import ast,copy,hashlib,itertools,json,os,re,stat,sys,traceback,types
from pathlib import Path
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
def pin(b):return{"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
q=json.load(sys.stdin);program=q.pop("program");O=Path(q["output"]);assert not O.exists();O.mkdir(parents=True)
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
inputs={};outputs={}
def snapshot(p):return{k:str(getattr(p.lstat(),k))for k in FIELDS}
def read(p,e):
 p=Path(p);a=snapshot(p);assert stat.S_ISREG(int(a["st_mode"]))and not p.is_symlink()
 b=p.read_bytes();assert snapshot(p)==a and pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 inputs[str(p)]={"path":str(p),**pin(b),"physical":a};return b
def put(rel,value):
 b=value.encode()if isinstance(value,str)else value if isinstance(value,bytes)else enc(value)
 p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
 row={"path":str(p),**pin(b)};outputs[rel]=row;return row
def audit(event,args):
 if event.startswith(("subprocess.","socket.","ctypes.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("static-only",event))
 if event=="open":
  p,m,f=args;wr=isinstance(m,str)and any(c in m for c in"wax+")or isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)
  if wr:assert not isinstance(p,int)and Path(p).absolute().is_relative_to(O),(event,p)
 if event in("os.remove","os.rmdir","os.rename","os.link","os.symlink"):raise AssertionError(("no mutation",event))
 if event=="os.mkdir":assert Path(args[0]).absolute().is_relative_to(O)
sys.addaudithook(audit)
def module(name,text,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(text,str(path),"exec"),m.__dict__);return m
def splice(text,before,after):
 assert text.count(before)==1
 at=text.index(before);result=text[:at]+after+text[at+len(before):]
 assert result[:at]+before+result[at+len(after):]==text
 return result,{"before":before,"after":after,"old_offset":at,"new_offset":at}
try:
 cp=put("CONTROLLER.py",program);qp=put("REQUEST.json",q)
 if q.get("history"):
  hist=q["history"];oldC=read(hist["controller"]["path"],hist["controller"]).decode();oldQ=json.loads(read(hist["request"]["path"],hist["request"]))
  rebuilt=oldC
  for e in hist["controller_edits"]:
   assert rebuilt.count(e["before"])==1;rebuilt=rebuilt.replace(e["before"],e["after"],1)
  assert rebuilt==program
  restored=program
  for e in reversed(hist["controller_edits"]):
   assert restored.count(e["after"])==1;restored=restored.replace(e["after"],e["before"],1)
  assert restored==oldC
  q2=copy.deepcopy(oldQ);q2["output"]=q["output"];q2["history"]=hist
  oldV=oldQ["modules"]["verifier"]["text"];newV=oldV
  for ve in hist["verifier_edits"]:
   assert newV.count(ve["before"])==1;newV=newV.replace(ve["before"],ve["after"],1)
  assert newV==q["modules"]["verifier"]["text"]and pin(newV.encode())==q["modules"]["verifier"]["pin"]
  backV=newV
  for ve in reversed(hist["verifier_edits"]):
   assert backV.count(ve["after"])==1;backV=backV.replace(ve["after"],ve["before"],1)
  assert backV==oldV
  q2["modules"]["verifier"]=q["modules"]["verifier"];assert q2==q
  originals={}
  for name in("request.json","stdin.bin","started.json","exit.json","stdout.log","stderr.log"):
   path=Path(hist["job_dir"])/name;a=snapshot(path);raw=path.read_bytes();assert snapshot(path)==a
   row={"path":str(path),**pin(raw)};read(path,row);originals[name]={"original":row,"copy":put("previous_failure/"+name,raw)}
  runtime=json.loads((Path(hist["job_dir"])/"stdin.bin").read_bytes());assert runtime.pop("program")==oldC and runtime==oldQ
  rq=json.loads((Path(hist["job_dir"])/"request.json").read_bytes());ex=json.loads((Path(hist["job_dir"])/"exit.json").read_bytes());st=json.loads((Path(hist["job_dir"])/"started.json").read_bytes())
  assert rq["args"]==["-I","-B","-S","-c",oldC]and rq["timeout_seconds"]==900 and rq["memory_max_bytes"]==2147483648
  assert rq["job_id"]==st["job_id"]==ex["job_id"]==hist["authority"]["job_id"]
  assert rq["launch_nonce"]==st["launch_nonce"]==ex["launch_nonce"]==hist["authority"]["launch_nonce"]
  assert ex["exit_code"]==1 and ex["output_complete"]and ex["output_durable"]
  assert originals["stdout.log"]["original"]["bytes"]==hist["authority"]["log_bytes"]["stdout"]["stored"]
  assert originals["stderr.log"]["original"]["bytes"]==hist["authority"]["log_bytes"]["stderr"]["stored"]
  fp=Path(hist["controller"]["path"]).parent/"FAILURE.json";fa=snapshot(fp);fr=fp.read_bytes();assert snapshot(fp)==fa;frow={"path":str(fp),**pin(fr)};read(fp,frow)
  put("previous_failure/FAILURE.json",fr)
  put("ORIGINAL_STATIC_FAILURE_AND_COMPLETE_REPAIR.json",{"original_controller":oldC,"corrected_controller":program,"controller_edits":hist["controller_edits"],"original_request":oldQ,"corrected_request":q,"whole_controller_inverse":True,"whole_request_inverse":True,"original_failure":frow,"original_six_files":originals,"authority":hist["authority"],"scope":hist["repair_scope"],"original_verifier":oldV,"corrected_verifier":newV,"verifier_edits":hist["verifier_edits"],"verifier_full_inverse":True})
 controls={}
 for key in("transform","verifier"):
  raw=q["modules"][key]["text"].encode();assert pin(raw)==q["modules"][key]["pin"]
  controls[key]=put(("TRANSFORM.py"if key=="transform"else"STATIC_VERIFIER.py"),raw)
 parser_raw=read(q["parser"]["path"],q["parser"]);controls["parser"]=put("READBUF_TYPED_PARSER.py",parser_raw)
 T=module("mean_transform",q["modules"]["transform"]["text"],controls["transform"]["path"])
 V=module("mean_static_verifier",q["modules"]["verifier"]["text"],controls["verifier"]["path"])
 P=module("frozen_readbuf_parser",parser_raw.decode(),controls["parser"]["path"])
 S=json.loads(read(q["source"]["path"],q["source"]));assert S["status"]=="PASS_SOURCE_ONLY"and S["functions"]==4402 and S["unit_count"]==64
 read(q["source_derivation"]["path"],q["source_derivation"])
 source_root=Path(S["candidate"]);client_root=Path(S["client14"])
 source={p:read(source_root/p,e)for p,e in S["after"].items()};clients={p:read(client_root/p,e)for p,e in S["client_after"].items()}
 assert len(source)==82 and len(clients)==14
 A=json.loads(read(q["audit_handoff"]["path"],q["audit_handoff"]))
 for k,row in A["outputs"].items():read(row["path"],row)
 put("ORIGINAL_AUDIT_AND_FAILURE_BINDING.json",{"handoff":q["audit_handoff"],"original_complete_outputs":A["outputs"],"authority":q["audit_job"],"no_original_job_rerun":True})
 buildpath="tools/current_runtime/build.py";build=source[buildpath].decode()
 assert build.count("\ndef main(")==1
 M=module("original_static_build_parser",build[:build.index("\ndef main(")],source_root/buildpath)
 assert M.LIMITS==S["limits"]
 manifest_path="tools/current_runtime/source/manifest.json";manifest=json.loads(source[manifest_path])
 source_prefix="tools/current_runtime/source/"
 def inspect(mapping,profile,root):
  local_root=root/source_prefix
  def bind(path,digest):
   relative=str(Path(path).relative_to(local_root));raw=mapping[source_prefix+relative];assert hashlib.sha256(raw).hexdigest()==digest;return raw
  return M.check_sources(profile,local_root,bind)
 before_runtime,before_units,before_summary=inspect(source,manifest,source_root)
 old_runtime=M.parse_source(before_runtime)
 assert old_runtime["functions"]==4402
 before_by_name={e["name"]:(e,raw,p)for e,raw,p in before_units}
 owners={n:e["name"]for e,raw,p in before_units if e["name"]not in M.SUPPORT for n in p["definitions"]}
 bodies={n:b.decode()for n,b in old_runtime["definitions"].items()}
 dispatch_name="softmin_protocol_previous_command";helper_name=T.FUNCTION
 assert owners[dispatch_name]=="scan3920v1_22"and owners["sd_sum_tensor"]=="scan3920v1_27"and owners["fromu"]=="scan3920v1_05"
 assert helper_name not in owners and re.search(rb'"value"\s*:\s*1296384334\b',before_runtime)is None
 dispatch_old=bodies[dispatch_name];client_old=clients["heptatorch/_tensor.py"].decode()
 dispatch_new,client_new,helper,edits=T.apply(dispatch_old,client_old)
 put("functions/before/"+dispatch_name+".hepta",dispatch_old);put("functions/after/"+dispatch_name+".hepta",dispatch_new)
 put("functions/new/"+helper_name+".hepta",helper)
 put("client/before/_tensor.py",client_old);put("client/after/_tensor.py",client_new)
 after=dict(source);client_after=dict(clients);client_after["heptatorch/_tensor.py"]=client_new.encode()
 runtime_new,runtime_edit=splice(before_runtime.decode(),dispatch_old,dispatch_new);assert runtime_new.endswith("\nend\n")
 runtime_new+=helper
 after[source_prefix+manifest["runtime"]["path"]]=runtime_new.encode()
 unit_edits={};full_units={}
 for name in("scan3920v1_22","scan3920v1_27"):
  entry,raw,parsed=before_by_name[name];old=raw.decode();new=old;ue=[]
  if name=="scan3920v1_22":
   new,e=splice(new,dispatch_old,dispatch_new);ue.append(e)
   declaration=helper.splitlines()[0].split(" entry(",1)[0]+" external()\n"
  else:
   declaration="fn fromu(v0:u64) -> (u64) effects(read,write,trap) external()\n"
   assert "fromu"not in parsed["signatures"]
  first=next(iter(parsed["definitions"]));anchor=parsed["definitions"][first].decode().splitlines()[0]+"\n"
  new,e=splice(new,anchor,declaration+anchor);ue.append(e)
  if name=="scan3920v1_27":
   old_export=new.splitlines(keepends=True)[1];assert old_export.startswith("exports(")and old_export.endswith(")\n")
   new_export=old_export[:-2]+","+helper_name+")\n";new,e=splice(new,old_export,new_export);ue.append(e)
   new+=helper
  back=new
  if name=="scan3920v1_27":assert back.endswith(helper);back=back[:-len(helper)]
  for e in reversed(ue):
   at=e["new_offset"];assert back[at:at+len(e["after"])]==e["after"]
   back=back[:at]+e["before"]+back[at+len(e["after"]):]
  assert back==old
  after[source_prefix+entry["path"]]=new.encode()
  unit_edits[name]=ue;full_units[name]={"whole_before":old,"whole_after":new,"before_pin":pin(raw),"after_pin":pin(new.encode()),"edits":ue,"append_helper":name=="scan3920v1_27"}
  put("units/before/"+name+".hepta",old);put("units/after/"+name+".hepta",new)
 updated=copy.deepcopy(manifest);runtime_parsed=M.parse_source(runtime_new.encode())
 for key in("functions","blocks","instructions"):updated["runtime"][key]=runtime_parsed[key]
 updated["runtime"]["sha256"]=hashlib.sha256(runtime_new.encode()).hexdigest()
 for row in updated["units"]:row["sha256"]=hashlib.sha256(after[source_prefix+row["path"]]).hexdigest()
 after[manifest_path]=M.json_bytes(updated)
 after_runtime,after_units,after_summary=inspect(after,updated,O/"candidate")
 assert after_summary["functions"]==4403 and after_summary["units_planned"]==64
 after_by_name={e["name"]:(e,raw,p)for e,raw,p in after_units}
 new_owners={n:e["name"]for e,raw,p in after_units if e["name"]not in M.SUPPORT for n in p["definitions"]}
 assert set(new_owners)==set(owners)|{helper_name}and new_owners[helper_name]=="scan3920v1_27"
 for n in owners:
  assert owners[n]==new_owners[n]and old_runtime["signatures"][n]==runtime_parsed["signatures"][n]
  if n!=dispatch_name:assert old_runtime["definitions"][n]==runtime_parsed["definitions"][n],n
 assert before_summary["module_dependencies"]==after_summary["module_dependencies"]
 assert"scan3920v1_27"in before_summary["module_dependencies"]["scan3920v1_22"]
 assert"scan3920v1_05"in before_summary["module_dependencies"]["scan3920v1_27"]
 signatures={}
 for e,raw,p in after_units:
  for n in p["exports"]:
   sig=tuple(tuple(x.decode()for x in part)for part in p["signatures"][n])
   assert n not in signatures;signatures[n]=sig
 proof=V.verify(P,dispatch_old,dispatch_new,helper,client_old,client_new,T.CLIENT_ADDITION,signatures,bodies)
 effect=put("COMPLETE_STATIC_FUNCTION_AND_ARGUMENT_PROOFS.json",proof)
 capacities={}
 for name,(e,raw,p)in after_by_name.items():
  capacities[name]={"definitions":len(p["definitions"]),"signatures":len(p["signatures"]),"blocks":p["blocks"],"instructions":p["instructions"],"source_bytes":len(raw),"signature_remaining":256-len(p["signatures"]),"instructions_remaining":8192-p["instructions"]}
 assert len(before_by_name["scan3920v1_22"][2]["signatures"])==255 and capacities["scan3920v1_22"]["signatures"]==256
 assert capacities["scan3920v1_27"]["signatures"]==229
 assert after_by_name["scan3920v1_22"][2]["imports"].keys()==before_by_name["scan3920v1_22"][2]["imports"].keys()|{helper_name}
 assert after_by_name["scan3920v1_27"][2]["imports"].keys()==before_by_name["scan3920v1_27"][2]["imports"].keys()|{"fromu"}
 changed=[p for p in source if source[p]!=after[p]];changed_clients=[p for p in clients if clients[p]!=client_after[p]]
 assert set(changed)=={manifest_path,source_prefix+manifest["runtime"]["path"],source_prefix+"units/scan3920v1_22.hepta",source_prefix+"units/scan3920v1_27.hepta"}
 assert changed_clients==["heptatorch/_tensor.py"]
 for name,(e,raw,p)in before_by_name.items():
  if name not in full_units:assert raw==after_by_name[name][1]
 inverse=dict(after);back_runtime=runtime_new
 assert back_runtime.endswith(helper);back_runtime=back_runtime[:-len(helper)]
 redit=runtime_edit;at=redit["new_offset"];assert back_runtime[at:at+len(redit["after"])]==redit["after"]
 back_runtime=back_runtime[:at]+redit["before"]+back_runtime[at+len(redit["after"]):]
 assert back_runtime.encode()==before_runtime
 inverse[source_prefix+manifest["runtime"]["path"]]=back_runtime.encode()
 for name,row in full_units.items():inverse[source_prefix+before_by_name[name][0]["path"]]=row["whole_before"].encode()
 inverse[manifest_path]=source[manifest_path]
 assert set(inverse)==set(source)and all(inverse[p]==source[p]for p in source)
 client_inverse=dict(client_after);ce=edits["client"];at=ce["after_offset"];back=client_new[:at]+ce["before"]+client_new[at+len(ce["after"]):]
 assert back==client_old;client_inverse["heptatorch/_tensor.py"]=back.encode()
 assert all(client_inverse[p]==clients[p]for p in clients)
 delta=put("COMPLETE82_14_WHOLE_INVERSE.json",{"source_parent":q["source"],"source_derivation":q["source_derivation"],"before82":{p:pin(b)for p,b in source.items()},"after82":{p:pin(b)for p,b in after.items()},"before14":{p:pin(b)for p,b in clients.items()},"after14":{p:pin(b)for p,b in client_after.items()},"whole_units":full_units,"runtime":{"complete_before_pin":pin(before_runtime),"complete_after_pin":pin(runtime_new.encode()),"one_function_splice":runtime_edit,"appended_complete_helper":helper,"inverse_complete_bytes_equal":True},"manifest":{"whole_before":source[manifest_path].decode(),"whole_after":after[manifest_path].decode()},"client":{"whole_before":client_old,"whole_after":client_new,"edit":ce},"all82_and14_inverse_whole_equal":True,"historical_embedded13_clients_untouched":True,"actual_external14_changed_explicitly":changed_clients})
 def calls_to(target,tree):
  rows=[]
  for owner,(e,raw,p)in tree.items():
   if owner in M.SUPPORT:continue
   for n,body in p["definitions"].items():
    lines=[line.decode()for line in body.splitlines()if re.search(rb'\{"function"\s*:\s*"'+re.escape(target.encode())+rb'"\}',line)]
    if lines:rows.append({"owner":owner,"name":n,"ABI":[[x.decode()for x in part]for part in p["signatures"][n]],"whole":body.decode(),"pin":pin(body),"actual_call_lines":lines})
  return rows
 targets=(dispatch_name,helper_name,"sd_sum_tensor","reduce_axis")
 caller_rows={n:{"before":calls_to(n,before_by_name),"after":calls_to(n,after_by_name)}for n in targets}
 assert len(caller_rows[helper_name]["after"])==1 and caller_rows[helper_name]["after"][0]["name"]==dispatch_name
 assert len(caller_rows[helper_name]["after"][0]["actual_call_lines"])==1
 contract_names=["valid","valid_f32","to_view_public","to_view_refresh","public_node","rankn_previous_public_node","record","silu_inplace_previous_record_v1","tnew","descriptor","fromu","divf","tget","taddr","memory_fill","sd_sum_tensor","sd_axis_mask","sd_pack_original_dimensions","sd_pack_metadata","sd_plan","sd_execute_plan","sd_loop2d","reduce_axis","r43_local_getw_scan3920v1_27"]
 contracts={}
 for n in contract_names:
  body=bodies[n];row=put("contracts/"+owners[n]+"/"+n+".hepta",body)
  assert runtime_parsed["definitions"][n].decode()==body
  contracts[n]={"owner":owners[n],"body":row,"typed_ABI":[[x.decode()for x in part]for part in old_runtime["signatures"][n]]}
 scope=put("COMPLETE_CALLER_ABI_OWNER_AND_SCOPE.json",{"callers":caller_rows,"contracts":contracts,"helper_parameter_sources":proof["public_handle_vs_internal_node"],"original_sum_contract_whole_unchanged":True,"public_handle_never_substituted_with_internal_node":True,"precondition":"original to_view_public succeeds, valid_f32 succeeds, fresh descriptor rank0..4, requires_grad=0, numel<=262144; original sd_plan/pack_metadata may still reject unsupported layouts/extents","rankn_client_flag":"not used as native admission; public handle follows original to_view_public and valid_f32, then original sd_plan; no highrank or dtype geometry implementation changed","requires_grad_input_not_supported_in_new_branch":True,"old_single_axis_graph_unchanged":True,"dtype_keyword_not_added":True,"operation_8_only":True,"owner22_after_signature_count":256,"future_extension_not_claimed":True,"all4402_ABIs_and_owners_preserved":True,"old4401_other_functions_whole_unchanged":True,"old62_other_units_whole_unchanged":True,"all14_limits":M.LIMITS,"old_and_new_module_DAG":before_summary["module_dependencies"]})
 prior_material={}
 for k,row in A["outputs"].items():
  if k.startswith(("upstream/","upstream_selected/","original_controls/"))or k=="FIXED_CONTRACT_ROWS_AND_PROVENANCE.json":
   prior_material[k]=put("fixed_original_material/"+k,read(row["path"],row))
 test_text=read(A["outputs"]["upstream/test_reductions.py"]["path"],A["outputs"]["upstream/test_reductions.py"]).decode()
 test_ast=ast.parse(test_text);ls=test_text.splitlines(keepends=True)
 selected_names=["_test_dim_keepdim","test_dim_multi","test_dim_multi_keepdim","test_dim_multi_unsorted","test_dim_multi_unsorted_keepdim","test_dim_multi_duplicate","_test_dim_ops","test_mean_dim"]
 selected={}
 for name in selected_names:
  ns=[n for n in ast.walk(test_ast)if isinstance(n,ast.FunctionDef)and n.name==name];assert len(ns)==1,name
  n=ns[0];start=min([n.lineno]+[d.lineno for d in n.decorator_list]);whole="".join(ls[start-1:n.end_lineno])
  selected[name]={"original_lines":[start,n.end_lineno],"whole":put("fixed_original_material/exact_tests/"+name+".py.txt",whole),"scope":"only future CPU F32 rank0..4 portions; no current execution"}
 cpp=read(A["outputs"]["upstream/ReduceOps.cpp"]["path"],A["outputs"]["upstream/ReduceOps.cpp"]).decode()
 assert cpp.count(q["cpu_mean_whole"]["text"])==1 and pin(q["cpu_mean_whole"]["text"].encode())==q["cpu_mean_whole"]["pin"]
 cpu=put("fixed_original_material/exact_tests/CPU_mean_out.cpp",q["cpu_mean_whole"]["text"])
 testmap=put("FIXED_UPSTREAM_AND_ORIGINAL_TEST_MAPPING.json",{"upstream_commit":q["upstream_commit"],"public_contract_commit":q["public_contract_commit"],"whole_test_file":prior_material["upstream/test_reductions.py"],"exact_tests":selected,"cpu_mean_out":cpu,"CPU_sequence":"sum_out(...F32...).div_(selected dimension product)","shape_tests_only":["test_dim_multi","test_dim_multi_keepdim","test_dim_multi_unsorted","test_dim_multi_unsorted_keepdim"],"shape_tests_do_not_establish_numeric_correctness":True,"numeric_reference_entry":["test_mean_dim","_test_dim_ops"],"existing_single_axis_baseline":{k:v for k,v in prior_material.items()if k.startswith("original_controls/")},"current_numerical_Owner_replay_qualification":"NOT_RUN","future_original_tolerances_controls_not_changed":True,"no_stopped_test_selection_or_execution":True})
 after_pins={}
 for path,b in after.items():after_pins[path]=put("candidate/"+path,b)
 client_pins={}
 for path,b in client_after.items():client_pins[path]=put("client14/"+path,b)
 summary=put("STATIC_SOURCE_PROOF.json",{"status":"PASS_STATIC_F32_MULTIDIM_MEAN_NOGRAD_PROPOSAL","actual_parent":q["source"],"actual_parent_job":q["source_job"],"candidate":str(O/"candidate"),"client14":str(O/"client14"),"source_files":82,"client_files":14,"unit_count":64,"functions":4403,"old_functions":4402,"changed_functions":[dispatch_name],"new_functions":[helper_name],"changed_units":["scan3920v1_22","scan3920v1_27"],"source_changed":changed,"client_changed":changed_clients,"before":{p:pin(b)for p,b in source.items()},"after":{p:pin(b)for p,b in after.items()},"client_before":{p:pin(b)for p,b in clients.items()},"client_after":{p:pin(b)for p,b in client_after.items()},"unit_capacities":capacities,"source_summary":after_summary,"all_original14limits":M.LIMITS,"all4402_ABIs_owners_preserved":True,"all82_14_inverse":delta,"effect":effect,"scope":scope,"test_mapping":testmap,"actual_source_admission":False,"compiler_cold_native_Torch_executed":False,"behavior_qualification":False,"whole_current_sum_and_single_axis_unchanged":True,"new_rankn_shape_or_dtype_implementation":False,"owner22_last_signature_slot_consumed":True,"root_and_independent_semantic_review":"pending","no_machine_capacity_claim":True})
 for p,row in inputs.items():assert snapshot(Path(p))==row["physical"],p
 ledger=put("ALL_INPUTS.json",inputs)
 R={"status":"PASS_STATIC_F32_MULTIDIM_MEAN_NOGRAD_PROPOSAL","parent":q["source"],"source_static":summary,"controls":controls,"complete_inverse":delta,"complete_effect":effect,"scope":scope,"tests":testmap,"source_counts":{"functions":4403,"units":64,"source":82,"clients":14},"owner22_signature_before_after":[255,256],"owner27_signature_before_after":[227,229],"actual_client_delta":changed_clients,"original_single_axis_sum_F64_functions_unchanged":True,"public_handle_internal_node_source_proof":True,"native_requires_grad_rejection_before_sum":True,"new_behavior_or_compiler_executed":False,"all_inputs":ledger,"source_and_client_generation_only":True,"root_independent_review_pending":True}
 report=put("REPORT.json",R)
 H={"status":R["status"],"controller":cp,"request":qp,"report":report,"source_static":summary,"transform":controls["transform"],"verifier":controls["verifier"],"parser":controls["parser"],"complete_inverse":delta,"complete_effect":effect,"scope":scope,"tests":testmap,"all_inputs":ledger,"parent":q["source"],"audit":q["audit_handoff"],"no_actual_source_cold_native_Torch":True,"outputs":outputs.copy()}
 handoff=put("HANDOFF.json",H);print(json.dumps({"status":R["status"],"report":report,"handoff":handoff,"helper":outputs["functions/new/"+helper_name+".hepta"],"after22":outputs["units/after/scan3920v1_22.hepta"],"after27":outputs["units/after/scan3920v1_27.hepta"],"client":outputs["client/after/_tensor.py"]},sort_keys=True))
except Exception:
 put("FAILURE.json",{"status":"STATIC_PROPOSAL_FAILED","traceback":traceback.format_exc(),"outputs":outputs.copy(),"inputs":inputs});raise
