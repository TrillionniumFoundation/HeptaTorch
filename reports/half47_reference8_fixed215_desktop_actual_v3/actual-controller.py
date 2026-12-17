import os,sys,json,hashlib,importlib.util,inspect,pathlib,fcntl,time,traceback
from pathlib import Path
payload=json.load(sys.stdin)
out=Path("/data/heptatorch-half47-lowrank8-fixed215-reference-v3-supervised")
out.mkdir(parents=True,exist_ok=False)
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
def need(v,m):
 if not v:raise AssertionError(m)
save(out/"request-context.json",payload)
with (out/"actual-controller.py").open("x") as f:f.write(payload["controller_source"])
report={"schema":"heptatorch.Half47.exact-original-eight-current-desktop-supervision.v3","status":"RUNNING","original47_qualified":False,"original239_qualified":False,"old_request_histories_remain_unknown":True,"old_requests_replayed":False,"native_executed":False,"actual_controller_pid":os.getpid(),"actual_controller_argv":list(sys.orig_argv)}
try:
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual -I -S -B new controller")
 need(hashlib.sha256(payload["controller_source"].encode()).hexdigest()==payload["controller_pin"]["sha256"],"entire caller-fixed physical controller")
 need(sys.orig_argv[-2:]==["-c",payload["controller_source"]],"saved controller is the entire actual -c source, without argv substitution")
 fixed=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2")
 eight=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/half47_reference8_ci_v3")
 environment=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json")
 env_sha="0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0"
 source_sha="bf4860694235b8126f844b5f4594b527bbbc4895a03ab5d96993b0cb35dd2cf6"
 for job,digest in (("1a282d392fb-774e-c38","63b0ae430dcb6270c041d25b9ed8f9666c5d38e1357c296a3b58590c576aa495"),("1a282d9e569-774e-ca4","96ba28d6d2593a2e5823a2686ff1f555caf56719cc57466aeb1a221b20590c05")):
  fence=payload["official_fences"][job]
  need(fence["job_id"]==job and fence["request_digest"]==digest and fence["state"]=="retired_unobserved" and fence["future_original_launch_fenced"] is True and fence["historical_execution_outcome"]=="unknown","exact original future fence with historical unknown retained")
 raw=(fixed/"common.py").read_bytes();need(hashlib.sha256(raw).hexdigest()=="a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471","whole original common")
 spec=importlib.util.spec_from_file_location("half8_desktop_v3_original_common",fixed/"common.py");C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
 inputs=C.source_manifest(fixed,"39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46")
 inputs.update(C.source_manifest(eight,source_sha))
 env_raw=C.read(environment);need(hashlib.sha256(env_raw).hexdigest()==env_sha,"same sole actual qualified environment")
 inputs[str(environment)]=C.identity(environment);env=json.loads(env_raw)
 prefix=Path(env["private_prefix"]);target=str(eight/"run.py")
 old_outputs=[Path("/data/heptatorch-half47-lowrank8-fixed215-reference-v1"),Path("/data/heptatorch-half47-lowrank8-fixed215-reference-v2-after-fence")]
 probe={"observed_unix_ns":time.time_ns(),"historical_execution_outcomes_remain_unknown":True,"old_outputs":{str(p):p.exists() for p in old_outputs},"matching_current_processes":[],"same_uid_processes_read":0,"same_uid_read_errors":[]}
 for path in Path("/proc").iterdir():
  if not path.name.isdecimal():continue
  try:
   if path.stat().st_uid!=os.getuid():continue
   argv=(path/"cmdline").read_bytes().split(b"\0");probe["same_uid_processes_read"]+=1
   if target.encode() in argv or any(str(p).encode() in argv for p in old_outputs):
    probe["matching_current_processes"].append({"pid":int(path.name),"argv":[a.decode("utf-8","backslashreplace") for a in argv if a]})
  except FileNotFoundError:pass
  except (OSError,PermissionError) as e:probe["same_uid_read_errors"].append({"pid":path.name,"type":type(e).__name__,"message":str(e)})
 with (prefix/"strict-oracle.lock").open("rb") as lock:
  st=os.fstat(lock.fileno());probe["lock_identity"]={"dev":st.st_dev,"ino":st.st_ino,"mode":st.st_mode}
  try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);probe["lock_available_observed"]=True;fcntl.flock(lock,fcntl.LOCK_UN)
  except BlockingIOError:probe["lock_available_observed"]=False
 save(out/"independent-current-output-process-lock-probe.json",probe)
 need(not any(probe["old_outputs"].values()) and not probe["matching_current_processes"] and not probe["same_uid_read_errors"] and probe["lock_available_observed"] is True,"independent current exact old-output/complete process/lock observation before any new reference")
 process=C.module(fixed/"basis-process.py","half8_desktop_v3_original_process",dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"))
 stages=[]
 for phase in ("actual","pure"):
  if phase=="actual":
   command=[sys.executable,"-I","-S","-B",str(eight/"run.py"),"--environment",str(environment),"--environment-sha256",env_sha,"--source-manifest-sha256",source_sha,"--output",str(out/"actual8")]
   expected="PASS_EIGHT_ACTUAL_REFERENCE_PROCESS_AND_COMPLETE17467_12567_CUSTODY";result=out/"actual8/report.json"
  else:
   command=[sys.executable,"-I","-S","-B",str(eight/"read.py"),"--actual",str(out/"actual8"),"--environment",str(environment),"--environment-sha256",env_sha,"--source-manifest-sha256",source_sha,"--output",str(out/"pure8")]
   expected="PASS_ALL_EIGHT_ACTUAL_REFERENCES_LIFECYCLES_AND_COMPLETE_CUSTODY_WITHOUT_PROCESS";result=out/"pure8/report.json"
  directory=out/"outer-processes"/phase;directory.mkdir(parents=True)
  intent={"argv":command,"cwd":str(eight),"timeout_seconds":2400};save(directory/"request-intent.json",intent)
  inspect.signature(process.execute).bind(command,directory,2400,cwd=eight,mirror_stderr=False)
  receipt=process.execute(command,directory,2400,cwd=eight,mirror_stderr=False)
  stages.append({"phase":phase,"intent":intent,"receipt":receipt})
  need(C.complete_receipt(receipt,command) and json.loads(C.read(directory/"runner.json"))==receipt,"complete actual original supervisor/reader terminal")
  for channel in ("stdout","stderr"):
   need(C.simple(C.identity(directory/("runner."+channel)))==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"both complete unchanged actual process streams")
  raw=C.read(result);value=json.loads(raw);stages[-1]["report"]=C.bytes_pin(raw)
  need(value["status"]==expected and value["original47_qualified"] is False and value["original239_sequential_qualified"] is False and value["native_executed"] is False,"unchanged whole original finite8 result and scope")
  if phase=="actual":
   need(value["mathematical_reference_population"]==8 and value["entire_before_after_custody_equal"] is True and value["lock_held_during_later_native_or_pure_gates"] is False,"all8 actual and full before/after, with original reference lock released")
  else:
   need(value["cases"]==8 and value["audit"]==dict(process_attempts=0,Torch_import_attempts=0),"all8 earliest-audit independent complete pure reader")
 C.unchanged(inputs)
 report.update(status="PASS_UNCHANGED_ORIGINAL_EIGHT_ACTUAL_AND_INDEPENDENT_PURE_WITH_SAME_FIXED_PREFIX",stages=stages,complete_inputs=inputs,environment=C.bytes_pin(env_raw),original_reference_source_manifest_sha256=source_sha,all_complete_inputs_unchanged=True,reference_lock_released=True,original_numerical_denominator=47,original_entry_denominator=239,mathematical_reference_cases=8)
except BaseException as e:
 report.update(status="FAIL_NEW_ORIGINAL_EIGHT_SUPERVISION",error={"type":type(e).__name__,"message":str(e),"traceback":traceback.format_exc()})
 if "stages" in locals():report["stages"]=stages
save(out/"report.json",report)
print(json.dumps({k:report.get(k) for k in ("status","mathematical_reference_cases","reference_lock_released","environment","error")}),flush=True)
raise SystemExit(0 if report["status"].startswith("PASS_") else 1)
