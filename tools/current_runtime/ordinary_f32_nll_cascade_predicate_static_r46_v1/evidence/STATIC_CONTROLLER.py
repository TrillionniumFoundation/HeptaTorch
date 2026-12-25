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
 H=j(q["frozen_seventh"]);R=j(H["report"]);CAP=j(H["capacity"]);parent_scope=j(H["new_guard_and_all_callers"])
 assert H["functions"]==R["function_count"]==4403 and H["external_calls"]==R["external_calls_after"]==24115
 assert H["actual_source"]is None and H["actual_cold"]is None and R["actual_source"]is None and R["actual_cold"]is None
 assert CAP["original14_limits"]==q["limits"]and len(q["limits"])==14 and q["limits"]["parameters"]==16
 assert len(CAP["source82"])==82 and len(CAP["client14"])==14 and len(CAP["after"])==64
 owner="scan3920v1_19";ur="tools/current_runtime/source/units/"+owner+".hepta"
 baseline=rd(R["units"]["after"]);assert pin(baseline)==q["expected_baseline"]==CAP["source82"][ur]==CAP["after"][owner]["whole"]
 parserraw=rd(R["original_code"]["parser"]);I=module(parserraw,"original_readbuf_typed_parser")
 builderraw=rd(q["builder"]);M=types.ModuleType("fixed_builder");M.__file__=q["builder"]["path"];exec(compile(builderraw,q["builder"]["path"],"exec"),M.__dict__)
 assert M.LIMITS==q["limits"]
 parsed=M.parse_source(baseline,unit=True);defs={n:b.decode()for n,b in parsed["definitions"].items()}
 target="classnll3410_forward_reduced";pred="capacity_f32_nll_cascade_predicate_r46_v1";dim="capacity_f32_nll_dimensions_r46_v1";mask="classnll3410_batch_mask"
 assert len(defs)==114 and len(parsed["signatures"])==226 and pred not in parsed["signatures"]
 assert all(pred not in imports for imports in CAP["imports"].values())and all(pred not in exports for exports in CAP["exports"].values())
 assert parsed["exports"]==CAP["exports"][owner]and {n:repr(s)for n,s in parsed["imports"].items()}==CAP["imports"][owner]
 assert target in defs and dim in defs and mask in defs
 before=defs[target];dimensions=defs[dim]
 assert pin(before.encode())==q["expected_target"]and before.encode()==rd(R["functions"]["after"])
 assert dimensions.encode()==rd(R["functions"]["existing_helper"])
 tp=put("TRANSFORM.py",q["transform"]);vp=put("INDEPENDENT_VERIFIER.py",q["verifier"])
 ip=put("READBUF_TYPED_PARSER.py",parserraw);mb=put("build.py",builderraw)
 T=module(q["transform"],"new_cascade_transform");V=module(q["verifier"],"independent_cascade_verifier")
 after,helper,delta=T.transform(I,before)
 assert after==q["expected_after_whole"]and helper==q["expected_helper_whole"]
 signatures={n:tuple(tuple(x.decode()for x in part)for part in sig)for n,sig in parsed["signatures"].items()}
 signatures[pred]=signature(I,helper)
 effect=V.verify(I,before,after,helper,dimensions,signatures)
 # Build exactly one changed whole definition and one local helper.
 exports_before=b"exports("+",".join(parsed["exports"]).encode()+b")\n"
 exports_after=b"exports("+",".join(parsed["exports"]+[pred]).encode()+b")\n"
 assert baseline.count(exports_before)==1 and baseline.count(before.encode())==1
 unit=baseline.replace(before.encode(),after.encode(),1).replace(exports_before,exports_after,1)+helper.encode()
 anew=M.parse_source(unit,unit=True);newdefs={n:b.decode()for n,b in anew["definitions"].items()}
 assert set(newdefs)==set(defs)|{pred}and {n for n in defs if defs[n]!=newdefs[n]}=={target}
 for n in parsed["signatures"]:assert parsed["signatures"][n]==anew["signatures"][n]
 assert parsed["imports"]==anew["imports"]and list(parsed["imports"])==list(anew["imports"])
 assert list(anew["signatures"])==list(parsed["signatures"])+[pred]
 assert anew["exports"]==parsed["exports"]+[pred]
 assert newdefs[pred]==helper and newdefs[dim]==dimensions and newdefs[mask]==defs[mask]
 assert unit.endswith(helper.encode())
 restored=unit[:-len(helper.encode())].replace(exports_after,exports_before,1).replace(after.encode(),before.encode(),1)
 assert restored==baseline
 roundtrip=restored.replace(before.encode(),after.encode(),1).replace(exports_before,exports_after,1)+helper.encode()
 assert roundtrip==unit
 def counts(raw,p):
  return dict(source_bytes=len(raw),functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],whole=pin(raw))
 bc,nc=counts(baseline,parsed),counts(unit,anew)
 assert bc==CAP["after"][owner]
 assert nc["functions"]==115 and nc["signatures"]==227 and nc["blocks"]==1031 and nc["instructions"]==4613
 assert nc["instructions"]-bc["instructions"]==-16 and len(unit)<len(baseline)
 def external_sequence(p):
  return[(n,t.decode())for n,body in p["definitions"].items()for t in M.CALL.findall(body)if t.decode()in p["imports"]]
 assert external_sequence(parsed)==external_sequence(anew)
 # Global inventory is a fixed complete parent index, not a new source gate.
 for name in(target,pred,"classnd3595_previous_classnll3410_nll",dim,mask):
  assert not{u:v[name]for u,v in CAP["imports"].items()if name in v},name
 current=parent_scope["current_scopes"]["seventh_after"]
 assert current["frozen64_import_index"]==H["capacity"]and current["target"]==target
 constructor="classnd3595_previous_classnll3410_nll";route="classnll3410_nll"
 assert callers(defs,target)==callers(newdefs,target)=={constructor:1}
 assert callers(defs,constructor)==callers(newdefs,constructor)=={route:1}
 assert callers(newdefs,pred)=={target:7}
 assert defs[constructor]==current["whole_current_constructor"]and defs[route]==current["whole_current_route"]and defs["r43_local_getw_scan3920v1_19"]==current["whole_current_reader"]
 for name in(constructor,route,"r43_local_getw_scan3920v1_19"):assert defs[name]==newdefs[name]
 expected_global_target={owner+"::"+constructor:dict(call_count=1,typed_ABI=repr(parsed["signatures"][constructor]),whole=pin(defs[constructor].encode()))}
 expected_global_constructor={owner+"::"+route:dict(call_count=1,typed_ABI=repr(parsed["signatures"][route]),whole=pin(defs[route].encode()))}
 assert parent_scope["global_target_incoming_after"]==expected_global_target and parent_scope["global_constructor_incoming"]==expected_global_constructor
 constructor_proof=I.constructor_gate_and_sites(defs[constructor],"classnll3410_admit",[target])
 assert enc(constructor_proof)==enc(current["constructor_proof"])
 rr=I.parse_whole(defs[route]);start=rr["blocks"]["start"];s=start["ops"]
 assert[(o["op"],o["args"],o["attrs"])for o in s]==[("call",["start_s","start_input"],{"function":"valid_f32"}),("const",[],{"value":0}),("compare.ne",[s[0]["dst"],s[1]["dst"]],{})]
 assert start["term"]["condition"]==s[2]["dst"]and[d for d,a in start["term"]["edges"]]==["rank","zero"]
 rank=rr["blocks"]["rank"];z=rank["ops"]
 assert[(o["op"],o["args"],o["attrs"])for o in z]==[("call",["rank_s","rank_input"],{"function":"dptr"}),("call",["rank_s",z[0]["dst"]],{"function":"r43_local_getw_scan3920v1_19"}),("const",[],{"value":2}),("compare.gt",[z[1]["dst"],z[2]["dst"]],{})]
 assert rank["term"]["condition"]==z[3]["dst"]and[d for d,a in rank["term"]["edges"]]==["spatial","previous"]
 assert"previous"not in I.reachable_omitting(rr,("start",0))and"previous"not in I.reachable_omitting(rr,("rank",1))
 ro,ri=I.entry_origins(rr);po=rr["blocks"]["previous"]["ops"]
 assert len(po)==1 and po[0]["attrs"]=={"function":constructor}and[ro["previous"][a]for a in po[0]["args"]]==[{("entry",i)}for i in range(5)]
 ctor=I.parse_whole(defs[constructor]);create=ctor["blocks"]["create"];co=create["ops"]
 tnew=[o for o in co if o["op"]=="call"and o["attrs"]=={"function":"tnew"}];assert len(tnew)==1
 assert co[-1]["op"]=="compare.ne"and co[-1]["args"][0]==tnew[0]["dst"]
 assert create["term"]["condition"]==co[-1]["dst"]and[d for d,a in create["term"]["edges"]]==["forward","zero"]
 assert"reduced"not in I.reachable_omitting(ctor,("create",0))
 guardraw=rd(current["original14_guard_receipt"]);guard=json.loads(guardraw)
 assert guard["status"]=="PASS_EXACT_SELF_F32_RANK0_TO4_GUARD_CLOSURE"
 assert len(guard["valid_f32_full_four_return_partitions"])==4 and len(guard["valid_full_eight_return_partitions"])==8 and len(guard["terror_all_status_zero_nonzero_cases"])==2
 assert guard["whole_guards"]["r43_local_getw_scan3920v1_16"].replace("fn r43_local_getw_scan3920v1_16(","fn r43_local_getw_scan3920v1_19(",1)==defs["r43_local_getw_scan3920v1_19"]
 guardp=put("ORIGINAL_COMPLETE14_GUARD_PROOF.json",guardraw)
 pp=I.parse_whole(after);origins,oi=I.entry_origins(pp);predsites={}
 for bn,b in pp["blocks"].items():
  env={n:set(v)for n,v in origins[bn].items()}
  for op in b["ops"]:
   if op["op"]=="call"and op["attrs"]=={"function":pred}:
    assert env[op["args"][0]]=={("entry",0)}and env[op["args"][1]]=={("entry",1)}
    assert bn in effect["predicate_sites"]
    predsites[bn]=dict(line=op["line"],same_original_state_and_F32_input=True,origins=[sorted(env[a])for a in op["args"]],literal_level=effect["predicate_sites"][bn]["arguments"][3][2])
   env[op["dst"]]={("local",bn,op["dst"])}
 assert set(predsites)=={"cascade"+str(i)for i in range(7)}
 def local_global(ds,name,sigs):
  return{owner+"::"+n:dict(call_count=c,typed_ABI=repr(sigs[n]),whole=pin(ds[n].encode()))for n,c in callers(ds,name).items()}
 dims_before=local_global(defs,dim,parsed["signatures"]);dims_after=local_global(newdefs,dim,anew["signatures"])
 assert dims_before==parent_scope["global_helper_incoming_after"]
 assert dims_before[owner+"::"+target]["call_count"]==10 and dims_after[owner+"::"+target]["call_count"]==3 and dims_after[owner+"::"+pred]["call_count"]==1
 for n in dims_before:
  if n!=owner+"::"+target:assert dims_before[n]==dims_after[n]
 capacity_after={**CAP["after"],owner:nc}
 imports_after=CAP["imports"];exports_after_map={**CAP["exports"],owner:anew["exports"]}
 for name,row in capacity_after.items():
  assert row["source_bytes"]<=q["limits"]["source_bytes"]and row["signatures"]<=q["limits"]["functions"]and row["blocks"]<=q["limits"]["blocks"]and row["instructions"]<=q["limits"]["instructions"]
 # Module dependencies remain exactly unchanged; new calls are local.
 assert pred not in parsed["imports"]and dim in defs and mask in defs and len(CAP["DAG"])==64
 resolved=set()
 while len(resolved)<64:
  ready={u for u,d in CAP["DAG"].items()if u not in resolved and set(d)<=resolved};assert ready;resolved|=ready
 cap=put("PARENT82_14_MEMBERSHIP_AND_LOCAL64_CAPACITY.json",dict(parent_source82=CAP["source82"],parent_client14=CAP["client14"],parent_capacity=H["capacity"],before=CAP["after"],after_local_owner_projection=capacity_after,imports_before_and_after=imports_after,exports_before=CAP["exports"],exports_after_local_projection=exports_after_map,module_DAG_before_and_after=CAP["DAG"],all14_limits=q["limits"],unit_external_call_sequence_before=external_sequence(parsed),unit_external_call_sequence_after=external_sequence(anew),source_tree_not_materialized=True,aggregate_runtime_manifest_and_full_cold_still_required=True,object_link_image_stack_measurements=None,no_parent_qualification_inherited=True))
 bp=put("functions/before/"+target+".hepta",before);ap=put("functions/after/"+target+".hepta",after);hp=put("functions/new/"+pred+".hepta",helper)
 dh=put("functions/existing/"+dim+".hepta",dimensions);mh=put("functions/existing/"+mask+".hepta",defs[mask])
 ub=put("units/before/"+owner+".hepta",baseline);ua=put("units/after/"+owner+".hepta",unit)
 ep=put("COMPLETE23_BLOCK_ORDERED_EFFECTS.json",effect)
 parent_scope_copy=put("FROZEN_SEVENTH_COMPLETE_CURRENT_SCOPE.json",rd(H["new_guard_and_all_callers"]))
 scope=put("CURRENT_GUARD_CALLER_AND_NEW_PREDICATE_SCOPE.json",dict(status="PASS_SAME_CALLER_GUARDED_ORDINARY_F32_RANK_LE2_NEW_LOCAL_PREDICATE",parent_scope=parent_scope_copy,whole_parent_current_scope=current,full_original14_guard=guardp,constructor_proof=constructor_proof,route_origin_iterations=ri,target_origins_iterations=oi,new_predicate=pred,whole_helper=helper,seven_fixed_call_sites=predsites,global_target_before_and_after=expected_global_target,global_constructor_before_and_after=expected_global_constructor,new_predicate_incoming=local_global(newdefs,pred,anew["signatures"]),dimensions_incoming_before=dims_before,dimensions_incoming_after=dims_after,mask_incoming_before=local_global(defs,mask,parsed["signatures"]),mask_incoming_after=local_global(newdefs,mask,anew["signatures"]),static_dimensions_caller_counts_changed_explicitly=True,expanded_runtime10_dimensions_and_double96_reads_preserved=True,all_entry_guards_errors_Saved_Long_target_FP_and_carry_calls_unchanged=True,helper_is_not_self_guarded=True,only_original_callers_provide_domain=True))
 dp=put("FULL_FUNCTION_HELPER_EXPORT_AND_WHOLE_OWNER_FORWARD_INVERSE.json",dict(whole_function=delta,whole_owner_before=baseline.decode(),whole_owner_after=unit.decode(),owner_before=pin(baseline),owner_after=pin(unit),owner=owner,exports_before=exports_before.decode(),exports_after=exports_after.decode(),helper_appended_at=len(unit)-len(helper.encode()),whole_new_helper=helper,other113_bodies_byte_identical=True,all114_old_ABIs_unchanged=True,all112_imports_and_module_DAG_unchanged=True,full_owner_forward_inverse=True))
 for p,e in list(watch.items()):read(p,e)
 allinputs=put("ALL_INPUTS.json",watch)
 report=dict(status="PASS_FINITE_SEVENTH_OWNER_NLL_CASCADE_PREDICATE_STATIC_ONLY",controller=cp,request=qp,frozen_seventh=q["frozen_seventh"],transform=tp,verifier=vp,parser=ip,builder=mb,functions=dict(before=bp,after=ap,new_helper=hp,dimensions=dh,mask=mh),units=dict(before=ub,after=ua),effect=ep,scope=scope,capacity=cap,inverse=dp,all_inputs=allinputs,parent_functions=4403,proposed_functions_after_full_integration=4404,parent_external_calls=24115,proposed_external_calls=24115,before_counts=bc,after_counts=nc,original_target_instructions=111,new_target_instructions=90,helper_instructions=5,net_instructions=-16,net_whole_unit_bytes=len(unit)-len(baseline),changed_blocks=7,unchanged_blocks=16,opaque_events=49,expanded_events=89,ten_dimensions_runtime_calls_preserved=True,all14_limits=q["limits"],actual_source=None,actual_cold=None,actual_object_measurement=None,no_ancestor_or_source_admission_compiler_native_Torch_executed=True,no_running_source_or_frozen_stage_modified=True,stack_image_and_machine_gain_unmeasured=True)
 rp=put("REPORT.json",report);handoff=put("HANDOFF.json",dict(status=report["status"],report=rp,controller=cp,request=qp,frozen_seventh=q["frozen_seventh"],transform=tp,verifier=vp,parser=ip,builder=mb,functions=report["functions"],units=report["units"],effect=ep,scope=scope,capacity=cap,inverse=dp,all_inputs=allinputs,actual_source=None,actual_cold=None,actual_object_measurement=None))
 print(json.dumps(dict(handoff=handoff,report=rp,transform=tp,verifier=vp,before_counts=bc,after_counts=nc,net_instructions=-16,whole_unit_source_delta=len(unit)-len(baseline),ordered_events=49,expanded_events=89,actual_source=None,actual_cold=None,actual_object_measurement=None),sort_keys=True),flush=True)
except BaseException:
 put("FAILURE.json",dict(traceback=traceback.format_exc(),all_inputs=watch,outputs=outputs,no_source_cold_compile_or_native_executed=True));raise
