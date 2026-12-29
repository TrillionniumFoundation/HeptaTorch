"""Reject complete warning-prefix corruptions using unchanged current client callables."""
import ast,copy,hashlib,importlib,json,math,resource,signal,sys,textwrap,time,traceback,types,warnings,zlib
from pathlib import Path
Q=json.loads("{\"output\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/client-warning-prefix-controls-v1\",\"files\":{\"source\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/SOURCE.py\",\"bytes\":46957,\"sha256\":\"0c91b110f862e81b87ec960c02059ef1b4fbff6b28c102c0c083c23bd03a40d2\"},\"fixture\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1.CLIENT_WARNING_FIXTURE.v4.py\",\"bytes\":11640,\"sha256\":\"70c965fdc5d04bda1756fc238ff8384361528fd0a859138b1011d81802766519\"},\"original_model\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/controls-v5a-prep2/semantic_core/CLIENT_SEMANTICS.py\",\"bytes\":14723,\"sha256\":\"058e932a08f77c257a491f6ae8b158e68a0c826dc384bf20d23a670f425199c3\"},\"support\":{\"bytes\":40320,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/current-client-spec-factory-v1/CURRENT_MODEL_SUPPORT_INDEX.json\",\"sha256\":\"a3544268c34a7d2a1338384d4b9382a5f9bd7779a6ab5ac95f41ac7386c203c1\"},\"passed_report\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/current-client-original160-diagnostic-v5/REPORT.json\",\"bytes\":5373,\"sha256\":\"2eae43b51b94c779c373afbe82524e8f3e8b0b13aab9c47d5a9120e23b201c9e\"},\"passed_model\":{\"bytes\":226746,\"path\":\"/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/current-client-original160-diagnostic-v5/COMPLETE_CURRENT_CLIENT_MODEL.json.zlib\",\"sha256\":\"cf888a847ba3dc431cde806c53a07c5ac3ce2fa9bdc6504f8604c2114f2336c4\"}},\"decoded\":{\"bytes\":14845600,\"sha256\":\"99edce9a95781a382e4bd72fac2c22015212d4c8e6ecb67a81d821d47241698a\"}}")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(p):return{k:p[k]for k in("bytes","sha256")}
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(name,b,path):
 m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),"exec"),m.__dict__);return m
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(60)
clock=time.monotonic_ns();cpu=time.process_time_ns();out=Path(Q["output"]);out.mkdir(parents=True,exist_ok=False)
sr=Path(Q["files"]["source"]["path"]).read_bytes();need(pin(sr)==ident(Q["files"]["source"]),"whole original SOURCE reader")
S=module("_source_prefix_reader",sr,Q["files"]["source"]["path"])
inputs={n:S.read(p["path"],p)for n,p in Q["files"].items()};self_raw=S.read(Path(__file__))
R=dict(schema="r47.current47.complete-warning-prefix-negative-controls.v1",status="FAIL_PREFIX_CONTROLS",controller=dict(path=str(Path(__file__).absolute()),**pin(self_raw)),inputs=Q["files"],complete_original160_diagnostic=Q["files"]["passed_report"],original_model_population_not_replaced=True,real_client_helpers_unmodified=True,full_SOURCE_admission=None,cold_qualification=None,native_qualification=None,SOURCE_executed=False,native_executed=False,Torch_executed=False)
support=json.loads(inputs["support"]);actual_clients={}
for role in("canonical_client14","client14"):
 need(len(support[role])==14,"whole fourteen current client support members")
 for name,p in support[role].items():actual_clients[p["path"]]=S.read(p["path"],p)
try:
 previous=json.loads(inputs["passed_report"]);need(previous["status"]=="PASS_CURRENT_DERIVED_CLIENT_ALL_ORIGINAL160_POPULATIONS_DIAGNOSTIC_ONLY","actual full original diagnostic PASS retained")
 raw=zlib.decompress(inputs["passed_model"]);need(pin(raw)==Q["decoded"],"complete previous current result decoded");complete=json.loads(raw)
 original=module("_whole_original_client_model",inputs["original_model"],Q["files"]["original_model"]["path"])
 source=inputs["original_model"].decode();tree=ast.parse(source);lines=source.splitlines(keepends=True);extracted={}
 for name,kind in(("meta",ast.FunctionDef),("FakeTensor",ast.ClassDef),("FakeSession",ast.ClassDef)):
  found=[n for n in ast.walk(tree)if isinstance(n,kind)and n.name==name];need(len(found)==1,"unique complete original fixture callable "+name);n=found[0]
  whole="".join(lines[n.lineno-1:n.end_lineno]);dedented=textwrap.dedent(whole)
  need(ast.dump(ast.parse(dedented).body[0],include_attributes=False)==ast.dump(n,include_attributes=False),"only lexical indentation removed")
  extracted[name]=dict(whole_utf8=whole,dedented_utf8=dedented,original_pin=pin(whole.encode()),compiled_pin=pin(dedented.encode()))
 A=module("_current_warning_adapter_negative",inputs["fixture"],Q["files"]["fixture"]["path"])
 results=[];baselines=[];source_relations=[]
 for row in complete["clients"]:
  role=row["role"]
  for name in list(sys.modules):
   if name=="heptatorch"or name.startswith("heptatorch."):del sys.modules[name]
  package=types.ModuleType("heptatorch");package.__path__=[str(Path(support[role]["heptatorch/_tensor.py"]["path"]).parent)];sys.modules["heptatorch"]=package
  current=importlib.import_module("heptatorch._tensor");ns=dict(original.__dict__);ns.update(module=current,NativeError=current.NativeError,ProtocolError=current.ProtocolError)
  for name in("meta","FakeTensor","FakeSession"):exec(compile(extracted[name]["dedented_utf8"],"<original-"+name+">","exec"),ns)
  OriginalTensor,OriginalSession=ns["FakeTensor"],ns["FakeSession"]
  Tensor,Session=A.bind(current,OriginalTensor,OriginalSession,ns["meta"])
  def run(cid):
   choices=[p for p in row["complete_warning_inspection_prefixes"]if p["method_role"]=="current_after"and p["original_input"]["record_plan"]is not None and p["original_input"]["record_plan"]["id"]==cid]
   need(len(choices)==3,"all original three backward invocations retained");reference=choices[0];i=reference["original_input"]
   session=Session(i["status"],record_plan=i["record_plan"]);session.requires_warning_inspection=True;t=Tensor(session,1,i["output"]);g=Tensor(session,2,i["seed"])if i["seed"]is not None else None
   with warnings.catch_warnings(record=True)as captured:
    warnings.simplefilter("always")
    try:observed=dict(kind="value",value=current.Tensor.backward(t,g,retain_graph=i["retain_graph"]),warnings=[])
    except Exception as e:observed=dict(kind="error",error=dict(type=type(e).__name__,qualified_type=type(e).__module__+"."+type(e).__qualname__,message=str(e)),warnings=[])
    observed["warnings"]=[str(w.message)for w in captured]
   fixed=[f for f in row["fixed"]if f["case_id"]==cid and f["backward_index"]==0];need(len(fixed)==1 and observed==fixed[0]["candidate"]==fixed[0]["expected"],"full original expected error on independent real-method replay")
   proof=session.validate_completed_inspection();need(proof=={k:reference[k]for k in proof},"entire independent replay prefix, responses, leases and primary suffix equal actual full diagnostic")
   return session,dict(role=role,case_id=cid,input=i,observed=observed,proof=proof)
  for cid in(2377,2786):
   session,baseline=run(cid);baselines.append(baseline)
   changes=["missing_frame","reordered_frames","response_byte","response_value","extra_main_frame","missing_main_frame","suppressed_prefix","owner_map_residue","weak_node_residue","status_changed"]
   if cid==2786:changes+=["lease_leak","double_release_event","unreleased_lease_with_balanced_events","actual_second_release"]
   for change in changes:
    session,baseline=run(cid);held=None
    if change=="missing_frame":session.trace.pop(0);session.frames.pop(0)
    elif change=="reordered_frames":
     session.trace[0],session.trace[1]=session.trace[1],session.trace[0];session.frames[0],session.frames[1]=session.frames[1],session.frames[0]
    elif change=="response_byte":
     payload=bytearray.fromhex(session.frames[0]["response"]["payload_hex"]);need(payload,"nonempty actual prefix payload");payload[-1]^=1;session.frames[0]["response"]["payload_hex"]=payload.hex()
    elif change=="response_value":session.frames[0]["response"]["value"]^=1
    elif change=="extra_main_frame":session.trace.append(copy.deepcopy(A.application_trace(session.trace)[0]))
    elif change=="missing_main_frame":session.trace.pop(next(i for i,c in enumerate(session.trace)if c[0]in(57,58)))
    elif change=="suppressed_prefix":session.trace=A.application_trace(session.trace);session.frames=[]
    elif change=="owner_map_residue":session._native_graph_owners["unreleased-inspection-owner"]=1
    elif change=="weak_node_residue":
     class Held:pass
     held=Held();session._grad_nodes[("unexpected-held-node",1)]=held
    elif change=="status_changed":session.status+=1
    elif change=="lease_leak":
     session.leases[session.node_lease]=1;session.events=[e for e in session.events if not(e["action"]=="release"and e["lease"]==session.node_lease)]
    elif change=="double_release_event":session.events.append(dict(action="release",lease=session.node_lease))
    elif change=="unreleased_lease_with_balanced_events":session.leases[session.node_lease]=1
    try:
     if change=="actual_second_release":
      with session._gate:session._graph_command(41,(session.node_lease,))
     else:session.validate_completed_inspection()
    except AssertionError as e:failure=dict(type=type(e).__name__,message=str(e))
    else:raise AssertionError("accepted damaged complete prefix "+role+" "+change)
    results.append(dict(role=role,case_id=cid,mutation=change,rejected=True,failure=failure,entire_trace=session.trace,complete_response_frames=session.frames,lease_events=session.events,lease_counts=session.leases))
   original_warning=set(current._TRANSPOSE_WARNED)
   try:
    current._TRANSPOSE_WARNED.add("complex32-allocation")
    try:A.bind(current,OriginalTensor,OriginalSession,ns["meta"])
    except AssertionError as e:failure=dict(type=type(e).__name__,message=str(e))
    else:raise AssertionError("accepted premarked complex32 warning shortcut")
   finally:
    current._TRANSPOSE_WARNED.clear();current._TRANSPOSE_WARNED.update(original_warning)
   need(set(current._TRANSPOSE_WARNED)==original_warning and "complex32-allocation"not in original_warning,"negative-only injection wholly restored before any valid replay")
   results.append(dict(role=role,case_id=cid,mutation="premarked_warning_rejected_at_bind",rejected=True,failure=failure,only_negative_injection=True,warning_state_fully_restored=True))
  source_relations.append(dict(role=role,current_tensor=support[role]["heptatorch/_tensor.py"],rankn=support[role]["heptatorch/_rankn.py"],complete14=support[role]))
 need(len(baselines)==4 and len(results)==52 and all(x["rejected"]for x in results),"four whole baselines and all52 independently corrupted controls rejected")
 payload=dict(schema="r47.current47.complete-prefix-controls-proof.v1",source_relations=source_relations,original_fixture_extraction=extracted,baselines=baselines,negative_controls=results)
 raw=enc(payload);packed=zlib.compress(raw,6);need(zlib.decompress(packed)==raw,"whole prefix proof compression inverse")
 R.update(status="PASS_ALL52_COMPLETE_PREFIX_NEGATIVES_AND_FOUR_EXACT_BASELINES",baselines=len(baselines),negative_controls=len(results),per_role={role:sum(x["role"]==role for x in results)for role in("canonical_client14","client14")},complete_proof=dict(compressed=S.put(out/"COMPLETE_PREFIX_CONTROLS.json.zlib",packed),decoded=pin(raw)),no_valid_replay_warning_premarked=True,all_real_client_helpers_and_original_fake_methods_unchanged=True)
except BaseException as e:R.update(error=type(e).__name__+": "+str(e),traceback=traceback.format_exc())
for p,b in actual_clients.items():need(S.read(p,pin(b))==b,"whole current client28 support unchanged")
for name,b in inputs.items():need(S.read(Q["files"][name]["path"],Q["files"][name])==b,"whole prefix control inputs unchanged")
need(S.read(Path(__file__),pin(self_raw))==self_raw,"whole prefix controller unchanged")
R.update(elapsed_ns=time.monotonic_ns()-clock,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=dict(cpu_seconds=30,wall_alarm_seconds=60,memory_max_bytes=1073741824))
rp=S.put(out/"REPORT.json",R);print(json.dumps(dict(status=R["status"],report=rp),sort_keys=True),flush=True);signal.alarm(0)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
