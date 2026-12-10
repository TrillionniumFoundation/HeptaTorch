#!/usr/bin/env python3
"""Post-failure targeted diagnosis; no qualification and no source edits."""
from pathlib import Path
import argparse,fcntl,gc,hashlib,importlib.util,json,sys,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");ROOT=B/"HeptaTorch"
D=B/"integrated-activation1063/mixed-failure-diagnostics-v1"
OUT=D/"old1052-case804-and-reference-v1";LOCK=B/"oracle-replicas/parallel-v2/strict-oracle.lock"
def sha(raw):return hashlib.sha256(raw).hexdigest()
path=ROOT/"tools/current_runtime/integrated_activation1052_mixed/qualify.py"
raw=path.read_bytes();assert sha(raw)=="777119c3f7fdbe2cba5015642b3b4dcb568053a2c243923963755ad11d38d38d"
sp=importlib.util.spec_from_file_location("mixed804_original1052_producer",path)
p=importlib.util.module_from_spec(sp);sys.modules[sp.name]=p
exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),p.__dict__)
args=argparse.Namespace(build=B/"integrated-activation1052/two-cold-v2/native-1",
 second_build=B/"integrated-activation1052/two-cold-v2/native-2",output=OUT,oracle_lock=LOCK,
 expected_first_build_sha256="8129ac970431bb2493bf8f22d3136f4e116782ea80754cce7285068ca3c39004",
 expected_second_build_sha256="81e29c1303b5cb9f30e0810fd01d4363c6510fbf2a78debd4c5a3047393ffafb",
 expected_qualifier_sha256="777119c3f7fdbe2cba5015642b3b4dcb568053a2c243923963755ad11d38d38d",
 expected_source_contract_sha256="d010f8dc3ebc94f24bd29c5220e863126d4485a25123b15957e590b5ade1a918")
state=None;native=None;processes=[];finished=False
try:
 state=p.admit(args);strict,q,ctx=state["strict"],state["q"],state["ctx"]
 for source,pin in [(Path(__file__).resolve(),None),
  (D/"failed-case.json","fca44432b3b93be03b0c0df188bfab415969334da998a50c216ae3ae5a8b7c07"),
  (D/"failed-reference.json","9aabfcb0dcb2bbba9fb04deef87f88e46ee1caa826f9c59157ab620acb1fabb5")]:
  raw=source.read_bytes();digest=sha(raw);assert pin is None or digest==pin
  target=OUT/"source-inputs"/(digest+".bin")
  if target.exists():assert target.read_bytes()==raw
  else:target.write_bytes(raw);target.chmod(0o400)
  state["sources"][str(source)]=dict(bytes=len(raw),sha256=digest,mode=source.stat().st_mode&0o777,snapshot="source-inputs/"+digest+".bin")
 p.dump(OUT/"source-input-manifest.json",state["sources"])
 spec=state["cases"][804];oldref=json.loads((D/"failed-reference.json").read_bytes())
 assert spec==json.loads((D/"failed-case.json").read_bytes())==oldref["spec"]
 with LOCK.open("a+b") as lock:
  fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
  torch=strict.start_oracle(state,OUT)
  expected=state["gate"].observe(torch,state,spec)
  assert expected==oldref["expected"],"fresh real Torch exact complete original case804 reference"
  p.dump(OUT/"fresh-original-reference.json",dict(spec=spec,expected=expected))
  owners=q.Owners(OUT);Capture=q.capture_session_class(ctx["wire"])
  native=Capture(args.build/"heptatorch",OUT/"native-old1052-case804",owners)
  ctx["count"].initialize(ctx["prod"],ctx["wire"],native,ctx["Memory"],ctx["life"])
  original_run=native.run;retained_handles=[]
  def traced_run(commands,*extra,**kwargs):
   result=original_run(commands,*extra,**kwargs)
   if isinstance(commands,list):
    for command in commands:
     if isinstance(command,(tuple,list)) and len(command)>=2 and command[0]==93:retained_handles.append(command[1])
   return result
  native.run=traced_run;error=None;result=None;counters=p.new_counters()
  try:result=state["gate"].execute(state,native,spec,expected,counters)
  except Exception:error=traceback.format_exc()
  assert len(retained_handles)==4
  gradient_queries={};native.phase="post-original-gate-diagnostic-retained-queries"
  for name,handle in zip(state["gate"].labels(spec),retained_handles):
   value=native.run([(91,handle)])[0]["value"]
   gradient_queries[name]=dict(tensor_handle=handle,gradient_handle=value,present=bool(value))
  strict.finish_session(native,ctx,OUT,processes,"old1052-case804-diagnostic",804,int(error is None));native=None
  native_result=dict(original_full_gate_error=error,original_full_gate_result=result,numerical_checks_before_first_failure=counters,retained_gradient_queries=gradient_queries)
  p.dump(OUT/"old1052-native-result.json",native_result)
  probes=[]
  for mode in ("metadata-only","explicit-grad-fn","explicit-grad-fn-retain-again","new-forward-old-backward","new-forward-both-backward"):
   nodes=state["gate"]._torch_build(torch,state,spec)
   with torch.no_grad():nodes["root"].add_(1.0)
   state["gate"]._snapshots(strict,nodes,state["gate"].labels(spec)+["seed_root","seed"])
   details=dict(mode=mode,input_retains_grad_before=nodes["input"].retains_grad);new_target=None
   if mode.startswith("explicit-grad-fn"):
    details["current_grad_fn_type"]=type(nodes["input"].grad_fn).__name__
    if mode.endswith("retain-again"):nodes["input"].retain_grad()
   if mode.startswith("new-forward"):new_target=torch.nn.functional.tanhshrink(nodes["input"])
   nodes["n1"].backward(nodes["seed"],retain_graph=True)
   details["after_old_backward"]={name:None if nodes[name].grad is None else strict.snapshot(nodes[name].grad) for name in state["gate"].labels(spec)}
   if mode=="new-forward-both-backward":
    new_target.backward(nodes["seed"],retain_graph=True)
    details["after_new_backward"]={name:None if nodes[name].grad is None else strict.snapshot(nodes[name].grad) for name in state["gate"].labels(spec)}
   probes.append(details);p.dump(OUT/"reference-retain-refresh-probes.json",probes)
   print(json.dumps(dict(stage="actual-reference-retain-probe",mode=mode,input_old_gradient_present=details["after_old_backward"]["input"] is not None,
    input_new_gradient_present=details.get("after_new_backward",{}).get("input") is not None),sort_keys=True),flush=True)
   del nodes,new_target;gc.collect()
  custody=strict.finish_oracle(state,OUT);finished=True
 report=dict(status="TARGETED_DIAGNOSTIC_COMPLETE_NO_QUALIFICATION",original_index=804,old_source_sha256=p.SOURCE,old_native_sha256=state["profile"]["native_sha256"],
  unchanged_frozen_gate_sha256=state["own"]["inputs"]["gate.py"],fresh_original_reference_exactly_matches_recorded=True,
  native_result=native_result,reference_probes=probes,reference_custody=custody,native_processes=processes,owner_files=owners.records,
  native_processes_sha256=sha((OUT/"native-processes.json").read_bytes()),source_input_manifest_sha256=sha((OUT/"source-input-manifest.json").read_bytes()),
  numerical_qualification_transferred=False,full1092_pass=False)
 p.dump(OUT/"report.json",report)
 print(json.dumps(dict(path=str(OUT/"report.json"),sha256=sha((OUT/"report.json").read_bytes()),original_native_error=error,retained_queries=gradient_queries),sort_keys=True),flush=True)
except BaseException:
 error=traceback.format_exc();cleanup=[]
 if state is not None:
  if native is not None:
   try:state["strict"].finish_session(native,state["ctx"],OUT,processes,"diagnostic-failure",804,0)
   except BaseException:cleanup.append(traceback.format_exc())
  if "wheel" in state and not finished:
   try:state["strict"].finish_oracle(state,OUT)
   except BaseException:cleanup.append(traceback.format_exc())
 if OUT.is_dir():p.dump(OUT/"failure.json",dict(status="DIAGNOSTIC_INFRASTRUCTURE_FAIL",error=error,cleanup=cleanup,processes=processes))
 raise
