import ast,hashlib,json,os,re,stat,sys,traceback,types
from pathlib import Path
Q=json.load(sys.stdin);O=Path(Q["output"]);O.mkdir(parents=True,exist_ok=False)
F=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns");WATCH={};OUT={}
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def audit(event,args):
 if event=="subprocess.Popen"or event.startswith(("socket.","os.exec","os.spawn"))or event in("os.system","os.fork","os.forkpty"):raise PermissionError("finite static proposal only")
 if event=="open":
  p,m,f=args;writing=isinstance(f,int)and f&(os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND)or isinstance(m,str)and any(c in m for c in"wax+")
  if writing:assert isinstance(p,(str,bytes,os.PathLike))and Path(os.fsdecode(p)).absolute().is_relative_to(O),(event,p)
 if event in("os.remove","os.rmdir","os.rename","os.link","os.symlink","os.chmod"):raise PermissionError("no existing mutation")
 if event=="os.mkdir":assert Path(os.fsdecode(args[0])).absolute().is_relative_to(O)
sys.addaudithook(audit)
def read(p,expected=None):
 if isinstance(p,dict):expected=p;p=p["path"]
 p=Path(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),str(p)
 with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb")as f:
  a=os.fstat(f.fileno());assert stat.S_ISREG(a.st_mode)and a.st_nlink==1,str(p)
  ph={k:str(getattr(a,k))for k in F};b=f.read()
  assert ph=={k:str(getattr(os.fstat(f.fileno()),k))for k in F}
 assert ph=={k:str(getattr(p.lstat(),k))for k in F}
 if expected:assert pin(b)=={k:expected[k]for k in("bytes","sha256")},str(p)
 value=dict(**pin(b),physical=ph);assert str(p)not in WATCH or WATCH[str(p)]==value
 WATCH[str(p)]=value;return b
def put(name,b):
 if not isinstance(b,bytes):b=enc(b)
 p=O/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b
 v=dict(path=str(p),**pin(b));OUT[name]=v;return v
def module(name,raw,path):
 m=types.ModuleType(name);m.__file__=path;exec(compile(raw,path,"exec"),m.__dict__);return m
def counts(p,b):return dict(functions=p["functions"],signatures=len(p["signatures"]),blocks=p["blocks"],instructions=p["instructions"],source_bytes=len(b))
def inverse_check(pair):
 s=pair["whole_before"]
 for e in pair["edits"]:
  at=e["offset"];assert s[at:at+len(e["before"])]==e["before"]
  s=s[:at]+e["after"]+s[at+len(e["before"]):]
 assert s==pair["whole_after"]
 for e in reversed(pair["edits"]):
  at=e["offset"];assert s[at:at+len(e["after"])]==e["after"]
  s=s[:at]+e["before"]+s[at+len(e["after"]):]
 assert s==pair["whole_before"]
try:
 cp=put("CONTROLLER.py",Q["controller_utf8"].encode());qp=put("REQUEST.json",enc(Q))
 Traw=Q["transform_utf8"].encode();Vraw=Q["verifier_utf8"].encode()
 tp=put("TRANSFORM.py",Traw);vp=put("INDEPENDENT_VERIFIER.py",Vraw)
 PB=read(Q["parser"]);pp=put("READBUF_TYPED_PARSER.py",PB)
 BB=read(Q["builder"]);builder=put("build.py",BB)
 T=module("cascade_transform",Traw,tp["path"]);V=module("independent_complete_cascade",Vraw,vp["path"])
 P=module("frozen_symbolic_parser",PB,pp["path"]);M=module("frozen_unit_builder",BB,builder["path"])
 # Preserve the failed expectation check and every actual runtime byte.
 prior=Q["prior_attempt"];sj=Path(prior["directory"]);records={}
 for name in("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"):
  raw=read(sj/name);records[name]=dict(path=str(sj/name),**pin(raw),raw_hex=raw.hex())
 oldQ=json.loads(bytes.fromhex(records["stdin.bin"]["raw_hex"]))
 oldC=oldQ["controller_utf8"];assert read(prior["output"]+"/CONTROLLER.py")==oldC.encode()
 oldQR=read(prior["output"]+"/REQUEST.json");assert oldQR==enc(oldQ)
 assert oldQ["transform_utf8"]==Q["transform_utf8"]and oldQ["verifier_utf8"]==Q["verifier_utf8"]
 assert oldQ["expected_candidate"]=={"bytes":399107,"sha256":"4013deabf6da7335f5cdb4c76e306c204ef2ce69da46ccbb6817ec55a1ffb3ce"}
 assert records["stdout.log"]["bytes"]==0 and records["stderr.log"]["bytes"]==192
 assert bytes.fromhex(records["stderr.log"]["raw_hex"]).endswith(b"AssertionError\n")
 assert prior["status"]["job_id"]==prior["job_id"]and prior["status"]["launch_nonce"]==prior["launch_nonce"]
 assert prior["status"]["exit_code"]==1 and prior["status"]["output_complete"]and prior["status"]["output_durable"]and prior["status"]["terminal_publication_confirmed"]
 assert prior["launch_nonce"].encode()in b"".join(bytes.fromhex(records[n]["raw_hex"])for n in("request.json","exit.json","exit.witness.json"))
 failure=read(prior["output"]+"/FAILURE.json");failurej=json.loads(failure)
 assert failurej["error_type"]=="AssertionError"and failurej["outputs"]["CONTROLLER.py"]["sha256"]==pin(oldC.encode())["sha256"]
 def whole_repair(before,after):
  import difflib
  aa=before.splitlines(keepends=True);bb=after.splitlines(keepends=True)
  ap=[0];bp=[0]
  for x in aa:ap.append(ap[-1]+len(x))
  for x in bb:bp.append(bp[-1]+len(x))
  edits=[]
  for tag,i,j,k,l in difflib.SequenceMatcher(None,aa,bb,autojunk=False).get_opcodes():
   if tag!="equal":edits.append(dict(old_offset=ap[i],new_offset=bp[k],before="".join(aa[i:j]),after="".join(bb[k:l])))
  f=before
  for e in reversed(edits):
   i=e["old_offset"];assert f[i:i+len(e["before"])]==e["before"];f=f[:i]+e["after"]+f[i+len(e["before"]):]
  assert f==after
  for e in reversed(edits):
   i=e["new_offset"];assert f[i:i+len(e["after"])]==e["after"];f=f[:i]+e["before"]+f[i+len(e["after"]):]
  assert f==before
  return dict(whole_before=before,whole_after=after,edits=edits,complete_both_directions=True)
 history=put("ORIGINAL_STATIC_FAILURE_AND_COMPLETE_REPAIR.json",dict(
  original_job=prior,all6_complete_runtime_records=records,original_failure_complete_hex=failure.hex(),
  controller=whole_repair(oldC,Q["controller_utf8"]),request=whole_repair(oldQR.decode(),enc(Q).decode()),
  immutable_transform_and_verifier_same=True,
  reason="The original in-session expected owner placed the two newly added helpers in the opposite export and definition order. The actual transform is preserved; only its expected whole-owner identity and isolated output/history wiring are corrected.",
  original_failure_not_a_source_or_compiler_failure=True))
 S=json.loads(read(Q["frozen4410_index"]))
 assert S["functions"]==4410 and S["unit_count"]==64 and len(S["source82"])==82 and len(S["client14"])==14
 rel="tools/current_runtime/source/units/scan3920v1_19.hepta"
 assert S["source82"][rel]==Q["owner_before"]
 assert S["source82"]["tools/current_runtime/source/runtime.hepta"]==Q["runtime"]
 original=read(Q["owner_before"]);runtime=read(Q["runtime"])
 a=M.parse_source(original,unit=True);rt=M.parse_source(runtime)
 assert rt["functions"]==4410 and a["functions"]==115 and len(a["signatures"])==227
 expected={
  "classnd3595_cascade":{"classnd3595_forward_reduced":2},
  "classweight3471_cascade":{"classweight3471_forward_reduced":2},
  "classnd3595_forward_reduced":{"classnd3595_nll":1},
  "classweight3471_forward_reduced":{"classnd3595_previous_classweight3471_nll":1},
 }
 incoming={}
 for target,wanted in expected.items():
  needle=('{"function":"'+target+'"}').encode()
  sites={n:b.count(needle)for n,b in rt["definitions"].items()if needle in b}
  assert sites==wanted,(target,sites)
  assert rt["definitions"][target]==a["definitions"][target]
  incoming[target]={n:dict(count=c,whole=pin(rt["definitions"][n]))for n,c in sites.items()}
 scope_bodies={}
 for name,p in Q["scope_function_pins"].items():
  raw=rt["definitions"][name];assert pin(raw)==p,(name,p,pin(raw))
  scope_bodies[name]=raw.decode()
  if name in a["definitions"]:assert a["definitions"][name]==raw
 candidate,pair=T.transform(original.decode());candidate=candidate.encode();b=M.parse_source(candidate,unit=True)
 assert pin(candidate)==Q["expected_candidate"]
 # Reconstruct the unexecuted in-session export/definition ordering which supplied v1's expected hash.
 draft=candidate.decode();order_edits=[]
 for old,new in(
  (","+T.SHARED+","+T.COUNT+")",","+T.COUNT+","+T.SHARED+")"),
  (pair["new_functions"][T.SHARED]+pair["new_functions"][T.COUNT],pair["new_functions"][T.COUNT]+pair["new_functions"][T.SHARED])):
  assert draft.count(old)==1
  at=draft.index(old);order_edits.append(dict(offset=at,before=old,after=new));draft=draft[:at]+new+draft[at+len(old):]
 assert pin(draft.encode())==oldQ["expected_candidate"]
 back=draft
 for e in reversed(order_edits):
  i=e["offset"];assert back[i:i+len(e["after"])]==e["after"];back=back[:i]+e["before"]+back[i+len(e["after"]):]
 assert back.encode()==candidate
 order_correction=put("DRAFT_ONLY_HELPER_ORDER_EXPECTATION_CORRECTION.json",dict(
  actual_transform_output=pin(candidate),earlier_in_session_expected_order=pin(draft.encode()),
  actual_to_expected_complete_edits=order_edits,complete_two_direction_recovery=True,
  original_function_and_helper_bodies_identical=True,earlier_expected_variant_was_not_compiled_or_admitted=True))
 assert b["functions"]==117 and len(b["signatures"])==229
 assert all(b["signatures"][n]==sig for n,sig in a["signatures"].items())
 assert [n for n in b["signatures"]if n in a["signatures"]]==list(a["signatures"])
 assert b["imports"]==a["imports"]and list(b["imports"])==list(a["imports"])
 assert set(b["definitions"])-set(a["definitions"])=={T.SHARED,T.COUNT}
 assert {n for n in a["definitions"]if a["definitions"][n]!=b["definitions"][n]}==set(T.MODES)
 assert b["exports"]==a["exports"]+[T.SHARED,T.COUNT]and set(b["exports"])==set(b["definitions"])
 assert sum(a["definitions"][n]==b["definitions"][n]for n in a["definitions"])==113
 for name in scope_bodies:
  if name in a["definitions"]:assert a["definitions"][name]==b["definitions"][name]
 effect=V.complete(P,pair["before_functions"],pair["after_functions"],pair["new_functions"],
  scope_bodies["capacity_f32_nll_dimensions_r46_v1"])
 assert len(effect["wrappers"])==2 and all(r["complete_blocks"]==22 for r in effect["wrappers"].values())
 assert {n:r["ordered_events"]for n,r in effect["wrappers"].items()}=={"classnd3595_cascade":45,"classweight3471_cascade":76}
 scope=V.scope(P,scope_bodies,incoming)
 assert a["blocks"]==1031 and b["blocks"]==1016 and a["instructions"]==4613 and b["instructions"]==4509
 assert len(original)==410988 and len(candidate)==399107
 # Only two original functions change; all shape/selected-value/Saved/guard callees are whole-byte identical.
 assert scope_bodies["r43_local_getw_scan3920v1_15"].replace("r43_local_getw_scan3920v1_15","r43_local_getw_scan3920v1_19")==scope_bodies["r43_local_getw_scan3920v1_19"]
 assert 'const() {"value":4}'in scope_bodies["valid"]and'compare.gt('in scope_bodies["valid"]
 assert '{"function":"resize_inplace_geometry_admit_v1"}'in scope_bodies["valid"]
 assert '{"function":"valid"}'in scope_bodies["valid_f32"]and'{"function":"tensor_dtype"}'in scope_bodies["valid_f32"]
 assert scope_bodies["classnd3595_admit"].encode()==rt["definitions"]["classnd3595_admit"]
 fs={}
 for side,group in(("before",pair["before_functions"]),("after",pair["after_functions"]),("new",pair["new_functions"])):
  fs[side]={n:put("functions/"+side+"/"+n+".hepta",raw.encode())for n,raw in group.items()}
 original_scope_files={n:put("functions/existing/"+n+".hepta",raw.encode())for n,raw in scope_bodies.items()}
 op=put("owner19-before.hepta",original);np=put("owner19-after.hepta",candidate)
 inverse_check(pair)
 ip=put("COMPLETE_FUNCTION_AND_OWNER_FORWARD_INVERSE.json",pair)
 ep=put("COMPLETE_44_BLOCK_ORDERED_EFFECTS.json",effect)
 sp=put("COMPLETE_CURRENT_CALLERS_GUARDS_AND_OPAQUE_CALLEES.json",dict(
  frozen4410_index=Q["frozen4410_index"],runtime=Q["runtime"],owner_before=Q["owner_before"],
  **scope,original_scope_files=original_scope_files,
  current_admit_is4789_bytes_not_historical4887=pin(scope_bodies["classnd3595_admit"].encode()),
  new_shared_mode0_weighted_mode1_nd_only=True,
  all_other113_owner_functions_unchanged=True,
  high_rank_F64_geometry_and_all_native_API_not_modified=True))
 def ext(p):
  return sum(t.decode()in p["imports"]for raw in p["definitions"].values()for t in M.CALL.findall(raw))
 external=dict(before=ext(a),after=ext(b));assert external=={"before":759,"after":733}
 slots=[dict(name=n,ordinal=i,signature=repr(sig))for i,(n,sig)in enumerate(a["signatures"].items())if n in a["imports"]]
 assert slots==[dict(name=n,ordinal=i,signature=repr(sig))for i,(n,sig)in enumerate(b["signatures"].items())if n in a["imports"]]
 graph={n:sorted({t.decode()for t in M.CALL.findall(raw)})for n,raw in b["definitions"].items()}
 for start in(T.SHARED,T.COUNT):
  active=set();done=set()
  def walk(name):
   if name not in graph or name in done:return
   assert name not in active,("recursive new helper path",name)
   assert name not in T.MODES,("new helper reaches wrapper",name)
   active.add(name)
   for nxt in graph[name]:walk(nxt)
   active.remove(name);done.add(name)
  walk(start)
 contract=dict(schema="r46-finite-two-nll-cascade-owner19-compile-contract-v1",owner="scan3920v1_19",
  frozen4410_index=Q["frozen4410_index"],original_scope=sp,limits=M.LIMITS,
  before=dict(whole=pin(original),counts=counts(a,original)),after=dict(whole=pin(candidate),counts=counts(b,candidate)),
  changed_functions={n:dict(before=fs["before"][n],after=fs["after"][n])for n in T.MODES},
  changed_function_abis={n:repr(a["signatures"][n])for n in T.MODES},
  new_functions=fs["new"],new_function_abis={n:repr(b["signatures"][n])for n in(T.SHARED,T.COUNT)},
  new_imports=[],new_import_providers={},new_exported_functions=[T.SHARED,T.COUNT],
  exports_before=a["exports"],exports_after=b["exports"],unchanged_external_import_slots=slots,
  symbol_names=sorted(set(a["definitions"])|set(b["definitions"])),
  whole_owner_inverse=ip,complete_effect=ep,external_call_sites=external,
  shared_helper_parameters7_count_helper_parameters4_max_block16=True,
  new_call_edges={n:graph[n]for n in(*T.MODES,T.SHARED,T.COUNT)},
  new_call_frames_on_shared_and_count_paths=True,
  no_new_recursive_path=True,whole_runtime_stack_path_and_link_not_qualified=True,
  no_actual_source_cold_native_Torch_or_behavior=True)
 contractpin=put("SOURCE_CONTRACT.json",contract)
 for path,v in list(WATCH.items()):read(path,v)
 inputs=put("ALL_INPUTS.json",WATCH)
 report=dict(status="PASS_FINITE_TWO_NLL_CASCADE_SHARED_BODY_STATIC_ONLY",
  owner="scan3920v1_19",frozen4410_index=Q["frozen4410_index"],controller=cp,request=qp,
  transform=tp,verifier=vp,parser=pp,builder=builder,functions=fs,
  before=op,after=np,source_contract=contractpin,complete_effect=ep,complete_scope=sp,
  complete_forward_inverse=ip,all_inputs=inputs,original_failure_and_repair=history,draft_identity_correction=order_correction,
  counts_before=counts(a,original),counts_after=counts(b,candidate),external_call_sites=external,
  unchanged_existing_functions=113,existing_ABI_import_slots_and_owner_order_preserved=True,
  original14limits=M.LIMITS,shared_helper_parameters7_count_helper_parameters4_max_block16=True,
  both_complete22_block_effects_and_arbitrary_u64_returns_checked=True,
  expanded_ordered_event_counts={"classnd3595_cascade":45,"classweight3471_cascade":76},
  count_reads8_per_mode_dimensions9_weighted_and_double96_independent=True,
  no_actual_source_cold_native_Torch_or_compiler=True,
  machine_text_object_image_gain_unmeasured=True)
 rp=put("REPORT.json",report)
 handoff=put("HANDOFF.json",dict(status="FINITE_STATIC_CANDIDATE_READY_FOR_OWNER19_COMPILE",
  report=rp,controller=cp,request=qp,transform=tp,verifier=vp,parser=pp,builder=builder,
  before=op,after=np,functions=fs,source_contract=contractpin,scope=sp,effects=ep,whole_inverse=ip,
  all_inputs=inputs,original_failure_and_repair=history,draft_identity_correction=order_correction,existing_14_limits=M.LIMITS,actual_measurement=None))
 print(json.dumps(dict(handoff=handoff,report=rp,before=op,after=np,counts_before=report["counts_before"],
  counts_after=report["counts_after"],external_call_sites=external),sort_keys=True),flush=True)
except BaseException as e:
 put("FAILURE.json",dict(status="FAIL_FINITE_TWO_NLL_CASCADE_STATIC_PREPARATION",error_type=type(e).__name__,
  error=str(e),traceback=traceback.format_exc(),outputs=OUT,inputs=WATCH));raise
