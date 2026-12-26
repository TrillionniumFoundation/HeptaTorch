import hashlib,json,os,stat,sys,traceback,types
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

q=json.load(sys.stdin);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
cp=put(O/"CONTROLLER.py",q["controller"].encode());qp=put(O/"REQUEST.json",enc(q))
failure={}
for name,p in q["original_failure_six"].items():failure[name]=read(p["path"],p);put(O/"original-failure"/name,failure[name])
ex=json.loads(failure["exit.json"]);wi=json.loads(failure["exit.witness.json"])
assert ex["job_id"]=="recorded-job-0001"and ex["launch_nonce"]=="recorded-nonce-0002"and ex["exit_code"]==1
assert ex["output_complete"]and ex["output_durable"]and wi["exit_sha256"]==pin(failure["exit.json"])["sha256"]
oldv=read(q["original_verifier"]["path"],q["original_verifier"])
repair=q["verifier_repair"];assert oldv.decode()==repair["whole_before"]and oldv.decode().count(repair["before"])==1
assert oldv.decode().replace(repair["before"],repair["after"])==q["programs"]["INDEPENDENT_VERIFIER.py"]["utf8"]==repair["whole_after"]
put(O/"VERIFIER_EXACT_INTERFACE_REPAIR.json",enc(repair))
oldc=q["original_controller"];assert oldc==json.loads(failure["stdin.bin"])["controller"]
put(O/"CONTROLLER_COMPLETE_INVERSE.json",enc(dict(whole_before=oldc,whole_after=q["controller"],only_new_control="Preserve the original failed static runtime and exact verifier bytes/string signature repair.")))
def module(name,raw,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
try:
 tools={}
 for name,entry in q["programs"].items():
  raw=entry["utf8"].encode();assert pin(raw)==entry["pin"]
  p=put(O/name,raw);tools[name]=p
 T=module("graph_transform",read(tools["TRANSFORM.py"]["path"],tools["TRANSFORM.py"]),tools["TRANSFORM.py"]["path"])
 V=module("graph_verifier",read(tools["INDEPENDENT_VERIFIER.py"]["path"],tools["INDEPENDENT_VERIFIER.py"]),tools["INDEPENDENT_VERIFIER.py"]["path"])
 P=module("graph_typed_parser",read(tools["TYPED_PARSER.py"]["path"],tools["TYPED_PARSER.py"]),tools["TYPED_PARSER.py"]["path"])
 builder=read(q["builder"]["path"],q["builder"]);bp=put(O/"build.py",builder);M=module("original_pinned_builder",builder,bp["path"])
 assert M.LIMITS==q["limits"]
 derivation=q["parser_derivation"];original=read(q["original_parser"]["path"],q["original_parser"])
 assert pin(original)==derivation["original"]
 put(O/"ORIGINAL_TYPED_PARSER.py",original)
 selected=derivation["selected_original_prefix"];assert original.decode().startswith(selected)
 candidate=selected
 for e in derivation["edits"]:assert candidate.count(e["before"])==1;candidate=candidate.replace(e["before"],e["after"])
 assert candidate==derivation["new_parser"]==q["programs"]["TYPED_PARSER.py"]["utf8"]
 reverted=candidate
 for e in reversed(derivation["edits"]):assert reverted.count(e["after"])==1;reverted=reverted.replace(e["after"],e["before"])
 assert reverted==selected
 dp=put(O/"PARSER_COMPLETE_DERIVATION.json",enc(derivation))
 parentraw=read(q["parent_static"]["path"],q["parent_static"]);parent=json.loads(parentraw)
 assert parent["functions"]==4410 and parent["unit_count"]==64 and len(parent["source82"])==82 and len(parent["client14"])==14
 src={k:read(p["path"],p)for k,p in parent["source82"].items()}
 cli={k:read(p["path"],p)for k,p in parent["client14"].items()}
 ownerkey="tools/current_runtime/source/units/scan3920v1_27.hepta"
 before=read(q["before"]["path"],q["before"]);assert before==src[ownerkey]
 products=T.transform_owner(before);after=products["after"].encode();assert pin(after)==q["expected_after"]
 proof=V.verify_owner(before,after,M,P);effects=put(O/"COMPLETE_154_BLOCK_CLASSIFICATION_EQUIVALENCE.json",enc(proof))
 beforep=put(O/"owner27-before.hepta",before);afterp=put(O/"owner27-after.hepta",after)
 functions={}
 for name in T.TARGETS:
  functions[name]=dict(before=put(O/"functions"/(name+".before.hepta"),products["old_functions"][name].encode()),after=put(O/"functions"/(name+".after.hepta"),products["new_functions"][name].encode()))
 helperp=put(O/"functions"/(T.HELPER+".hepta"),products["helper"].encode())
 inverse=put(O/"WHOLE_OWNER_INVERSE.json",enc(dict(whole_before=products["before"],whole_after=products["after"],edits=products["edits"])))
 runtimekey="tools/current_runtime/source/runtime.hepta";assert runtimekey in src
 runtime=M.parse_source(src[runtimekey],unit=False);assert runtime["functions"]==4410
 callers=[]
 for name,body in runtime["definitions"].items():
  selected=[x.decode()for x in M.CALL.findall(body)if x.decode()in set(T.TARGETS)]
  if selected:callers.append(dict(function=name,whole_body_utf8=body.decode(),whole_body=pin(body),target_occurrences=selected))
 assert callers
 for name in T.TARGETS:assert runtime["definitions"][name]==products["old_functions"][name].encode()
 scope=put(O/"COMPLETE_CALLER_CONTEXT.json",enc(dict(frozen4410=q["parent_static"],source82=parent["source82"],client14=parent["client14"],all96_current_source_client_bytes_freshly_read=True,
  complete_runtime=pin(src[runtimekey]),callers=callers,targets=list(T.TARGETS),all_original_caller_bodies_unchanged=True,new_helper_exactly_two_local_callers=True,
  new_native_qualification=False,source_admission=False)))
 a=M.parse_source(before,unit=True);b=M.parse_source(after,unit=True)
 contract=dict(schema="r46-graph-classification-owner27-compile-contract-v1",owner="scan3920v1_27",limits=M.LIMITS,frozen4410_index=q["parent_static"],
  before=dict(whole=pin(before),counts=proof["counts"]["before"]),after=dict(whole=pin(after),counts=proof["counts"]["after"]),
  changed_functions=functions,new_functions={T.HELPER:helperp},new_imports=[],new_import_providers={},
  changed_function_abis={n:repr(a["signatures"][n])for n in T.TARGETS},new_function_abis={T.HELPER:repr(b["signatures"][T.HELPER])},
  new_exported_functions=[T.HELPER],exports_before=a["exports"],exports_after=b["exports"],whole_owner_inverse=inverse,
  unchanged_external_import_slots=[dict(name=n,ordinal=i,signature=repr(a["signatures"][n]))for i,n in enumerate(a["signatures"])if n in a["imports"]],
  symbol_names=sorted(set(a["definitions"])|set(b["definitions"])),
  external_call_sites={label:sum(t.decode()in parsed["imports"]for t in M.CALL.findall(raw))for label,raw,parsed in(("before",before,a),("after",after,b))})
 contractp=put(O/"SOURCE_CONTRACT.json",enc(contract))
 rootreview=put(O/"ROOT_INDEPENDENT_JS_REVIEW.json",enc(q["root_review"]))
 finish_watch();inputp=put(O/"ALL_INPUTS.json",enc(watch))
 report=dict(status="PASS_FINITE_GRAPH_CLASSIFICATION_SHARED_STATIC_ONLY",source_contract=contractp,complete_scope=scope,frozen4410_index=q["parent_static"],
  unchanged_existing_functions=111,no_actual_source_cold_native_Torch_or_compiler=True,original14limits=M.LIMITS,
  whole_owner_before=pin(before),whole_owner_after=pin(after),counts=proof["counts"],effects=effects,all154_original_block_contexts_verified=True,
  original239_ops_and_four_reads_plus_checked_shift_order_preserved=True,all_three_boolean_assignments_replayed=True,
  complete_original_parser_and_derived_prefix_inverse=dp,all_inputs=inputp,root_independent_review=rootreview,whole_image_capacity_closed=False)
 reportp=put(O/"REPORT.json",enc(report))
 hand=dict(status="FINITE_STATIC_CANDIDATE_READY_FOR_OWNER27_COMPILE",source_contract=contractp,report=reportp,scope=scope,original_scope_authority=scope,
  before=beforep,after=afterp,functions=functions,new_helper=helperp,transform=tools["TRANSFORM.py"],verifier=tools["INDEPENDENT_VERIFIER.py"],parser=tools["TYPED_PARSER.py"],builder=bp,
  effects=effects,parent_static=q["parent_static"],whole_owner_inverse=inverse,source_admission=False,cold=False,native=False,Torch=False,Git_writes=False)
 hp=put(O/"HANDOFF.json",enc(hand));print(json.dumps(dict(status=report["status"],handoff=hp,report=reportp,source_contract=contractp,before=beforep,after=afterp,callers=len(callers),source_files=len(src),client_files=len(cli)),sort_keys=True))
except BaseException as e:
 put(O/"FAILURE.json",enc(dict(error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc(),all_inputs=watch)));raise
