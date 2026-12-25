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
 original=read(q["controller_parent"]["path"],q["controller_parent"]).decode();work=original
 for e in q["controller_derivation"]:
  assert work.count(e["before"])==e["count"];work=work.replace(e["before"],e["after"])
 assert work==q["program"]
 for e in reversed(q["controller_derivation"]):
  for pos in reversed(e["after_positions"]):
   assert work[pos:pos+len(e["after"])]==e["after"]
   work=work[:pos]+e["before"]+work[pos+len(e["after"]):]
 assert work==original
 derivationpin=put(O/"CONTROLLER_TEMPLATE_COMPLETE_FORWARD_REVERSE.json",enc(dict(whole_before=original,whole_after=q["program"],edits=q["controller_derivation"],parent=q["controller_parent"],original14_limits_and_static_only_workflow_preserved=True)))
 old_guard=read(q["guard_parent"]["path"],q["guard_parent"]).decode()
 guard_work=old_guard
 for e in q["guard_derivation"]:
  assert guard_work.count(e["before"])==e["count"];guard_work=guard_work.replace(e["before"],e["after"])
 assert guard_work==q["guard_verifier"]
 for e in reversed(q["guard_derivation"]):
  assert guard_work.count(e["after"])==e["count"];guard_work=guard_work.replace(e["after"],e["before"])
 assert guard_work==old_guard
 guard_derivation=put(O/"GUARD_VERIFIER_OWNER_AND_WORDING_COMPLETE_INVERSE.json",enc(dict(whole_before=old_guard,whole_after=q["guard_verifier"],edits=q["guard_derivation"],all_guard_execution_and_partition_code_identical=True)))
 IR=j(q["intake"]);assert IR["status"]=="READONLY_CURRENT_BATCHNORM_LAYERNORM_AFFINE_TAIL_INTAKE"
 assert IR["base_plan"]==q["base_plan"]and IR["base_report"]==q["base_report"]and IR["functions"]==4396
 IS=j(IR["scope"])
 for path,e in j(IR["all_inputs"]).items():read(path,e);assert watch[path]==e
 for e in(IR["controller"],IR["request"],IR["repair_history"],IR["whole_source_boundary"]):read(e["path"],e)
 historical_scope=put(O/"ORIGINAL_COMPLETE_READONLY_INTAKE_PRESERVED.json",enc(dict(intake=q["intake"],whole_scope=IS,
  original_controller=IR["controller"],original_request=IR["request"],whole82_client14_roundtrip=IR["whole_source_boundary"],intake_template_inverse=IR["repair_history"],
  no_source_admission_or_runtime_execution=True)))
 oldrequest=read(q["request_parent"]["path"],q["request_parent"]);oq=json.loads(oldrequest)
 nq={k:v for k,v in q.items()if k!="program"}
 commonkeys=set(oq)&set(nq);diffs={k:dict(before=oq[k],after=nq[k])for k in sorted(commonkeys)if oq[k]!=nq[k]}
 removed={k:oq[k]for k in sorted(set(oq)-set(nq))};added={k:nq[k]for k in sorted(set(nq)-set(oq))}
 forward=copy.deepcopy(oq)
 for k in removed:del forward[k]
 forward.update(added)
 for k,r in diffs.items():assert forward[k]==r["before"];forward[k]=r["after"]
 assert forward==nq
 backward=copy.deepcopy(nq)
 for k in added:del backward[k]
 backward.update(removed)
 for k,r in diffs.items():assert backward[k]==r["after"];backward[k]=r["before"]
 assert backward==oq and enc(backward)==oldrequest
 request_inverse=put(O/"REQUEST_TEMPLATE_COMPLETE_FORWARD_REVERSE.json",enc(dict(parent=q["request_parent"],whole_before_utf8=oldrequest.decode(),whole_after_utf8=enc(nq).decode(),changed=diffs,removed=removed,added=added,whole_inverse_exact=True)))
 C=read(q["reused_static_controller"]["path"],q["reused_static_controller"]).decode();tree=ast.parse(C)
 names={"members","own","calls","source_bytes","checkmem","unit_callers","unit_records","count_caps","parent_record","apply_stage","reverse_stage"}
 fns={n.name:ast.get_source_segment(C,n)+"\n"for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in names}
 assert set(fns)==names
 original_apply=fns.pop("apply_stage");derived_apply=original_apply.replace("def apply_stage(","def apply_normalization_stage(",1)
 assert derived_apply.count('owner=="scan3920v1_19"')==1
 assert derived_apply.replace("def apply_normalization_stage(","def apply_stage(",1)==original_apply
 for text in list(fns.values())+[derived_apply]:exec(compile(text,"frozen-static-utility","exec"),globals())
 utility=put(O/"REUSED_STATIC_HELPERS_AND_WHOLE_ADAPTATION.json",enc(dict(original=q["reused_static_controller"],complete_functions=fns,apply_before=original_apply,apply_after=derived_apply,only_apply_function_name_changed_same_owner19_assertion_retained=True,whole_reverse_exact=True)))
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
 parser_before=Iraw.decode();old_type="(mutbuf|u64|bool|f32|f64)";new_type="(readbuf|mutbuf|u64|bool|f32|f64)"
 assert parser_before.count(old_type)==1;parser_after=parser_before.replace(old_type,new_type,1)
 assert parser_after.replace(new_type,old_type,1)==parser_before
 parser_pin=put(O/"READBUF_TYPED_PARSER.py",parser_after.encode())
 parser_inverse=put(O/"TYPED_PARSER_READBUF_COMPLETE_INVERSE.json",enc(dict(whole_before=parser_before,whole_after=parser_after,before=old_type,after=new_type,all_CFG_SSA_dominance_and_other_types_unchanged=True)))
 T=pure_module(Traw.decode(),"original_six_stage_parser");I=pure_module(parser_after,"typed_parser_readbuf_extension")
 gp=put(O/"TRANSFORM.py",q["transform"].encode());vp=put(O/"INDEPENDENT_VERIFIER.py",q["verifier"].encode());gsp=put(O/"INDEPENDENT_GUARD_VERIFIER.py",q["guard_verifier"].encode())
 G=pure_module(q["transform"],"normalization_affine_tail_sharing_transform");V=pure_module(q["verifier"],"independent_normalization_affine_bisimulation");GV=pure_module(q["guard_verifier"],"independent_self_guard_partitions")
 Eraw=read(q["symbolic_segment_engine"]["path"],q["symbolic_segment_engine"])
 eup=put(O/"SYMBOLIC_TYPED_SEGMENT_ENGINE.py",Eraw);E=pure_module(Eraw.decode(),"original_independent_typed_segment_engine")
 original_scope={};context_rows={};before={}
 for group in("selected","guards"):
  for n,row in IS[group].items():
   b=read(row["file"]["path"],row["file"]);assert b==BP["definitions"][n]and BO[n]==row["owner"]and repr(BP["signatures"][n])==row["ABI"]and b.decode()==row["whole_body"]
   original_scope[n]=dict(row,whole_body=b.decode())
 for n in G.NAMES:
  row=IS["selected"][n];b=BP["definitions"][n];assert BO[n]=="scan3920v1_19"
  assert IR["selected"][n]["file"]==row["file"]
  actual=M.parse_source(common[RR])["definitions"][n];ctx=P["whole_actual_common_to_final_inverse"]["changed_functions"].get(n)
  if actual==b:assert ctx is None
  else:assert ctx["whole_before"].encode()==actual and ctx["whole_after"].encode()==b
  assert ctx==row["existing_context"]
  context_rows[n]=dict(whole_actual_common=actual.decode(),whole_frozen_4396=b.decode(),existing_complete_context=ctx,whole_identity=actual==b,original_complete_map_forward_and_inverse_replayed=True,inherited_context_qualification_not_replaced_by_new_transform=True)
  before[n]=b.decode()
 original_scope_pin=put(O/"COMPLETE_ORIGINAL_SCOPE_BODIES.json",enc(original_scope))
 contextpin=put(O/"EXISTING_COMMON_TO_FROZEN_TYPED_CONTEXT_REPLAY.json",enc(context_rows))
 after,helper,transform_record=G.transform(I,before)
 HP=M.parse_source(base[RR]+helper.encode());assert HP["functions"]==BP["functions"]+1 and set(HP["definitions"])==set(BP["definitions"])|{G.HELPER}
 sigs=dict(BP["signatures"]);assert G.HELPER not in sigs;sigs[G.HELPER]=HP["signatures"][G.HELPER]
 effect=V.verify(I,E,G,before,after,helper,sigs)
 ep=put(O/"WHOLE_TYPED_OPAQUE_NORMALIZATION_AFFINE_BISIMULATION.json",enc(effect));trp=put(O/"TRANSFORM_AND_COMPLETE_WHOLE_INVERSE.json",enc(transform_record))
 artifacts=dict(before={},after={},new={})
 for n in G.NAMES:
  artifacts["before"][n]=put(O/"functions"/"before"/(n+".hepta"),before[n].encode())
  artifacts["after"][n]=put(O/"functions"/"after"/(n+".hepta"),after[n].encode())
 artifacts["new"][G.HELPER]=put(O/"functions"/"new"/(G.HELPER+".hepta"),helper.encode())
 guard_names=("valid","valid_f32","terror","tensor_dtype","rankn_previous_valid","dptr","f64selection_state_word_v1","r43_local_getw_alpha_f64_partition_r39_v1","r43_local_getw_scan3920v1_19","vector_shape")
 bodies={n:BP["definitions"][n].decode()for n in guard_names}
 for n,text in bodies.items():put(O/"functions"/"guards"/(n+".hepta"),text.encode())
 scopeproof=GV.verify(I,E,bodies,sigs);sgp=put(O/"SELF_F32_RANK0_TO4_COMPLETE_GUARD_PROOF.json",enc(scopeproof))
 vectorproof=V.vector_shape_proof(I,E,bodies["vector_shape"],sigs)
 vectorpin=put(O/"COMPLETE_VECTOR_SHAPE_ALL_U64_GUARD_PROOF.json",enc(vectorproof))
 progress("two_modes_complete_typed_opaque_effect_and_self_guard_proofs",old_functions=2,new_helpers=1,cutpoints=effect["original_tail_cutpoints"],helper_blocks=effect["helper_blocks"],input_guard_partitions=2,rank_partitions_per_wrapper=2,vector_shape_partitions=8,full_guard_partitions=14)
 changes={n:dict(before=before[n].encode(),after=after[n].encode(),owner="scan3920v1_19")for n in G.NAMES}
 now,pp,uu,ss,oo,stage=apply_normalization_stage(M,base,client,"self_guarded_normalization_affine_tail_sharing",changes,{G.HELPER:dict(body=helper.encode(),owner="scan3920v1_19")},[ep,trp,sgp,vectorpin])
 assert pp["functions"]==4397 and len(uu)==64 and reverse_stage(now,stage)==base
 assert {n for n,b in BP["definitions"].items()if pp["definitions"][n]!=b}==set(G.NAMES)
 assert set(pp["definitions"])==set(BP["definitions"])|{G.HELPER}
 for n,b in BP["definitions"].items():
  assert pp["signatures"][n]==BP["signatures"][n]and oo[n]==BO[n]
  if n not in G.NAMES:assert pp["definitions"][n]==b
 caps=count_caps(uu);original_units=unit_records(BU);current_units=unit_records(uu)
 assert caps["scan3920v1_19"]["signatures"]==count_caps(BU)["scan3920v1_19"]["signatures"]+1
 assert sum(current_units[n][1]==r[1]for n,r in original_units.items())==63
 assert all(current_units[n][1]==r[1]for n,r in original_units.items()if n!="scan3920v1_19")
 assert q["limits"]==M.LIMITS and client==bc and {r:pin(b)for r,b in client.items()}==P["clients14"]
 full_callers={};fixed_wholes={}
 for n in G.NAMES:
  old=unit_callers(M,BU,n);new=unit_callers(M,uu,n);assert old==new
  expected=IS["selected"][n]["actual_callers"];assert set(old)==set(expected)
  records={}
  for key,row in old.items():
   owner,fn=key.split("::",1);bd=original_units[owner][2]["definitions"][fn];r=expected[key]
   assert row==r and pin(bd)==r["whole"]
   f=IS["callers"][key]["file"];assert read(f["path"],f)==bd==current_units[owner][2]["definitions"][fn]
   cf=put(O/"functions"/"callers"/(owner+"--"+fn+".hepta"),bd)if key not in fixed_wholes else fixed_wholes[key]["file"]
   records[key]=dict(row,file=cf,whole_body=bd.decode(),all_bytes_unchanged=True);fixed_wholes[key]=records[key]
  full_callers[n]=dict(before=old,after=new,complete_actual_callers=records)
 hc=unit_callers(M,uu,G.HELPER)
 assert set(hc)=={"scan3920v1_19::"+n for n in G.NAMES}and all(r["call_count"]==1 for r in hc.values())
 full_callers[G.HELPER]=dict(before={},after=hc,only_fixed_zero_one_wrappers_after_self_F32_input_and_original_vector_shape_guards=True)
 for n,text in bodies.items():
  b=text.encode();assert pp["definitions"][n]==b
  fixed_wholes[n]=dict(owner=BO[n],typed_ABI=repr(BP["signatures"][n]),pin=pin(b),whole_body=text)
 opaque={}
 opaque_names=set(t.decode()for n in G.NAMES for t in M.CALL.findall(BP["definitions"][n]))|{"resize_inplace_geometry_admit_v1","capacity_f32_elu_celu_gelu_forward_r46_v1","gather","typed_index_select_previous","native_f32_nan_to_num","native_f32_prelu"}
 for n in sorted(opaque_names):
  assert pp["definitions"][n]==BP["definitions"][n]
  opaque[n]=dict(pin=pin(BP["definitions"][n]),owner=BO[n],typed_ABI=repr(BP["signatures"][n]),whole_bytes_unchanged=True,not_expanded_or_executed=True)
 assert all(pp["definitions"][n]==BP["definitions"][n]for n in("reduce","mse_reduce_order_sum","l1loss3595_binary","mse3608_raw_binary","l1loss3595_reduce","mse_reduce_order_tensor","half_neg_previous_unary","native_softmin_protocol_nograd_neg"))
 fixed_scope=dict(existing_common_to_frozen_context=contextpin,self_guard_proof=sgp,vector_shape_guard_proof=vectorpin,whole_existing_guards_and_callers=fixed_wholes,complete_actual_callers=full_callers,
  opaque_unchanged_boundaries=opaque,exact_arbitrary_prefix={n:effect["functions"][n]["prefix_guard"]for n in G.NAMES},
  all_original_caller_bodies_unchanged=True,mixed_upper_dispatcher_entire_bytes_unchanged=True,
  original_validation_eps_mean_variance_affine_view_math_layout_and_error_order_preserved=True,no_generic_F64_geometry_or_high_rank_implementation_changed=True,
  raw_getw_functions_bound_by_true_owner_and_whole_bytes_no_alias_replacement=True,new_helper_only_self_bounded_F32_success_callers=True,
  layernorm_affine_vectors_remain_direct_and_BatchNorm_vectors_keep_original_channel_view_calls=True)
 scopepin=put(O/"COMPLETE_SELF_F32_SCOPE_CALLERS_AND_UNCHANGED_BOUNDARIES.json",enc(fixed_scope))
 protected={}
 for n in("classnll3410_backward_check","layernorm_dispatch_saved_failure_r46_v1","nll_saved_failure_owner32_r46_v1","nll_saved_metadata32_r46_v1","nll_saved_weight_metadata32_r46_v1","publicinspect_typed_body_v1"):
  assert pp["definitions"][n]==BP["definitions"][n]
  protected[n]=dict(owner=BO[n],ABI=repr(BP["signatures"][n]),whole=pin(BP["definitions"][n]))
 protectedpin=put(O/"PRESERVED_SIX_NLL_COMPONENTS_AND_CLIENT14.json",enc(dict(components=protected,client14={r:dict(pin=pin(b),whole_utf8=b.decode())for r,b in client.items()},all_whole_bytes_unchanged=True)))
 progress("complete82_client14_ABI_owner_import_DAG_and_14_resource_limits",functions=pp["functions"],external_calls=calls(M,uu),owner19=caps["scan3920v1_19"])
 pr,ps=parent_record(M,q["base_report"],base,client,now,client,pp,uu,oo);pr["source_kind"]="frozen_static_V8_NLL4396_not_actual_SOURCE_PROOF"
 cr,cs=parent_record(M,P["actual_common4392"],common,client,now,client,pp,uu,oo)
 assert len(pr["changed_functions"])==2 and len(pr["added_functions"])==1 and not pr["client_deltas"]and not cr["client_deltas"]
 inversepin=put(O/"COMPLETE82_CLIENT14_DOUBLE_PARENT_FORWARD_INVERSES.json",enc(dict(frozen_V8_NLL4396=pr,actual_common4392=cr,base_summary=ps,common_summary=cs,inherited_complete_plan=q["base_plan"],prior_static_and_actual_parent_maps_preserved_not_reexecuted=True)))
 full_delta=dict(status="PASS_STATIC_ONLY_SELF_GUARDED_F32_NORMALIZATION_AFFINE_TAIL_SHARING",base=q["base_report"],base_plan=q["base_plan"],actual_common4392=P["actual_common4392"],original_intake=q["intake"],
  stage=stage,whole_double_parent_inverse=inversepin,functions=pp["functions"],units=64,external_calls=calls(M,uu),
  final82={r:pin(b)for r,b in now.items()},client14={r:pin(b)for r,b in client.items()},unit_capacities=caps,source_summary=ss,
  whole_functions=artifacts,transform=gp,independent_verifier=vp,independent_guard_verifier=gsp,original_transform=tp,original_typed_parser=ip,typed_parser_readbuf=parser_pin,typed_parser_whole_inverse=parser_inverse,
  controller_template_inverse=derivationpin,request_template_inverse=request_inverse,guard_verifier_wording_inverse=guard_derivation,transform_whole_inverse=trp,effect_proof=ep,self_guard_proof=sgp,vector_shape_guard_proof=vectorpin,complete_scope=scopepin,preserved_public_components=protectedpin,static_utility_adaptation=utility,symbolic_segment_engine=eup,original_scope=original_scope_pin,original_intake_history=historical_scope,
  whole4396_old_ABIs_owners_preserved=True,remaining4394_functions_whole_bytes_identical=True,other63_units_whole_bytes_identical=True,
  all14_clients_whole_bytes_identical=True,all_original_imports_DAG_and14_limits_preserved=True,only_new_same_owner_export_and_signature=G.HELPER,
  no_machine_code_or_image_savings_claim=True,new_machine_image=None,current_common_prior_deficit_bytes=P["retained_V8_existing_capacity_deficit_bytes"],
  no_candidate_source_tree_written=True,no_source_admission_ancestor_gate_cold_compiler_linker_native_or_Torch_execution=True)
 dp=put(O/"STATIC_DELTA_AND_COMPLETE_SOURCE_INVERSE.json",enc(full_delta))
 progress("two_parent_complete_source_and_client_inverse_complete",source_files=82,clients=14,parent_maps=2)
 for root,rows in list(directory_watch.items()):members(root,{r for r,v in rows.items()if stat.S_ISREG(int(v["st_mode"]))})
 finish_watch();mp=put(O/"COMPLETE_DIRECTORY_MEMBERSHIP.json",enc(directory_watch));ph=put(O/"PHASES.json",enc(phases));count=len(watch);ap=put(O/"ALL_INPUTS.json",enc(watch))
 r=dict(status=full_delta["status"],controller=cp,request=qp,original_intake=q["intake"],base=q["base_report"],base_plan=q["base_plan"],
  full_delta=dp,complete_double_parent_inverse=inversepin,typed_parser_readbuf=parser_pin,typed_parser_whole_inverse=parser_inverse,transform=gp,independent_verifier=vp,independent_guard_verifier=gsp,whole_functions=artifacts,
  controller_template_inverse=derivationpin,request_template_inverse=request_inverse,guard_verifier_wording_inverse=guard_derivation,transform_whole_inverse=trp,effect_proof=ep,self_guard_proof=sgp,vector_shape_guard_proof=vectorpin,complete_scope=scopepin,preserved_public_components=protectedpin,static_utility_adaptation=utility,symbolic_segment_engine=eup,original_scope=original_scope_pin,original_intake_history=historical_scope,
  functions=pp["functions"],units=64,source_files=82,clients=14,external_calls=calls(M,uu),old_changed=2,new_helpers=1,old_ABIs_owners_preserved=4396,
  other_old_whole_bodies_unchanged=4394,other_units_unchanged=63,owner="scan3920v1_19",owner_before=count_caps(BU)["scan3920v1_19"],owner_after=caps["scan3920v1_19"],
  all_original14_limits=M.LIMITS,mode_all_u64_zero_nonzero=True,original_block_arguments_and_opaque_results_arbitrary=True,
  prefix_cases_per_wrapper={G.NAMES[0]:2,G.NAMES[1]:2},input_rank_partitions_per_wrapper=2,vector_shape_partitions=8,original_body_cutpoints=effect["original_tail_cutpoints"],helper_blocks=effect["helper_blocks"],mode_same_arbitrary_value_carried_on_each_edge=True,
  caller_routes_and_F32_rank0_to4_self_guards_preserved=True,all_original_state_read_write_record_and_error_order_preserved=True,
  original_epsilon_tensor_variance_shift_sqrt_divide_affine_and_layout_call_order_preserved=True,no_source_cold_native_or_Torch=True,no_candidate_tree_written=True,no_machine_capacity_claim=True,
  all_inputs=ap,input_count=count,directory_membership=mp,phases=ph)
 rp=put(O/"REPORT.json",enc(r))
 return dict(report=rp,full_delta=dp,all_inputs=ap,effect_proof=ep,self_guard_proof=sgp,functions=pp["functions"],external_calls=calls(M,uu),owner_before=r["owner_before"],owner_after=r["owner_after"],static_only=True)
try:
 result=main();print(json.dumps(dict(result=result),sort_keys=True),flush=True)
except Exception as e:
 fail=dict(status="FAIL_STATIC_NORMALIZATION_AFFINE_TAIL_SHARING_PROOF",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),completed_phases=phases,no_source_cold_native_or_Torch=True)
 fp=put(O/"FAILURE.json",enc(fail));put(O/"FAILURE_INPUTS.json",enc(watch));print(json.dumps(dict(failure=fp,error=fail["error"]),sort_keys=True),file=sys.stderr,flush=True);raise
