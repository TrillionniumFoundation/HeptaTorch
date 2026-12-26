import ast,hashlib,json,os,stat,sys,traceback,types
from pathlib import Path
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
watch={}
def read(e):
 p=Path(e["path"]);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  st=os.fstat(f.fileno());assert stat.S_ISREG(st.st_mode)and st.st_nlink==1
  ph={k:str(getattr(st,k))for k in F};b=f.read()
  assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}=={k:str(getattr(p.lstat(),k))for k in F}
 assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 watch[str(p)]=dict(**pin(b),physical=ph);return b
q=json.load(sys.stdin);O=Path(q["output"]);assert not O.exists();O.mkdir(parents=True);files={}
def put(name,b):
 b=b if type(b)is bytes else enc(b);p=O/name
 if not p.parent.exists():p.parent.mkdir(parents=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 e=dict(path=str(p),**pin(b));assert read(e)==b;files[name]=e;return e
def audit(ev,args):
 if ev.startswith(("subprocess.","socket.","ctypes.","os.exec","os.spawn"))or ev in("os.system","os.fork","os.forkpty"):raise RuntimeError(("static only",ev))
 if ev=="open":
  p,m,f=args;writing=isinstance(m,str)and any(x in m for x in"wax+")or isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)
  if writing:assert isinstance(p,(str,bytes,os.PathLike))and Path(p).absolute().is_relative_to(O),(ev,p)
 if ev in("os.mkdir","os.remove","os.rmdir","os.rename","os.replace","os.link","os.symlink","os.chmod"):
  assert ev=="os.mkdir"and Path(args[0]).absolute().is_relative_to(O),(ev,args)
sys.addaudithook(audit)
try:
 pc=put("CONTROLLER.py",q["program"].encode());pq=put("REQUEST.json",{k:v for k,v in q.items()if k!="program"})
 modules={}
 for name in("HIA_CFG.py","TRANSFORM.py","INDEPENDENT_VERIFIER.py","STRUCTURAL_TESTS.py"):
  e=put(name,q["code"][name].encode());m=types.ModuleType(name[:-3]);m.__file__=e["path"];exec(compile(q["code"][name],e["path"],"exec"),m.__dict__);modules[name]=m
 C=modules["HIA_CFG.py"];T=modules["TRANSFORM.py"];V=modules["INDEPENDENT_VERIFIER.py"];TS=modules["STRUCTURAL_TESTS.py"]
 raw=read(q["source"]);indexraw=read(q["parent_static"]);index=json.loads(indexraw)
 key="tools/current_runtime/source/units/scan3920v1_27.hepta"
 assert index["status"]=="STATIC_SEVEN_UPDATE_COMPOSITION_ONLY"and index["functions"]==4415 and index["external_calls"]==24225
 assert index["unit_count"]==64 and len(index["source82"])==82 and len(index["client14"])==14
 assert pin(raw)=={k:index["source82"][key][k]for k in("bytes","sha256")}==dict(bytes=633323,sha256="583e5833d59766a0a43f0c5a32cecd92cec88efdd86ebedb0ea563537f788550")
 bp=put("owner27.before.hepta",raw)
 after,plan=T.transform(C,raw);ap=put("owner27.after.hepta",after)
 evidence=V.verify(C,raw,after)
 assert evidence["deleted_parameters"]==plan["removed_parameters"]and evidence["changed_functions"]==plan["changed_functions"]
 assert T.inverse(after,plan)==raw
 idempotent,second=T.transform(C,after);assert idempotent==after and second["removed_parameters"]==0
 tests=TS.run(C,T,V);testp=put("STRUCTURAL_TEST_REPORT.json",tests)
 buildraw=read(q["builder"]);buildp=put("build.py",buildraw);M=types.ModuleType("fixed_stack_source_parser");M.__file__=buildp["path"];exec(compile(buildraw,M.__file__,"exec"),M.__dict__)
 assert M.LIMITS==q["limits"]and M.COMPILER==q["compiler"]["sha256"]
 beforep=M.parse_source(raw,unit=True);afterp=M.parse_source(after,unit=True)
 assert list(beforep["definitions"])==list(afterp["definitions"])
 for k in("signatures","imports","exports","calls","functions","blocks","instructions"):assert beforep[k]==afterp[k],k
 assert beforep["functions"]==116 and len(beforep["signatures"])==244
 assert beforep["blocks"]==1651 and beforep["instructions"]==7316
 assert plan["removed_parameters"]>0
 effects=put("COMPLETE_ALL_FUNCTION_BLOCK_PROJECTION_PROOF.json",evidence)
 pp=put("FIXED_POINT_TRANSFORM_CERTIFICATE.json",plan)
 edits=[dict(offset=e["before_offset"],before=e["before"],after=e["after"],function=e["function"],kind=e["kind"])for e in sorted(plan["exact_edits"],key=lambda e:e["before_offset"],reverse=True)]
 forward=raw
 for e in edits:
  at=e["offset"];a=e["before"].encode();b=e["after"].encode();assert forward[at:at+len(a)]==a;forward=forward[:at]+b+forward[at+len(a):]
 assert forward==after
 reverse=after
 for e in reversed(edits):
  at=e["offset"];a=e["after"].encode();b=e["before"].encode();assert reverse[at:at+len(a)]==a;reverse=reverse[:at]+b+reverse[at+len(a):]
 assert reverse==raw
 inv=put("WHOLE_OWNER_FORWARD_INVERSE.json",dict(before=bp,after=ap,whole_before=raw.decode(),whole_after=after.decode(),edits=edits,complete_bidirectional=True))
 changed={n:dict(before=pin(beforep["definitions"][n]),after=pin(afterp["definitions"][n]))for n in plan["changed_functions"]}
 allfunc=put("COMPLETE_FUNCTION_AND_ABI_INDEX.json",{n:dict(before=pin(body),after=pin(afterp["definitions"][n]),signature=repr(beforep["signatures"][n]),changed=n in changed)for n,body in beforep["definitions"].items()})
 membership=put("FROZEN_FINAL4415_MEMBER_IDENTITIES.json",dict(original=q["parent_static"],source82=index["source82"],client14=index["client14"],
  proposed_owner_replacement=dict(path=key,before=pin(raw),after=pin(after)),
  all_other_units_clients_untouched=True,runtime_and_manifest_not_regenerated_here=True,actual_source=None,actual_cold=None,actual_native=None))
 graphH=json.loads(read(q["public_graph_handoff"]));graphraw=read(graphH["after"]);graphp=M.parse_source(graphraw,unit=True)
 graphcopy=put("provenance/public_graph_after.hepta",graphraw)
 common=set(graphp["definitions"])&set(beforep["definitions"])
 graphdelta=put("PUBLIC_GRAPH_AND_ACTUAL_FINAL4415_DISTINCTION.json",dict(
  graph_handoff=q["public_graph_handoff"],public_graph_after=graphH["after"],public_graph_after_copy=graphcopy,
  actual_final4415_parent=q["parent_static"],actual_before=bp,public_graph_source_is_not_this_baseline=True,
  exact_same_functions=sorted(n for n in common if graphp["definitions"][n]==beforep["definitions"][n]),
  changed_function_identities={n:dict(public_graph=pin(graphp["definitions"][n]),final4415=pin(beforep["definitions"][n]))for n in sorted(common)if graphp["definitions"][n]!=beforep["definitions"][n]},
  added_to_graph_baseline=sorted(set(beforep["definitions"])-set(graphp["definitions"])),
  removed_from_graph_baseline=sorted(set(graphp["definitions"])-set(beforep["definitions"])),
  no_previous_graph_object_used_as_current_baseline=True))
 slots=[dict(name=n,ordinal=i,signature=repr(beforep["signatures"][n]))for i,n in enumerate(beforep["signatures"])if n in beforep["imports"]]
 calls={side:sum(t.decode()in beforep["imports"]for body in p["definitions"].values()for t in M.CALL.findall(body))for side,p in(("before",beforep),("after",afterp))}
 assert calls["before"]==calls["after"]
 def counts(p,b):return dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(b))
 contract=put("SOURCE_CONTRACT.json",dict(schema="r46-owner27-internal-dead-block-parameters-compile-contract-v1",owner="scan3920v1_27",
  frozen_final4415_index=q["parent_static"],public_graph_distinction=graphdelta,limits=M.LIMITS,
  before=dict(whole=pin(raw),counts=counts(beforep,raw)),after=dict(whole=pin(after),counts=counts(afterp,after)),
  changed_functions=changed,new_functions={},new_function_abis={},new_imports=[],new_import_providers={},new_exported_functions=[],
  changed_function_abis={n:repr(beforep["signatures"][n])for n in changed},
  exports_before=beforep["exports"],exports_after=afterp["exports"],unchanged_external_import_slots=slots,
  whole_owner_inverse=inv,external_call_sites=calls,symbol_names=sorted(beforep["definitions"]),
  all_operation_bytes_and_control_observations_unchanged=True,removed_parameters=plan["removed_parameters"],complete_functions=allfunc))
 scope=put("COMPLETE_CONSERVATIVE_SCOPE.json",dict(
  domain="Pure HIA parameter projection on the exact frozen owner27; no dtype/rank/geometry behavior is expanded",
  parent=q["parent_static"],owner_before=bp,owner_after=ap,all_function_ABI_import_export_calls_unchanged=True,
  all_operation_memory_call_FP_checked_trap_condition_return_bytes_unchanged=True,all_block_order_and_targets_unchanged=True,
  loop_argument_elimination_inductive_for_all_entry_valuations=True,
  entry_parameters_retained=True,certificate_verifier_does_not_use_liveness=True,
  functions=allfunc,effects=effects,whole_inverse=inv,source_membership=membership,
  unchanged_clients=True,new_source_tree_not_admitted=True,whole_image_stack_or_link_not_qualified=True,
  no_native_Torch_GC_numeric_behavior_execution=True))
 rp=put("REPORT.json",dict(status="PASS_FINAL4415_OWNER27_DEAD_BLOCK_PARAMETERS_STATIC_ONLY",
  before=bp,after=ap,source_bytes_delta=len(after)-len(raw),removed_parameters=plan["removed_parameters"],
  changed_functions=plan["changed_functions"],changed_function_count=len(plan["changed_functions"]),
  unchanged_existing_functions=beforep["functions"]-len(changed),functions=116,signatures=244,blocks=1651,instructions=7316,
  external_calls=calls,original14limits=M.LIMITS,source_contract=contract,complete_scope=scope,
  frozen_final4415_index=q["parent_static"],public_graph_distinction=graphdelta,effects=effects,whole_owner_inverse=inv,
  transform=files["TRANSFORM.py"],verifier=files["INDEPENDENT_VERIFIER.py"],parser=files["HIA_CFG.py"],tests=testp,
  no_actual_source_cold_native_Torch_or_compiler=True,actual_measurement=None))
 hp=put("HANDOFF.json",dict(status="STATIC_DEAD_BLOCK_PARAMETER_CANDIDATE_READY_FOR_TWO_OBJECT_COMPILE",
  report=rp,before=bp,after=ap,source_contract=contract,scope=scope,effects=effects,
  transform=files["TRANSFORM.py"],verifier=files["INDEPENDENT_VERIFIER.py"],parser=files["HIA_CFG.py"],
  tests=files["STRUCTURAL_TESTS.py"],test_report=testp,transform_certificate=pp,whole_owner_inverse=inv,
  builder=buildp,parent_static=q["parent_static"],public_graph_distinction=graphdelta,membership=membership,functions=allfunc,
  actual_measurement=None,actual_source=None,actual_cold=None,actual_native=None))
 put("ALL_INPUTS.json",watch);put("FILES.json",files)
 print(json.dumps(dict(handoff=hp,report=rp,source_contract=contract,before=bp,after=ap,removed_parameters=plan["removed_parameters"],changed_function_count=len(changed),tests=tests["count"],status="PASS_STATIC_ONLY"),sort_keys=True),flush=True)
except BaseException:
 put("FAILURE.txt",traceback.format_exc().encode());raise
