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
import collections,itertools,re
q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);directory_watch={};phases=[]
cp=put(O/"CONTROLLER.py",q["program"].encode());qp=put(O/"REQUEST.json",enc({k:v for k,v in q.items()if k!="program"}))
def deny_external(event,args):
 if event.startswith(("subprocess.","socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("static proposal only",event))
sys.addaudithook(deny_external)
RR="tools/current_runtime/source/runtime.hepta";MR="tools/current_runtime/source/manifest.json";PRE="tools/current_runtime/source/";BR="tools/current_runtime/build.py"
def j(e):return json.loads(read(e["path"],e))
def progress(stage,**details):
 row=dict(stage=stage,**details);phases.append(row);print(json.dumps(dict(progress=row),sort_keys=True),flush=True)
def pure_module(raw,label):
 tr=ast.parse(raw)
 assert all(isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.ClassDef,ast.Assign,ast.AnnAssign,ast.Expr))for n in tr.body)
 for n in tr.body:
  if isinstance(n,ast.Expr):assert isinstance(n.value,ast.Constant)and isinstance(n.value.value,str)
 m=types.ModuleType(label);exec(compile(raw,label,"exec"),m.__dict__);return m
def main():
 repair=q["reviewer_repair"];original=read(repair["before_controller"]["path"],repair["before_controller"]).decode()
 work=original
 for e in repair["edits"]:assert work.count(e["before"])==1;work=work.replace(e["before"],e["after"],1)
 assert work==q["program"]
 for e in reversed(repair["edits"]):assert work.count(e["after"])==1;work=work.replace(e["after"],e["before"],1)
 assert work==original
 oldq=j(repair["before_request"]);newq={k:v for k,v in q.items()if k!="program"};restored={k:v for k,v in newq.items()if k!="reviewer_repair"};restored["output"]=oldq["output"];assert restored==oldq
 failure=j(repair["failure"]);assert failure["error"]=="invalid HIA source header"
 put(O/"REVIEWER_WHOLE_INVERSE.json",enc(dict(whole_before=original,whole_after=q["program"],edits=repair["edits"],failure=repair["failure"],reason=repair["reason"])))
 put(O/"REQUEST_WHOLE_INVERSE.json",enc(dict(before=oldq,after=newq,only_output_and_explicit_repair_record=True)))
 SR=j(q["screen"]);SC=read(SR["controller"]["path"],SR["controller"]);SQ=j(SR["request"]);SP=j(SR["full_prefix_scope"])
 assert SR["status"]=="READONLY_V8_F32_L1_MSE_BINARY_SHARING_SCREEN"and SR["no_new_helper_candidate_source_or_control"]
 assert SR["frozen_V8_plan"]==q["v8_plan"]and SR["frozen_V8_report"]==q["v8_report"]
 for path,e in j(SR["all_inputs"]).items():read(path,e);assert watch[path]==e
 C=read(q["reused_static_controller"]["path"],q["reused_static_controller"]).decode();tree=ast.parse(C)
 names={"members","own","calls","source_bytes","checkmem","unit_callers","unit_records","count_caps","parent_record","apply_stage","reverse_stage"}
 fns={n.name:ast.get_source_segment(C,n)+"\n"for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in names}
 assert set(fns)==names
 original_apply=fns.pop("apply_stage");derived_apply=original_apply.replace("def apply_stage(","def apply_loss_stage(",1)
 assert derived_apply.count('owner=="scan3920v1_19"')==1
 derived_apply=derived_apply.replace('owner=="scan3920v1_19"','owner=="scan3920v1_05"',1)
 assert derived_apply.replace("def apply_loss_stage(","def apply_stage(",1).replace('owner=="scan3920v1_05"','owner=="scan3920v1_19"',1)==original_apply
 for text in list(fns.values())+[derived_apply]:exec(compile(text,"frozen-static-utility","exec"),globals())
 utility=put(O/"REUSED_STATIC_HELPERS_AND_WHOLE_ADAPTATION.json",enc(dict(original=q["reused_static_controller"],complete_functions=fns,apply_before=original_apply,apply_after=derived_apply,only_apply_name_and_same_owner05_limit_changed=True,whole_reverse_exact=True)))
 VP=j(q["v8_plan"]);VR=j(q["v8_report"])
 assert VP["status"]==VR["status"]=="PASS_STATIC_ONLY_COMMON4392_ORDERED_V8_PREVIEW"
 assert VP["no_candidate_source_tree_written"]and not VP["new_source_cold_or_behavior_execution"]
 frame=read(VP["original_framing_functions"]["path"],VP["original_framing_functions"]);ft=ast.parse(frame)
 assert all(isinstance(n,ast.FunctionDef)for n in ft.body)
 assert {n.name for n in ft.body}=={"frame","render","source_frames","mapped_forward","mapped_inverse"}
 exec(compile(frame,"frozen-V8-whole-frames","exec"),globals())
 CS,common,client=source_bytes(VP["actual_common4392"]);assert pin(common[BR])==q["builder"]
 M=types.ModuleType("fixed_parser_only");M.__file__=str(Path(CS["candidate"])/BR);exec(compile(common[BR],M.__file__,"exec"),M.__dict__)
 v8,vc,defs=mapped_forward(M,common,client,VP["additional_six_parent_full_inverse_records"]["actual_common4392"],RR,PRE)
 assert vc==client and {r:pin(b)for r,b in v8.items()}==VP["final82"]==VR["final_source82"]
 BP,BU,BS,BO=checkmem(M,v8,"frozen-v8");assert BP["functions"]==4394 and calls(M,BU)==24193 and defs==BP["definitions"]
 assert {r:pin(b)for r,b in client.items()}==VP["clients14"]
 assert len(M.LIMITS)==14 and M.LIMITS==q["limits"]==CS["limits"]
 progress("frozen_V8_complete82_and14_readonly_reconstruction",functions=4394,external_calls=24193)

 Traw=read(q["original_transform"]["path"],q["original_transform"]);Iraw=read(q["original_typed_parser"]["path"],q["original_typed_parser"])
 tp=put(O/"ORIGINAL_TRANSFORM.py",Traw);ip=put(O/"ORIGINAL_TYPED_PARSER.py",Iraw)
 T=pure_module(Traw.decode(),"original_six_stage_parser");I=pure_module(Iraw.decode(),"original_independent_typed_parser")
 gp=put(O/"TRANSFORM.py",q["transform"].encode());vp=put(O/"INDEPENDENT_VERIFIER.py",q["verifier"].encode())
 G=pure_module(q["transform"],"new_whole_loop_transform");V=pure_module(q["verifier"],"independent_whole_loop_verifier")
 before={}
 for n in G.NAMES:
  r=SR["targets"][n];b=read(r["v8"]["path"],r["v8"])
  assert b==BP["definitions"][n]and BO[n]==r["owner"]=="scan3920v1_05"
  assert repr(BP["signatures"][n])==r["typed_ABI"]
  assert read(r["common4392"]["path"],r["common4392"])==M.parse_source(common[RR])["definitions"][n]
  before[n]=b.decode()
 after,helper,transform_record=G.transform(T,before)
 HP=M.parse_source(v8[RR]+helper.encode());assert HP["functions"]==BP["functions"]+1 and set(HP["definitions"])==set(BP["definitions"])|{G.HELPER}
 sigs=dict(BP["signatures"]);assert G.HELPER not in sigs;sigs[G.HELPER]=HP["signatures"][G.HELPER]
 effect=V.verify(I,T,G,before,after,helper,sigs)
 ep=put(O/"WHOLE_TYPED_OPAQUE_EFFECT_PROOF.json",enc(effect));trp=put(O/"TRANSFORM_AND_WHOLE_INVERSE.json",enc(transform_record))
 artifacts=dict(before={},after={},new={})
 for n in G.NAMES:
  artifacts["before"][n]=put(O/"functions"/"before"/(n+".hepta"),before[n].encode())
  artifacts["after"][n]=put(O/"functions"/"after"/(n+".hepta"),after[n].encode())
 artifacts["new"][G.HELPER]=put(O/"functions"/"new"/(G.HELPER+".hepta"),helper.encode())
 assert all(effect["functions"][n]["whole_prefix"]==SP["whole_original_prefix"]for n in G.NAMES)
 for n in G.NAMES:
  small=[dict(left_return_equals_zero=x["left_return_equals_zero"],right_return_equals_zero=x["right_return_equals_zero"],path=x["path"],body_b4_reachable=x["helper_reachable"],calls=["valid_f32(s,x)"]+(["valid_f32(s,y)"]if len(x["events"])==2 else[]))for x in effect["functions"][n]["arbitrary_zero_nonzero_prefix_cases"]]
  assert small==SP["cases"]
 progress("two_whole_modes_all_u64_typed_opaque_bisimulation",old_functions=2,new_helpers=1,original_body_cutpoints=9,helper_blocks=13,prefix_partitions=4)
 changes={n:dict(before=before[n].encode(),after=after[n].encode(),owner="scan3920v1_05")for n in G.NAMES}
 now,pp,uu,ss,oo,stage=apply_loss_stage(M,v8,client,"l1_mse_whole_loop",changes,{G.HELPER:dict(body=helper.encode(),owner="scan3920v1_05")},[ep,trp])
 assert pp["functions"]==4395 and len(uu)==64 and reverse_stage(now,stage)==v8
 assert {n for n,b in BP["definitions"].items()if pp["definitions"][n]!=b}==set(G.NAMES)
 assert set(pp["definitions"])==set(BP["definitions"])|{G.HELPER}
 for n,b in BP["definitions"].items():
  assert pp["signatures"][n]==BP["signatures"][n]and oo[n]==BO[n]
  if n not in G.NAMES:assert pp["definitions"][n]==b
 caps=count_caps(uu);assert caps["scan3920v1_05"]["functions"]==167 and caps["scan3920v1_05"]["signatures"]==208
 original_units=unit_records(BU);current_units=unit_records(uu)
 assert caps["scan3920v1_05"]["instructions"]<=q["limits"]["instructions"]
 assert sum(current_units[n][1]==r[1]for n,r in original_units.items())==63
 assert all(current_units[n][1]==r[1]for n,r in original_units.items()if n!="scan3920v1_05")
 assert q["limits"]==M.LIMITS and client==vc and {r:pin(b)for r,b in client.items()}==VP["clients14"]
 full_callers={};all_fixed_wholes={}
 for n in G.NAMES:
  old=unit_callers(M,BU,n);new=unit_callers(M,uu,n);assert old==new
  assert set(old)==set(SR["targets"][n]["callers"])
  records={}
  for key,row in old.items():
   owner,fn=key.split("::",1);bd=original_units[owner][2]["definitions"][fn]
   cr=SR["targets"][n]["callers"][key]
   assert pin(bd)=={k:cr["whole"][k]for k in("bytes","sha256")}and read(cr["whole"]["path"],cr["whole"])==bd
   assert row["call_count"]==cr["call_count"]and row["typed_ABI"]==cr["typed_ABI"]
   assert current_units[owner][2]["definitions"][fn]==bd
   records[key]=dict(row,whole_body=bd.decode(),all_bytes_unchanged=True)
  full_callers[n]=dict(before=old,after=new,complete_actual_callers=records)
 hc=unit_callers(M,uu,G.HELPER)
 assert set(hc)=={"scan3920v1_05::"+n for n in G.NAMES}and all(x["call_count"]==1 for x in hc.values())
 full_callers[G.HELPER]=dict(before={},after=hc,only_literal_mode_wrappers_after_two_actual_F32_successes=True)
 for n,e in SP["guards"].items():
  b=read(e["path"],e);assert BP["definitions"][n]==b==pp["definitions"][n]
  all_fixed_wholes[n]=dict(original=e,owner=BO[n],typed_ABI=repr(BP["signatures"][n]),whole_body=b.decode())
 for n in("l1loss3595_scalar_binary","mse3602_scalar_binary","r43_local_getw_scan3920v1_05"):
  b=BP["definitions"][n];assert pp["definitions"][n]==b
  all_fixed_wholes[n]=dict(whole=pin(b),owner=BO[n],typed_ABI=repr(BP["signatures"][n]),whole_body=b.decode())
 fixed_scope=dict(existing_full_scope=j(SP["existing_full_rank0_to4_scope"]),whole_guards_and_scalar_callees=all_fixed_wholes,complete_callers=full_callers,exact_arbitrary_prefix=effect["functions"][G.NAMES[0]]["arbitrary_zero_nonzero_prefix_cases"],original_screen_prefix=SP,all_original_caller_bodies_unchanged=True,mixed_MSE_upper_caller_F64_prefix_untouched=True,no_other_dtype_or_high_rank_region_changed=True,new_helper_only_bounded_F32_success_wrapper_callers=True)
 scopepin=put(O/"COMPLETE_F32_SCOPE_CALLERS_AND_UNCHANGED_GUARDS.json",enc(fixed_scope))
 progress("complete82_client14_static_limits_ABI_owners_and_callers",functions=pp["functions"],external_calls=calls(M,uu),owner05=caps["scan3920v1_05"])

 vr,vs=parent_record(M,q["v8_report"],v8,client,now,client,pp,uu,oo)
 vr["source_kind"]="frozen_static_V8_full_tree_not_actual_SOURCE_PROOF"
 cr,cs=parent_record(M,VP["actual_common4392"],common,client,now,client,pp,uu,oo)
 assert len(vr["changed_functions"])==2 and len(vr["added_functions"])==1 and not vr["client_deltas"]
 assert not cr["client_deltas"]
 inversepin=put(O/"COMPLETE82_CLIENT14_DOUBLE_PARENT_FORWARD_INVERSES.json",enc(dict(V8=vr,actual_common4392=cr,V8_summary=vs,common_summary=cs,inherited_V8_full_plan=q["v8_plan"],prior_22_parent_records_preserved_as_original_evidence_not_reexecuted=True)))
 full_delta=dict(status="PASS_STATIC_ONLY_BOUNDED_F32_L1_MSE_WHOLE_LOOP_SHARING",frozen_V8=q["v8_report"],frozen_V8_plan=q["v8_plan"],actual_common4392=VP["actual_common4392"],original_screen=q["screen"],stage=stage,whole_double_parent_inverse=inversepin,functions=pp["functions"],units=64,external_calls=calls(M,uu),final82={r:pin(b)for r,b in now.items()},client14={r:pin(b)for r,b in client.items()},unit_capacities=caps,source_summary=ss,whole_functions=artifacts,transform=gp,independent_verifier=vp,original_pure_parser=tp,original_typed_parser=ip,transform_whole_inverse=trp,effect_proof=ep,complete_scope=scopepin,static_utility_adaptation=utility,whole_4394_old_ABIs_owners_preserved=True,remaining4392_functions_whole_bytes_identical=True,unchanged_other63_units=True,all14_clients_whole_bytes_identical=True,all_original_imports_DAG_and_14_limits=True,only_new_export_and_signature=G.HELPER,no_machine_code_or_image_savings_claim=True,new_machine_image=None,current_common_prior_deficit_bytes=SR["current_common_deficit_still_bytes"],no_candidate_source_tree_written=True,no_source_admission_ancestor_gate_cold_compiler_linker_native_or_Torch_execution=True)
 dp=put(O/"STATIC_DELTA_AND_COMPLETE_SOURCE_INVERSE.json",enc(full_delta))
 progress("whole_double_parent_source_inverse_complete",source_files=82,clients=14,parent_maps=2)
 for root,rows in list(directory_watch.items()):members(root,{r for r,v in rows.items()if stat.S_ISREG(int(v["st_mode"]))})
 finish_watch();mp=put(O/"COMPLETE_DIRECTORY_MEMBERSHIP.json",enc(directory_watch));ph=put(O/"PHASES.json",enc(phases));count=len(watch);ap=put(O/"ALL_INPUTS.json",enc(watch))
 r=dict(status=full_delta["status"],controller=cp,request=qp,original_screen=q["screen"],frozen_V8=q["v8_report"],actual_common4392=VP["actual_common4392"],full_delta=dp,complete_double_parent_inverse=inversepin,transform=gp,independent_verifier=vp,whole_functions=artifacts,transform_whole_inverse=trp,effect_proof=ep,complete_scope=scopepin,static_utility_adaptation=utility,functions=pp["functions"],units=64,source_files=82,clients=14,external_calls=calls(M,uu),old_changed=2,new_helpers=1,old_ABI_owners_preserved=4394,other_old_whole_bodies_unchanged=4392,other_units_unchanged=63,owner="scan3920v1_05",owner_before=count_caps(BU)["scan3920v1_05"],owner_after=caps["scan3920v1_05"],all_original_14_limits=M.LIMITS,all_mode_values_partitioned_by_zero_not_zero=True,all_original_block_arguments_and_opaque_call_results_arbitrary=True,prefix_cases=4,original_body_cutpoints=9,helper_blocks=13,caller_routes_preserved=True,all_unused_memory_reads_retained=True,opaque_FP_and_memory_order_preserved=True,original_3_differences=["allocation requires-grad flag","actual scalar callee","record versus direct return"],static_only_no_machine_capacity_claim=True,no_source_cold_native_or_Torch=True,no_candidate_tree_written=True,all_inputs=ap,input_count=count,directory_membership=mp,phases=ph)
 rp=put(O/"REPORT.json",enc(r))
 return dict(report=rp,full_delta=dp,all_inputs=ap,functions=pp["functions"],external_calls=calls(M,uu),owner_before=r["owner_before"],owner_after=r["owner_after"],static_only=True)
try:
 result=main();print(json.dumps(dict(result=result),sort_keys=True),flush=True)
except Exception as e:
 fail=dict(status="FAIL_STATIC_L1_MSE_SHARED_LOOP_PROOF",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),completed_phases=phases,no_source_cold_native_or_Torch=True)
 fp=put(O/"FAILURE.json",enc(fail));put(O/"FAILURE_INPUTS.json",enc(watch));print(json.dumps(dict(failure=fp,error=fail["error"]),sort_keys=True),file=sys.stderr,flush=True);raise
