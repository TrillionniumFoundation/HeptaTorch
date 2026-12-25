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
 if event=="open":
  path,mode,flags=args
  writing=(isinstance(mode,str)and any(c in mode for c in"wax+"))or isinstance(flags,int)and bool(flags&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND))
  if writing:assert isinstance(path,(str,bytes,os.PathLike))and Path(path).absolute().is_relative_to(O)
 if event in("os.mkdir","os.remove","os.rmdir","os.chmod","os.chown","os.utime","os.truncate"):assert Path(args[0]).absolute().is_relative_to(O)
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
 repair=q["reviewer_repair"];old=read(repair["before_controller"]["path"],repair["before_controller"]).decode();work=old
 for edit in repair["edits"]:assert work.count(edit["before"])==1;work=work.replace(edit["before"],edit["after"],1)
 assert work==q["program"]
 for edit in reversed(repair["edits"]):assert work.count(edit["after"])==1;work=work.replace(edit["after"],edit["before"],1)
 assert work==old
 previous=j(repair["before_request"]);current={k:v for k,v in q.items()if k!="program"}
 restored={k:v for k,v in current.items()if k not in("reviewer_repair","existing_context")};restored["output"]=previous["output"];assert restored==previous
 failure=j(repair["failure"]);assert failure["status"]=="FAIL_STATIC_LOSS_REDUCTION_SHARING_PROOF"
 repairpin=put(O/"CONTROLLER_AND_REQUEST_COMPLETE_REPAIR_INVERSE.json",enc(dict(whole_before=old,whole_after=q["program"],edits=repair["edits"],original_request=previous,current_request=current,original_failure=repair["failure"],transform_and_both_verifiers_unchanged=True)))
 SR=j(q["screen"]);IR=j(q["intake"])
 assert SR["status"]=="READONLY_SELF_GUARDED_F32_LOOP_SCREEN_SCOPE_NOT_YET_QUALIFIED"
 assert IR["status"]=="READONLY_LOSS_REDUCTION_PAIR_AND_SELF_GUARD_INTAKE"
 assert SR["base_plan"]==IR["base"]==q["base_plan"]
 for report in(SR,IR):
  for path,e in j(report["all_inputs"]).items():read(path,e);assert watch[path]==e
 for e in(q["screen_controller"],q["screen_request"],q["intake_controller"],q["intake_request"]):read(e["path"],e)
 C=read(q["reused_static_controller"]["path"],q["reused_static_controller"]).decode();tree=ast.parse(C)
 names={"members","own","calls","source_bytes","checkmem","unit_callers","unit_records","count_caps","parent_record","apply_stage","reverse_stage"}
 fns={n.name:ast.get_source_segment(C,n)+"\n"for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in names}
 assert set(fns)==names
 original_apply=fns.pop("apply_stage");derived_apply=original_apply.replace("def apply_stage(","def apply_reduce_stage(",1)
 assert derived_apply.count('owner=="scan3920v1_19"')==1
 derived_apply=derived_apply.replace('owner=="scan3920v1_19"','owner=="scan3920v1_05"',1)
 assert derived_apply.replace("def apply_reduce_stage(","def apply_stage(",1).replace('owner=="scan3920v1_05"','owner=="scan3920v1_19"',1)==original_apply
 for text in list(fns.values())+[derived_apply]:exec(compile(text,"frozen-static-utility","exec"),globals())
 utility=put(O/"REUSED_STATIC_HELPERS_AND_WHOLE_ADAPTATION.json",enc(dict(original=q["reused_static_controller"],complete_functions=fns,apply_before=original_apply,apply_after=derived_apply,only_apply_name_and_same_owner05_limit_changed=True,whole_reverse_exact=True)))
 P=j(q["base_plan"]);PR=j(q["base_report"]);VP=j(P["frozen_V8_plan"])
 assert P["status"]==PR["status"]=="PASS_STATIC_ONLY_V8_NEXT23_SIX_DIMENSIONS_SAVED_ORDERED_PREVIEW"
 assert P["functions"]==4396 and P["no_candidate_source_tree_written"]
 frame=read(VP["original_framing_functions"]["path"],VP["original_framing_functions"]);ft=ast.parse(frame)
 assert all(isinstance(n,ast.FunctionDef)for n in ft.body)
 assert {n.name for n in ft.body}=={"frame","render","source_frames","mapped_forward","mapped_inverse"}
 exec(compile(frame,"frozen-whole-frames","exec"),globals())
 CS,common,client=source_bytes(P["actual_common4392"]);assert pin(common[BR])==q["builder"]
 M=types.ModuleType("fixed_parser_only");M.__file__=str(Path(CS["candidate"])/BR);exec(compile(common[BR],M.__file__,"exec"),M.__dict__)
 base,bc,defs=mapped_forward(M,common,client,P["whole_actual_common_to_final_inverse"],RR,PRE)
 assert bc==client and {r:pin(b)for r,b in base.items()}==P["final82"]and {r:pin(b)for r,b in client.items()}==P["clients14"]
 back,backc,backdefs=mapped_inverse(M,base,client,P["whole_actual_common_to_final_inverse"],RR,PRE)
 assert back==common and backc==client
 BP,BU,BS,BO=checkmem(M,base,"frozen-v8-nll4396");assert BP["functions"]==4396 and calls(M,BU)==24165 and defs==BP["definitions"]
 assert len(M.LIMITS)==14 and M.LIMITS==q["limits"]==CS["limits"]
 progress("frozen_V8_NLL4396_complete82_client14_and_actual_common4392_whole_roundtrip",functions=4396,external_calls=24165)
 Traw=read(q["original_transform"]["path"],q["original_transform"]);Iraw=read(q["original_typed_parser"]["path"],q["original_typed_parser"])
 tp=put(O/"ORIGINAL_TRANSFORM.py",Traw);ip=put(O/"ORIGINAL_TYPED_PARSER.py",Iraw)
 T=pure_module(Traw.decode(),"original_six_stage_parser");I=pure_module(Iraw.decode(),"original_independent_typed_parser")
 gp=put(O/"TRANSFORM.py",q["transform"].encode());vp=put(O/"INDEPENDENT_VERIFIER.py",q["verifier"].encode());gsp=put(O/"INDEPENDENT_GUARD_VERIFIER.py",q["guard_verifier"].encode())
 G=pure_module(q["transform"],"new_reduction_sharing_transform");V=pure_module(q["verifier"],"independent_reduction_bisimulation");GV=pure_module(q["guard_verifier"],"independent_self_guard_partitions")
 context=j(q["existing_context"]);assert context["status"]=="PASS_EXACT_EXISTING_COMMON_TO_FROZEN_REDUCTION_CONTEXT";context_replays={}
 before={}
 for n in G.NAMES:
  row=IR["rows"][n];e=row["file"];b=read(e["path"],e)
  assert b==BP["definitions"][n]and BO[n]==row["owner"]=="scan3920v1_05"
  assert repr(BP["signatures"][n])==row["ABI"]and SR["candidates"][n]["pin"]==pin(b)
  actual=M.parse_source(common[RR])["definitions"][n];row=context["whole_rows"][n]
  assert read(row["common"]["path"],row["common"])==actual and read(row["frozen"]["path"],row["frozen"])==b
  ctx=P["whole_actual_common_to_final_inverse"]["changed_functions"].get(n)
  assert row["whole_context"]==ctx and ctx["whole_before"].encode()==actual and ctx["whole_after"].encode()==b
  assert row["frozen_V8_original_change"]==VP["common_changed_functions"][n]
  projected,prior_effect=T.full_local_cfg_projection(actual.decode());assert projected.encode()==b
  context_replays[n]=dict(whole_actual_common=actual.decode(),whole_frozen_before=b.decode(),original_whole_context=ctx,prior_frozen_V8_change=row["frozen_V8_original_change"],original_six_stage_effect_recomputed=prior_effect)
  before[n]=b.decode()
 contextpin=put(O/"EXISTING_COMMON_TO_FROZEN_TYPED_CONTEXT_REPLAY.json",enc(dict(original=q["existing_context"],full_replayed_context=context_replays,original_failure=repair["failure"],whole_controller_request_inverse=repairpin)))
 after,helper,transform_record=G.transform(T,before)
 HP=M.parse_source(base[RR]+helper.encode());assert HP["functions"]==BP["functions"]+1 and set(HP["definitions"])==set(BP["definitions"])|{G.HELPER}
 sigs=dict(BP["signatures"]);assert G.HELPER not in sigs;sigs[G.HELPER]=HP["signatures"][G.HELPER]
 effect=V.verify(I,T,G,before,after,helper,sigs)
 ep=put(O/"WHOLE_TYPED_OPAQUE_REDUCTION_BISIMULATION.json",enc(effect));trp=put(O/"TRANSFORM_AND_COMPLETE_WHOLE_INVERSE.json",enc(transform_record))
 artifacts=dict(before={},after={},new={})
 for n in G.NAMES:
  artifacts["before"][n]=put(O/"functions"/"before"/(n+".hepta"),before[n].encode())
  artifacts["after"][n]=put(O/"functions"/"after"/(n+".hepta"),after[n].encode())
 artifacts["new"][G.HELPER]=put(O/"functions"/"new"/(G.HELPER+".hepta"),helper.encode())
 bodies={}
 for n,row in IR["rows"].items():
  if n not in G.NAMES:
   b=read(row["file"]["path"],row["file"]);assert BP["definitions"][n]==b and BO[n]==row["owner"]
   bodies[n]=b.decode()
 scopeproof=GV.verify(I,V,bodies,sigs);sgp=put(O/"SELF_F32_RANK0_TO4_COMPLETE_GUARD_PROOF.json",enc(scopeproof))
 progress("two_modes_complete_typed_opaque_effect_and_self_guard_proofs",old_functions=2,new_helpers=1,cutpoints=17,helper_blocks=10,prefix_partitions=6,full_guard_partitions=14)
 changes={n:dict(before=before[n].encode(),after=after[n].encode(),owner="scan3920v1_05")for n in G.NAMES}
 now,pp,uu,ss,oo,stage=apply_reduce_stage(M,base,client,"self_guarded_loss_reduction_sharing",changes,{G.HELPER:dict(body=helper.encode(),owner="scan3920v1_05")},[ep,trp,sgp])
 assert pp["functions"]==4397 and len(uu)==64 and reverse_stage(now,stage)==base
 assert {n for n,b in BP["definitions"].items()if pp["definitions"][n]!=b}==set(G.NAMES)
 assert set(pp["definitions"])==set(BP["definitions"])|{G.HELPER}
 for n,b in BP["definitions"].items():
  assert pp["signatures"][n]==BP["signatures"][n]and oo[n]==BO[n]
  if n not in G.NAMES:assert pp["definitions"][n]==b
 caps=count_caps(uu);original_units=unit_records(BU);current_units=unit_records(uu)
 assert caps["scan3920v1_05"]["signatures"]==count_caps(BU)["scan3920v1_05"]["signatures"]+1
 assert sum(current_units[n][1]==r[1]for n,r in original_units.items())==63
 assert all(current_units[n][1]==r[1]for n,r in original_units.items()if n!="scan3920v1_05")
 assert q["limits"]==M.LIMITS and client==bc and {r:pin(b)for r,b in client.items()}==P["clients14"]
 full_callers={};fixed_wholes={}
 for n in G.NAMES:
  old=unit_callers(M,BU,n);new=unit_callers(M,uu,n);assert old==new
  expected={r["owner"]+"::"+r["name"]:r for r in IR["rows"][n]["callers"]};assert set(old)==set(expected)
  records={}
  for key,row in old.items():
   owner,fn=key.split("::",1);bd=original_units[owner][2]["definitions"][fn];r=expected[key]
   assert row["call_count"]==r["call_count"]and row["typed_ABI"]==r["ABI"]and pin(bd)==r["pin"]
   assert read(IR["rows"][fn]["file"]["path"],IR["rows"][fn]["file"])==bd==current_units[owner][2]["definitions"][fn]
   records[key]=dict(row,whole_body=bd.decode(),all_bytes_unchanged=True)
  full_callers[n]=dict(before=old,after=new,complete_actual_callers=records)
 hc=unit_callers(M,uu,G.HELPER)
 assert set(hc)=={"scan3920v1_05::"+n for n in G.NAMES}and all(r["call_count"]==1 for r in hc.values())
 full_callers[G.HELPER]=dict(before={},after=hc,only_fixed_zero_one_wrappers_after_self_F32_and_op_guards=True)
 for n,text in bodies.items():
  b=text.encode();assert pp["definitions"][n]==b
  fixed_wholes[n]=dict(owner=BO[n],typed_ABI=repr(BP["signatures"][n]),pin=pin(b),whole_body=text)
 opaque={}
 for n,row in IR["opaque_unchanged_boundaries"].items():
  assert pin(BP["definitions"][n])==row["pin"]and BO[n]==row["owner"]and repr(BP["signatures"][n])==row["ABI"]
  assert pp["definitions"][n]==BP["definitions"][n]
  opaque[n]=dict(row,whole_bytes_unchanged=True,not_expanded_or_executed=True)
 assert all(pp["definitions"][n]==BP["definitions"][n]for n in("reduce","mse_reduce_order_sum","l1loss3595_binary","mse3608_raw_binary"))
 for n in("is_dense","fromu","native_softmax_exact_add","native_softmax_exact_div","put4","tget","tnew","record"):
  assert pp["definitions"][n]==BP["definitions"][n]
  opaque[n]=dict(pin=pin(BP["definitions"][n]),owner=BO[n],typed_ABI=repr(BP["signatures"][n]),whole_bytes_unchanged=True,not_expanded_or_executed=True)
 fixed_scope=dict(existing_common_to_frozen_context=contextpin,self_guard_proof=sgp,whole_existing_guards_and_callers=fixed_wholes,complete_actual_callers=full_callers,
  opaque_unchanged_boundaries=opaque,exact_arbitrary_prefix=effect["functions"][G.NAMES[0]]["arbitrary_zero_nonzero_prefix_cases"],
  all_original_caller_bodies_unchanged=True,mixed_MSE_upper_caller_F64_prefix_entire_bytes_unchanged=True,
  original_MSE_dense_b6_calls_and_mse_ordered_block_whole_preserved=True,no_generic_F64_geometry_or_high_rank_implementation_changed=True,
  raw_getw_functions_bound_by_true_owner_and_whole_bytes_no_alias_replacement=True,new_helper_only_self_bounded_F32_success_callers=True)
 scopepin=put(O/"COMPLETE_SELF_F32_SCOPE_CALLERS_AND_UNCHANGED_BOUNDARIES.json",enc(fixed_scope))
 protected={}
 for n in("classnll3410_backward_check","layernorm_dispatch_saved_failure_r46_v1","nll_saved_failure_owner32_r46_v1","nll_saved_metadata32_r46_v1","nll_saved_weight_metadata32_r46_v1","publicinspect_typed_body_v1"):
  assert pp["definitions"][n]==BP["definitions"][n]
  protected[n]=dict(owner=BO[n],ABI=repr(BP["signatures"][n]),whole=pin(BP["definitions"][n]))
 protectedpin=put(O/"PRESERVED_SIX_NLL_COMPONENTS_AND_CLIENT14.json",enc(dict(components=protected,client14={r:dict(pin=pin(b),whole_utf8=b.decode())for r,b in client.items()},all_whole_bytes_unchanged=True)))
 progress("complete82_client14_ABI_owner_import_DAG_and_14_resource_limits",functions=pp["functions"],external_calls=calls(M,uu),owner05=caps["scan3920v1_05"])
 pr,ps=parent_record(M,q["base_report"],base,client,now,client,pp,uu,oo);pr["source_kind"]="frozen_static_V8_NLL4396_not_actual_SOURCE_PROOF"
 cr,cs=parent_record(M,P["actual_common4392"],common,client,now,client,pp,uu,oo)
 assert len(pr["changed_functions"])==2 and len(pr["added_functions"])==1 and not pr["client_deltas"]and not cr["client_deltas"]
 inversepin=put(O/"COMPLETE82_CLIENT14_DOUBLE_PARENT_FORWARD_INVERSES.json",enc(dict(frozen_V8_NLL4396=pr,actual_common4392=cr,base_summary=ps,common_summary=cs,inherited_complete_plan=q["base_plan"],prior_static_and_actual_parent_maps_preserved_not_reexecuted=True)))
 full_delta=dict(status="PASS_STATIC_ONLY_SELF_GUARDED_F32_LOSS_REDUCTION_WHOLE_LOOP_SHARING",base=q["base_report"],base_plan=q["base_plan"],actual_common4392=P["actual_common4392"],original_screen=q["screen"],original_intake=q["intake"],
  stage=stage,whole_double_parent_inverse=inversepin,functions=pp["functions"],units=64,external_calls=calls(M,uu),
  final82={r:pin(b)for r,b in now.items()},client14={r:pin(b)for r,b in client.items()},unit_capacities=caps,source_summary=ss,
  whole_functions=artifacts,transform=gp,independent_verifier=vp,independent_guard_verifier=gsp,original_transform=tp,original_typed_parser=ip,
  transform_whole_inverse=trp,effect_proof=ep,self_guard_proof=sgp,complete_scope=scopepin,preserved_public_components=protectedpin,static_utility_adaptation=utility,
  whole4396_old_ABIs_owners_preserved=True,remaining4394_functions_whole_bytes_identical=True,other63_units_whole_bytes_identical=True,
  all14_clients_whole_bytes_identical=True,all_original_imports_DAG_and14_limits_preserved=True,only_new_same_owner_export_and_signature=G.HELPER,
  no_machine_code_or_image_savings_claim=True,new_machine_image=None,current_common_prior_deficit_bytes=P["retained_V8_existing_capacity_deficit_bytes"],
  no_candidate_source_tree_written=True,no_source_admission_ancestor_gate_cold_compiler_linker_native_or_Torch_execution=True)
 dp=put(O/"STATIC_DELTA_AND_COMPLETE_SOURCE_INVERSE.json",enc(full_delta))
 progress("two_parent_complete_source_and_client_inverse_complete",source_files=82,clients=14,parent_maps=2)
 for root,rows in list(directory_watch.items()):members(root,{r for r,v in rows.items()if stat.S_ISREG(int(v["st_mode"]))})
 finish_watch();mp=put(O/"COMPLETE_DIRECTORY_MEMBERSHIP.json",enc(directory_watch));ph=put(O/"PHASES.json",enc(phases));count=len(watch);ap=put(O/"ALL_INPUTS.json",enc(watch))
 r=dict(status=full_delta["status"],controller=cp,request=qp,original_screen=q["screen"],original_intake=q["intake"],base=q["base_report"],base_plan=q["base_plan"],
  full_delta=dp,complete_double_parent_inverse=inversepin,existing_context_replay=contextpin,controller_request_repair=repairpin,transform=gp,independent_verifier=vp,independent_guard_verifier=gsp,whole_functions=artifacts,
  transform_whole_inverse=trp,effect_proof=ep,self_guard_proof=sgp,complete_scope=scopepin,preserved_public_components=protectedpin,static_utility_adaptation=utility,
  functions=pp["functions"],units=64,source_files=82,clients=14,external_calls=calls(M,uu),old_changed=2,new_helpers=1,old_ABIs_owners_preserved=4396,
  other_old_whole_bodies_unchanged=4394,other_units_unchanged=63,owner="scan3920v1_05",owner_before=count_caps(BU)["scan3920v1_05"],owner_after=caps["scan3920v1_05"],
  all_original14_limits=M.LIMITS,mode_all_u64_zero_nonzero=True,original_block_arguments_and_opaque_results_arbitrary=True,
  prefix_cases_per_wrapper=6,original_body_cutpoints=17,helper_blocks=10,mode_not_carried_in_loop=True,
  caller_routes_and_F32_rank0_to4_self_guards_preserved=True,all_original_memory_reads_FP_add_div_and_record_order_preserved=True,
  original_MSE_dense_branch_and_sum_callee_unchanged=True,no_source_cold_native_or_Torch=True,no_candidate_tree_written=True,no_machine_capacity_claim=True,
  all_inputs=ap,input_count=count,directory_membership=mp,phases=ph)
 rp=put(O/"REPORT.json",enc(r))
 return dict(report=rp,full_delta=dp,all_inputs=ap,effect_proof=ep,self_guard_proof=sgp,functions=pp["functions"],external_calls=calls(M,uu),owner_before=r["owner_before"],owner_after=r["owner_after"],static_only=True)
try:
 result=main();print(json.dumps(dict(result=result),sort_keys=True),flush=True)
except Exception as e:
 fail=dict(status="FAIL_STATIC_LOSS_REDUCTION_SHARING_PROOF",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),completed_phases=phases,no_source_cold_native_or_Torch=True)
 fp=put(O/"FAILURE.json",enc(fail));put(O/"FAILURE_INPUTS.json",enc(watch));print(json.dumps(dict(failure=fp,error=fail["error"]),sort_keys=True),file=sys.stderr,flush=True);raise
