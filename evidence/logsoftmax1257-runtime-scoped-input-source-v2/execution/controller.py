#!/usr/bin/env python3
"""Run the unchanged462/243/37/3 original runtime and complete replay inside1800 seconds."""
import argparse,fcntl,hashlib,json,os,stat,sys,time,traceback,types
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");ROOT=B/"HeptaTorch"
Q=ROOT/"tools/current_runtime/logsoftmax_private_nan1257_runtime_qualification_v2"
SOURCE_OUTPUT=B/"logsoftmax1257-runtime-scoped-input-source-v2"
SOURCE_JOB="1a266ce8262-10ced-a9a1"
CONTRACT="488f7032f8370208b2cb1a9a5f93b2bc3ff39962d62849a24583df5235a938c1"
PROFILE="f8db9027b1140f0d31a0275b6c5580ace0e61cbce0db516f9b87a0a96622f63c"
RUN="67c576c1a10ecc6c7901ddb2042cf4251755f8335e70108a98896b358f138760"
SOURCE="7b29179f6f56c95f7cc05a2090e3574ba12f927507cb4f1f9a9afc07871ff51e"
IMAGE="0c748a2ac78b4d397fc779b8a49e4551640ca057f2108362889b6524bb50da05"
BUILD=B/"logsoftmax-private-nan1257-native-v2/full-native-build"
BUILD_SHA="5340b2bbbf9d7c6ce26b6b5b07d7e93ff79da7305129636d8084a329af4a678d"
SUPERVISOR="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
POOL=B/"parallel-v3";PYTHON=POOL/"oracle/bin/python"
PYTHON_SHA="4a1fe4df3f608f79f79d2f18693ba4440eca4998cf9806b480e48c84a6fc5b6d"
PYVENV_SHA="2917edaf59ce8fa4f1e001f8d40519ef4e81786fd3558a5d41fa9b0b1f26086b"
OUT=B/"logsoftmax1257-original462-runtime-scoped-input-v2"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,why):
 if not ok:raise ValueError(why)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def emit(path,value):
 with Path(path).open("xb")as f:f.write(enc(value))
def read(path,pin=None):
 path=Path(path);a=path.lstat();need(path.is_absolute()and path.resolve(strict=True)==path and stat.S_ISREG(a.st_mode)and a.st_nlink==1,"canonical single-link physical input")
 raw=path.read_bytes();z=path.lstat();key=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(key(a)==key(z)and len(raw)==a.st_size and(pin is None or sha(raw)==pin),"complete unchanged input "+str(path));return raw
def tool_json(value):
 need(type(value)is dict and value.get("isError")is False and value.get("structuredContent")is None
  and type(value.get("content"))is list and len(value["content"])==1
  and value["content"][0].get("type")=="text"and type(value["content"][0].get("text"))is str,"complete original H CallToolResult")
 return json.loads(value["content"][0]["text"])
def source_admission(report_bytes,authority_bytes):
 r=json.loads(report_bytes);e=json.loads(authority_bytes)
 need(e["schema"]=="heptatorch.actual-h-terminal-and-output-original-text.v1"and e["job_id"]==SOURCE_JOB,"one actual new SOURCE authority")
 s=tool_json(e["terminal"]);o=tool_json(e["output"])
 need(s["job_id"]==o["job_id"]==SOURCE_JOB and s["state"]=="succeeded"and type(s["exit_code"])is int and s["exit_code"]==0
 and s["output_complete"]is True and s["output_durable"]is True and s["terminal_publication_confirmed"]is True
 and s["timed_out"]is False and s["cancelled"]is False,"actual complete original H SOURCE success")
 for name in("stdout","stderr"):
  row=o[name];raw=bytes.fromhex(row["bytes_hex"])
  need(row["offset"]==0 and row["eof"]is True and row["next_offset"]==row["size"]==len(raw)
   and s["log_bytes"][name]["seen"]==s["log_bytes"][name]["stored"]==len(raw)
   and s["log_synced"][name]is True and s["log_truncated"][name]is False and s["log_errors"][name]is None,
   "complete untruncated original source "+name)
  if name=="stderr":need(raw==b"","clean actual source stderr")
 stdout=bytes.fromhex(o["stdout"]["bytes_hex"])
 lines=[json.loads(line)for line in stdout.splitlines()if line]
 need(len(lines)==3 and lines[-1]=={k:r.get(k)for k in("status","source_sha256","independent_complete_source_recomputations","input_files","elapsed_seconds","error")},
      "actual source final summary equals complete report")
 need(r["status"]=="PASS_ORIGINAL1257_RUNTIME_SCOPED_INPUT_TWO_FULL_SOURCE_PROFILES_ONLY"
 and r["source_sha256"]==SOURCE and r["functions"]==1257 and r["native_sha256"]==IMAGE and r["actual_build_sha256"]==BUILD_SHA
 and r["source_contract_sha256"]==CONTRACT and r["all47_original_refusals"]is True
 and r["original_contract_refusals"]==21 and r["original_build_refusals"]==21 and r["original_source_refusals"]==5
 and r["scoped_input_refusals"]==26 and r["scoped_input_positives"]==3
 and r["new_contract_refusals"]==34 and r["new_whole_inverse_refusals"]==9 and r["new_actual_capture_refusals"]==1
 and r["independent_complete_source_recomputations"]==len(r["profiles"])==2
 and r["original_runtime_deadline_seconds"]==1800 and r["original_reference_deadline_seconds"]==300
 and r["elapsed_seconds"]<1800 and r["source_admission_moved_outside_runtime_deadline"]is False
 and r["all_inputs_unchanged"]is True and r["native_executed"]is False and r["Torch_executed"]is False
 and r["compiler_executed"]is False and r["cold_started"]is False and r["runtime_qualification_granted"]is False,
 "actual source-only admission, exact old budget, never inherited runtime acceptance")
 for index,profile in enumerate(r["profiles"]):
  need(profile["index"]==index+1 and profile["independent_complete800_recomputed"]is True
   and profile["source_proof_sha256"]=="c10f4e9df00c2392650a84dff4415a164c852882210122dff435c5ef3de9fcaf"
   and profile["canonical800_sha256"]=="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c",
   "each actual independent whole source proof")
  need(lines[index]==dict(stage="actual-independent-complete-source-profile",**profile),"actual source stage stdout equals report")
 return r
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--expected-source-report-sha256",required=True)
 ap.add_argument("--expected-source-authority-sha256",required=True);ap.add_argument("--expected-controller-sha256",required=True)
 a=ap.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"original pure interpreter flags")
 read(Path(__file__).resolve(),a.expected_controller_sha256)
 OUT.mkdir(parents=True,exist_ok=False);started=time.monotonic();r=dict(status="RUNNING",runtime_command_started=False,new_cold_started=False)
 held=None
 try:
  rb=read(SOURCE_OUTPUT/"report.json",a.expected_source_report_sha256)
  ab=read(SOURCE_OUTPUT/"actual-terminal-and-output.json",a.expected_source_authority_sha256)
  source=source_admission(rb,ab)
  contract_bytes=read(Q/"source-contract.json",CONTRACT);contract=json.loads(contract_bytes)
  need(contract["whole_runtime_timeout_seconds"]==1800 and contract["reference_timeout_seconds"]==300
   and contract["independent_complete_source_recomputations"]==2
   and contract["source_admission_moved_outside_runtime_deadline"]is False,"no source work moved out of native suite deadline")
  captured={str(Q/"source-contract.json"):contract_bytes}
  for name,pin in contract["local_inputs"].items():captured[str(Q/name)]=read(Q/name,pin)
  need(sha(captured[str(Q/"run.py")])==RUN and sha(captured[str(Q/"source_profile.py")])==PROFILE,"actual producer and explicit source admission")
  python=read(PYTHON,PYTHON_SHA);read(POOL/"oracle/pyvenv.cfg",PYVENV_SHA)
  lock=POOL/"strict-oracle.lock";need(read(lock)==b""and stat.S_IMODE(lock.stat().st_mode)==0o600,"original paired pool lock")
  held=lock.open("r+b");identity=lambda s:(str(s.st_dev),str(s.st_ino),s.st_mode,s.st_nlink,s.st_size)
  before=identity(os.fstat(held.fileno()));need(before==identity(lock.stat()),"actual lock descriptor identity")
  wait=time.monotonic()
  while True:
   try:fcntl.flock(held.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB);break
   except BlockingIOError:
    need(time.monotonic()-wait<600,"existing paired pool lock wait remains bounded");time.sleep(0.2)
  need(before==identity(os.fstat(held.fileno()))==identity(lock.stat()),"same original paired lock acquired")
  supervisor_raw=read(ROOT/"tests/current_runtime_process.py",SUPERVISOR)
  supervisor=types.ModuleType("logsoftmax1257_unchanged_original_process_supervisor")
  supervisor.__file__=str(ROOT/"tests/current_runtime_process.py");exec(compile(supervisor_raw,supervisor.__file__,"exec",dont_inherit=True,optimize=0),supervisor.__dict__)
  execution=OUT/"execution";execution.mkdir();native=OUT/"native"
  argv=[sys.executable,"-I","-S","-B",str(Q/"run.py"),"--build-directory",str(BUILD),
   "--expected-build-sha256",BUILD_SHA,"--torch-python",str(PYTHON),
   "--expected-runtime-contract-sha256",CONTRACT,"--output",str(native)]
  intent=dict(argv=argv,timeout_seconds=1800,reference_timeout_seconds=300,
   source_report_sha256=sha(rb),source_authority_sha256=sha(ab),source_contract_sha256=CONTRACT,
   source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=BUILD_SHA,
   lock=str(lock),lock_identity=before,lock_wait_seconds=time.monotonic()-wait,
   actual_python_sha256=sha(python),source_profiles_inside_original_runtime_deadline=2,
   no_source_profile_precomputed_for_runtime_acceptance=True,supervisor_sha256=SUPERVISOR)
  emit(OUT/"intent.json",intent);r.update(runtime_command_started=True,stage="original462-reference-native-and-complete-pure-inside1800")
  emit(OUT/"started.json",r)
  process=supervisor.execute(argv,execution,1800,cwd=ROOT)
  emit(OUT/"actual-process.json",process)
  need(process["started"]is True and process["exit_code"]==0 and process["stdout_EOF"]is True
   and process["stderr_EOF"]is True and process["stderr_bytes"]==0
   and process["forced_cleanup"]is False and not process.get("timed_out")
   and not process.get("execution_error")and not process["cleanup_errors"]
   and not process["terminated_process_groups"]and not process["running_descendants_after_cleanup"],
   "original complete runtime suite and replay really finished within1800")
  actual_bytes=read(native/"report.json");actual=json.loads(actual_bytes)
  pure_bytes=read(native/"physical-qualification.json");pure=json.loads(pure_bytes)
  need(actual["status"]=="PASS"and actual["group"]=="forward_nograd"and actual["source_sha256"]==SOURCE
   and actual["native_sha256"]==IMAGE and actual["actual_build_sha256"]==BUILD_SHA
   and actual["runtime_source_contract_sha256"]==CONTRACT and actual["cases"]==actual["expected_cases"]==462
   and len(actual["results"])==465 and actual["failures"]==[]
   and actual["native_executed"]is True and actual["Torch_executed"]is True
   and actual["compiler_executed"]is False and actual["all_inputs_unchanged"]is True,
   "actual original full runtime cases on this exact image")
  need(pure["cases"]==462 and pure["native_sessions"]==465 and pure["actual_autograd_cases"]==243
   and pure["additional_protocol_controls"]==37 and pure["additional_allocation_recoveries"]==3
   and pure["physical_replay"]is True and pure["native_executed_by_qualifier"]is False
   and pure["Torch_executed_by_qualifier"]is False and pure["complete_ci_admission"]is True
   and pure["original_installation_checks"]==pure["original_installation_checks_passed"]==11
   and pure["installed_wheel_members_verified"]==12567
   and pure["source_input_sharing"]==actual["source_input_sharing"],
   "complete independent raw stream Owner/reference/provenance replay and fresh second source profile")
  for record in(actual["source_input_diagnostics"],pure["source_input_diagnostics"]):
   need(record["closed"]is True and record["input_nodes_executed"]==48
    and record["source_verifications_actually_executed"]==56 and record["source_proof_cache_used"]is False
    and record["cross_profile_cache_used"]is False,"each full source computation occurred inside runtime command")
  for path,raw in captured.items():need(read(Path(path))==raw,"all original runtime framework inputs stable")
  need(read(PYTHON,PYTHON_SHA)==python and before==identity(os.fstat(held.fileno()))==identity(lock.stat()),"same reference pool and held lock")
  r=dict(status="PASS_ORIGINAL462_RUNTIME_AND_COMPLETE_PURE_7B1257_SCOPED_SOURCE_V2",
   source_sha256=SOURCE,native_sha256=IMAGE,build_sha256=BUILD_SHA,
   source_contract_sha256=CONTRACT,source_report_sha256=sha(rb),source_authority_sha256=sha(ab),
   native_report_sha256=sha(actual_bytes),pure_report_sha256=sha(pure_bytes),
   cases=462,actual_autograd_cases=243,protocol_controls=37,allocation_recoveries=3,native_sessions=465,
   whole_runtime_timeout_seconds=1800,reference_timeout_seconds=300,source_profiles_recomputed_inside_runtime_deadline=2,
   native_executed=True,Torch_executed=True,compiler_executed=False,new_cold_started=False,
   runtime_qualification_transferred=False,all_inputs_unchanged=True,actual_process=process,
   original_source_v1_files_modified=False,full_pytorch_rewrite_complete=False)
 except BaseException as e:
  r.update(status="FAIL",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
  emit(OUT/"failure.json",r)
 finally:
  if held is not None:
   fcntl.flock(held.fileno(),fcntl.LOCK_UN);held.close()
 r["elapsed_seconds"]=time.monotonic()-started;emit(OUT/"report.json",r)
 print(json.dumps({k:r.get(k)for k in("status","source_sha256","native_report_sha256","pure_report_sha256","elapsed_seconds","error")},sort_keys=True),flush=True)
 return 0 if r["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
