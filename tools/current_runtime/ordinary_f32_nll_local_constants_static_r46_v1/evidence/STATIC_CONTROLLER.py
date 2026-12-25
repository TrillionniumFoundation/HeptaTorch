import ast,hashlib,json,os,re,stat,sys,traceback,types
from pathlib import Path
q=json.load(sys.stdin);O=Path(q["output"]);assert not O.exists();O.mkdir(parents=True)
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");watch={};outputs={}
def audit(event,args):
 if event.startswith(("subprocess.","socket.","ctypes.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise AssertionError(("finite static only",event))
 if event=="open":
  p,m,f=args;wr=isinstance(m,str)and any(c in m for c in"wax+")or isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)
  if wr:assert isinstance(p,(str,bytes,os.PathLike))and Path(os.fsdecode(p)).absolute().is_relative_to(O),(event,p)
 if event in("os.mkdir","os.remove","os.rmdir","os.rename","os.link","os.symlink"):assert Path(os.fsdecode(args[0])).absolute().is_relative_to(O),(event,args[0])
sys.addaudithook(audit)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1;b=f.read();z=os.fstat(f.fileno())
 ph={k:str(getattr(a,k))for k in FIELDS}
 assert ph=={k:str(getattr(z,k))for k in FIELDS}=={k:str(getattr(p.lstat(),k))for k in FIELDS}
 if e:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 row=dict(**pin(b),physical=ph);assert str(p)not in watch or watch[str(p)]==row;watch[str(p)]=row;return b
def rd(e):return read(e["path"],e)
def j(e):return json.loads(rd(e))
def put(rel,b):
 if isinstance(b,str):b=b.encode()
 elif not isinstance(b,bytes):b=enc(b)
 p=O/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 e=dict(path=str(p),**pin(b));assert read(p,e)==b;outputs[rel]=e;return e
def module(raw,name):
 m=types.ModuleType(name);exec(compile(raw,"<"+name+">","exec"),m.__dict__);return m
def unit_functions(raw):
 text=raw.decode();out={}
 for m in re.finditer(r"(?m)^fn (\w+)\([^\n]*\nblock[\s\S]*?^end\n",text):
  assert m[1]not in out;out[m[1]]=m[0]
 return out
def signature(I,body):
 m=re.fullmatch(r"fn (\w+)\(([^()]*)\) -> \(([^()]*)\) effects\(([^()]*)\) entry\((\w+)\)",body.splitlines()[0]);assert m
 return tuple(t for n,t in I.pnames(m[2])),tuple(I.arguments(m[3])),tuple(sorted(I.arguments(m[4])))
def unit_counts(raw,definitions,imports):
 text=raw.decode()
 return dict(bytes=len(raw),functions=len(definitions),signatures=len(definitions)+len(imports),blocks=len(re.findall(r"(?m)^block ",text)),instructions=len(re.findall(r"(?m)^  \w+:\w+ = ",text)))
def callers(defs,target):
 rx=re.compile(r'(?m)^  \w+:\w+ = call\([^()]*\) \{"function":"'+re.escape(target)+r'"\}$')
 return{n:len(rx.findall(b))for n,b in defs.items()if rx.search(b)}
try:
 cp=put("CONTROLLER.py",q["program"]);qp=put("REQUEST.json",{k:v for k,v in q.items()if k!="program"})
 H=j(q["frozen_five_handoff"]);R=j(q["frozen_five_report"]);Q=j(R["request"]);CAP=j(R["capacity"])
 assert H["report"]==q["frozen_five_report"]and R["status"]=="PASS_STATIC_FIFTH_INCREMENT_AFTER_FROZEN_FOUR_INCREMENT_STAGE"
 assert H["functions"]==R["function_count"]==4403 and H["external_calls"]==R["external_calls_after"]==24116
 assert H["actual_source"]is None and H["actual_cold"]is None and R["actual_source"]is None and R["actual_cold"]is None
 assert R["owner19"]["after"]==q["baseline_unit"]and Q["limits"]==CAP["all14limits"]==q["limits"]
 assert len(q["limits"])==14 and q["limits"]["parameters"]==16
 assert len(CAP["after"])==64 and len(CAP["source82"])==82 and len(CAP["client14"])==14
 baseline=rd(q["baseline_unit"]);assert pin(baseline)==q["expected_baseline"]
 owner="scan3920v1_19";unitrel="tools/current_runtime/source/units/"+owner+".hepta"
 assert CAP["source82"][unitrel]==pin(baseline)and CAP["after"][owner]["whole"]==pin(baseline)
 defs=unit_functions(baseline);target=q["target"];helper_name="capacity_f32_nll_dimensions_r46_v1"
 assert len(defs)==114 and target=="classnll3410_forward_reduced"
 before=defs[target];assert pin(before.encode())==q["expected_before"]
 parserraw=rd(q["parser"]);I=module(parserraw,"unchanged_readbuf_typed_parser")
 tp=put("TRANSFORM.py",q["transform"]);vp=put("INDEPENDENT_VERIFIER.py",q["verifier"]);ip=put("READBUF_TYPED_PARSER.py",parserraw)
 T=module(q["transform"],"finite_nll_reduced_constant_transform");V=module(q["verifier"],"independent_nll_reduced_constant_effect")
 imports={n:ast.literal_eval(s)for n,s in CAP["imports"][owner].items()}
 signatures={n:signature(I,b)for n,b in defs.items()}
 for n,sig in imports.items():
  assert n not in signatures
  signatures[n]=tuple(tuple(t.decode()for t in part)for part in sig)
 assert len(signatures)==226
 after,delta=T.transform(I,before);assert pin(after.encode())==q["expected_after"]
 helper=defs[helper_name];assert pin(helper.encode())==q["expected_helper"]
 effect=V.verify(I,before,after,helper,signatures)
 # Global incoming closure follows the frozen complete import index and all owner19 definitions.
 constructor="classnd3595_previous_classnll3410_nll";route="classnll3410_nll"
 assert callers(defs,target)=={constructor:1}and callers(defs,constructor)=={route:1}
 for name in(target,constructor):
  assert not{u:im[name]for u,im in CAP["imports"].items()if name in im}
 current_scope=j(R["scope"]);old_scope=j(q["original_six_scope"]);old_dimensions=j(q["original_dimensions_scope"])
 assert old_scope["all_six_actual_callers_enumerated_from_all_units"]and old_scope["private_functions_not_mislabelled_self_guarded"]
 old_site=old_dimensions["private_target_scope"]["sites"][target]
 for label,row in old_site["all_actual_callers"].items():
  assert label in("common","fixed3e")
  assert list(row["all_actual_unit_callers"])==[owner+"::"+constructor]
  assert row["all_actual_unit_callers"][owner+"::"+constructor]["count"]==1
 reference=current_scope["routes"]["classnll3410_forward_none"]
 assert defs[constructor]==reference["constructor_body"]and defs[route]==reference["route_body"]
 ctor=I.parse_whole(defs[constructor]);rr=I.parse_whole(defs[route])
 assert ctor["blocks"]["reduced"]["ops"][0]["line"]==old_site["call_line"]
 constructor_proof=I.constructor_gate_and_sites(defs[constructor],"classnll3410_admit",[target])
 start=rr["blocks"]["start"];s=start["ops"]
 assert [(o["op"],o["args"],o["attrs"])for o in s]==[("call",["start_s","start_input"],{"function":"valid_f32"}),("const",[],{"value":0}),("compare.ne",[s[0]["dst"],s[1]["dst"]],{})]
 assert start["term"]["condition"]==s[2]["dst"]and[d for d,a in start["term"]["edges"]]==["rank","zero"]
 rank=rr["blocks"]["rank"];z=rank["ops"]
 assert [(o["op"],o["args"],o["attrs"])for o in z]==[("call",["rank_s","rank_input"],{"function":"dptr"}),("call",["rank_s",z[0]["dst"]],{"function":"r43_local_getw_scan3920v1_19"}),("const",[],{"value":2}),("compare.gt",[z[1]["dst"],z[2]["dst"]],{})]
 assert rank["term"]["condition"]==z[3]["dst"]and[d for d,a in rank["term"]["edges"]]==["spatial","previous"]
 assert"previous"not in I.reachable_omitting(rr,("start",0))and"previous"not in I.reachable_omitting(rr,("rank",1))
 ro,iterations=I.entry_origins(rr);previous=rr["blocks"]["previous"]
 assert len(previous["ops"])==1 and previous["ops"][0]["attrs"]=={"function":constructor}
 assert[ro["previous"][a]for a in previous["ops"][0]["args"]]==[{("entry",i)}for i in range(5)]
 create=ctor["blocks"]["create"];co=create["ops"]
 tnew=[o for o in co if o["op"]=="call"and o["attrs"]=={"function":"tnew"}];assert len(tnew)==1
 assert co[-1]["op"]=="compare.ne"and co[-1]["args"][0]==tnew[0]["dst"]
 assert ctor["blocks"]["create"]["term"]["condition"]==co[-1]["dst"]and[d for d,a in create["term"]["edges"]]==["forward","zero"]
 assert"reduced"not in I.reachable_omitting(ctor,("create",0))
 guard=j(current_scope["accepted_original_guard_receipt"])
 assert guard["status"]=="PASS_EXACT_SELF_F32_RANK0_TO4_GUARD_CLOSURE"
 assert len(guard["valid_f32_full_four_return_partitions"])==4 and len(guard["valid_full_eight_return_partitions"])==8 and len(guard["terror_all_status_zero_nonzero_cases"])==2
 assert guard["whole_guards"]["r43_local_getw_scan3920v1_16"].replace("fn r43_local_getw_scan3920v1_16(","fn r43_local_getw_scan3920v1_19(",1)==defs["r43_local_getw_scan3920v1_19"]
 scope=dict(status="PASS_EXISTING_CALLER_GUARDED_F32_RANK_NOT_GREATER_THAN2_SCOPE",target=target,owner=owner,actual_global_target_callers={constructor:1},actual_global_constructor_callers={route:1},frozen64_import_index=R["capacity"],no_external_importers_for_target_or_constructor=True,whole_current_route=defs[route],whole_current_constructor=defs[constructor],whole_current_admit=reference["admit_body"],whole_current_reader=defs["r43_local_getw_scan3920v1_19"],constructor_proof=constructor_proof,route_origin_iterations=iterations,valid_nonzero_rank_le2_and_constructor_admit_nonzero_success_dominate=True,tnew_success_dominates=True,callee_not_self_guarded=True,old_six_global_scope=q["original_six_scope"],old_dimensions_scope=q["original_dimensions_scope"],current_scope=R["scope"],original14_guard_receipt=current_scope["accepted_original_guard_receipt"],Long_target_and_errors_and_Saved_tail_unchanged=True)
 # Only one complete existing function is replaced; raw parent and all other definitions remain frozen.
 bb=before.encode();ab=after.encode();assert baseline.count(bb)==1
 unit_after=baseline.replace(bb,ab,1);assert unit_after.count(ab)==1 and unit_after.replace(ab,bb,1)==baseline
 anew=unit_functions(unit_after);assert set(anew)==set(defs)
 assert{n for n in defs if defs[n]!=anew[n]}=={target}
 assert all(signature(I,defs[n])==signature(I,anew[n])for n in defs)
 assert defs[helper_name]==anew[helper_name]
 assert callers(anew,target)==callers(defs,target)and callers(anew,constructor)==callers(defs,constructor)
 assert baseline.split(b"\nfn ",1)[0]==unit_after.split(b"\nfn ",1)[0]
 before_counts=unit_counts(baseline,defs,imports);after_counts=unit_counts(unit_after,anew,imports)
 assert before_counts==dict(bytes=412521,functions=114,signatures=226,blocks=1030,instructions=4647)
 assert after_counts==dict(bytes=411747,functions=114,signatures=226,blocks=1030,instructions=4638)
 assert before_counts["functions"]<=q["limits"]["functions"]and after_counts["signatures"]<=q["limits"]["functions"]
 assert after_counts["instructions"]<=q["limits"]["instructions"]and after_counts["blocks"]<=q["limits"]["blocks"]and after_counts["bytes"]<=q["limits"]["source_bytes"]
 bp=put("functions/before/"+target+".hepta",bb);ap=put("functions/after/"+target+".hepta",ab);hp=put("functions/existing/"+helper_name+".hepta",helper)
 upb=put("units/before/"+owner+".hepta",baseline);upa=put("units/after/"+owner+".hepta",unit_after)
 ep=put("COMPLETE23_BLOCK_ORDERED_EFFECTS.json",effect);sp=put("CURRENT_CALLER_GUARD_SCOPE.json",scope)
 dp=put("EXACT_NINE_CONSTANTS_FULL_FUNCTION_AND_OWNER_INVERSE.json",dict(whole_function=delta,owner=owner,whole_owner_before=baseline.decode(),whole_owner_after=unit_after.decode(),owner_before=pin(baseline),owner_after=pin(unit_after),whole_owner_forward_reverse=True,all_other113_functions_header_and_body_exact=True,no_import_export_or_module_edge_changes=True))
 for p,e in list(watch.items()):read(p,e)
 inputs=put("ALL_INPUTS.json",watch)
 report=put("REPORT.json",dict(status="PASS_FINITE_NLL_REDUCED_NINE_LOCAL_CONSTANT_REUSE_STATIC_ONLY",baseline_kind="frozen_five_increment_owner19_only",frozen_five_handoff=q["frozen_five_handoff"],baseline_unit=q["baseline_unit"],controller=cp,request=qp,transform=tp,verifier=vp,original_parser=ip,functions=dict(before=bp,after=ap,unchanged_existing_helper=hp),units=dict(before=upb,after=upa),effects=ep,scope=sp,inverse=dp,all_inputs=inputs,before_counts=before_counts,after_counts=after_counts,function_instruction_delta=-9,function_source_delta=-774,whole_owner_source_delta=-774,original47_calls_and2_checked_events=49,expanded_ordered_events=89,original10_helper_calls_preserved=True,all_old_ABIs_owners_imports_exports_and14limits_preserved=True,original14_limits=q["limits"],actual_source=None,actual_cold=None,actual_object_measurement=None,no_ancestor_admission_or_compiler_native_Torch_or_tests_executed=True,no_frozen_five_running4402_or_weighted_admit_modified=True,no_machine_gain_claim=True))
 handoff=put("HANDOFF.json",dict(status="FINITE_STATIC_PROPOSAL_ONLY_NO_NEW_SEAL",report=report,controller=cp,request=qp,transform=tp,verifier=vp,parser=ip,functions=dict(before=bp,after=ap,existing_helper=hp),units=dict(before=upb,after=upa),effects=ep,scope=sp,whole_function_and_owner_inverse=dp,all_inputs=inputs,actual_source=None,actual_cold=None,actual_object_measurement=None))
 print(json.dumps(dict(handoff=handoff,report=report,transform=tp,verifier=vp,counts_before=before_counts,counts_after=after_counts,original47_calls_and2_checked=49,expanded_events=89,source_delta=-774,instruction_delta=-9,actual_source=None,actual_cold=None,actual_object_measurement=None),sort_keys=True),flush=True)
except BaseException:
 put("FAILURE.json",dict(traceback=traceback.format_exc(),all_inputs=watch,outputs=outputs,no_source_cold_compile_or_native_executed=True));raise
