#!/usr/bin/env python3
"""Run strict10 plus unchanged original776 and both original physical readers."""
from pathlib import Path
import fcntl,hashlib,importlib.util,json,sys,time,traceback
B=Path("/home/qq/heptatorch-cbbf7222-20261208")
ROOT=B/"canonical933-original35-v6/candidate"
BUILD=B/"native933-full32-preflight-v1/candidate/native"
STRICT=B/"strict-oracle-v1/bin/python"
OUT=B/"canonical933-typed-relu-successors-v1"
DIGEST="f66caa7e62d22c01b0e5cfeaf1dbbf36401ab939310b76b44fe3f84020c22df5"
SOURCE="54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"
IMAGE="955800948b326b5457cc9b2e2b30cbeaa5d136799a4bb669c6c0675462a02284"
sys.path.insert(0,str(ROOT/"tests"))
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def dump(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def need(v,m):
 if not v:raise ValueError(m)
sha=lambda b:hashlib.sha256(b).hexdigest()
q=load(ROOT/"tests/qualify_current_runtime.py","typed_scoped_original35_coordinator")
ad=load(ROOT/"tools/current_runtime/canonical933_admission/runtime.py","typed_scoped_actual933_admission")
inputs=q.Inputs();OUT.mkdir(parents=True,exist_ok=False)
inputs.bind(Path(__file__).resolve());inputs.bind(Path(sys.executable).resolve())
report=dict(schema="heptatorch.canonical933.typed-unary-successor-original776.v1",status="FAIL",
 source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=DIGEST,
 original_cases=776,original_protocol_control_positions=90,explicit_successor_controls=10,
 original35_qualified=False,full_project_status="HOLD",old_unary_refusals_all_passed=False)
def progress(stage):
 (OUT/"progress.json").write_text(json.dumps(dict(stage=stage),sort_keys=True)+"\n")
 print(json.dumps(dict(stage=stage)),flush=True)
def clean(process,label):
 need(process["started"] is True and process["exit_code"]==0 and process["stdout_EOF"] is True
  and process["stderr_EOF"] is True and process["stderr_bytes"]==0 and not process.get("timed_out")
  and not process.get("forced_cleanup") and not process.get("cleanup_errors")
  and not process.get("running_descendants_after_cleanup") and not process.get("terminated_process_groups")
  and not process.get("error") and not process.get("execution_error"),label+" complete actual process")
try:
 need(not sys.flags.optimize and sys.flags.isolated,"unoptimized isolated launcher")
 source_gate=json.loads(inputs.bind(B/"canonical933-source-preflight-v6/report.json"))
 need(source_gate["status"]=="PASS_SOURCE_ADMISSION_ONLY" and source_gate["failures"]==[]
  and len(source_gate["stages"])==31 and all(x["status"]=="PASS_SOURCE_ADMISSION_ONLY" for x in source_gate["stages"]),
  "all31 actual source gates before numerical execution")
 built,old,ip=ad.bind_actual_build(BUILD,inputs)
 need(built["source_sha256"]==SOURCE and built["native_sha256"]==IMAGE,"same admitted native source/image")
 inputs.bind(ROOT/"tests/qualify_current_runtime.py");inputs.bind(ROOT/"tests/typed_relu/run.py")
 report["source_preflight_sha256"]=sha(inputs.bind(B/"canonical933-source-preflight-v6/report.json"))
 report["actual_source_inverse"]=ip
 wait_start=time.monotonic();progress("WAITING_FOR_ORACLE_LOCK")
 with (B/"oracle.lock").open("a+b") as lock:
  fcntl.flock(lock,fcntl.LOCK_EX)
  report["lock_wait_seconds"]=time.monotonic()-wait_start
  progress("STRICT10_REFERENCE")
  strict_execution=OUT/"strict10-runner-execution";strict_execution.mkdir()
  command=[str(Path(sys.executable).resolve()),"-I","-S","-B",str(ROOT/"tests/typed_relu_controls/run.py"),
   "--torch-python",str(STRICT),"--output",str(OUT/"strict10")]
  strict_process=q.execute_process(command,strict_execution,600,cwd=ROOT)
  dump(strict_execution/"process.json",strict_process);report["strict10_process"]=strict_process
  clean(strict_process,"strict10 runner")
  reader=load(ROOT/"tests/typed_relu_controls/reader.py","typed_scoped_reference_reader")
  reference=reader.read_locator(ROOT,inputs)
  report["strict10_reference"]=dict(report_sha256=reference["report_sha256"],case_sha256=reference["case_sha256"],
   locator_sha256=reference["locator_sha256"],custody=reference["custody"])
  progress("ORIGINAL776_REFERENCE_AND_NATIVE")
  fixtures=q.Fixtures(OUT,inputs,STRICT)
  directory=OUT/"typed_relu";execution=OUT/"typed_relu-execution";execution.mkdir()
  command=q.runner_command("typed_relu",BUILD,DIGEST,directory,fixtures,inputs,STRICT)
  intent,intent_record=q.observer_intent(command,execution,inputs)
  need(q.SUITE_TIMEOUT_SECONDS["typed_relu"]==1200,"unchanged original typed group deadline")
  receipt=q.execute(command,execution,q.SUITE_TIMEOUT_SECONDS["typed_relu"])
  dump(execution/"process.json",receipt);report["original776_process"]=receipt;report["execution_intent"]=intent_record
  clean(receipt,"original776 runner")
  q.check_observer_intent(intent,receipt,execution,inputs)
  native_raw=inputs.bind(directory/"report.json");native=json.loads(native_raw)
  report["native_report_sha256"]=sha(native_raw)
  need(native["source_sha256"]==SOURCE and native["native_sha256"]==IMAGE
   and native["status"]=="PASS" and native["cases"]==776 and native["failures"]==[],
   "all original776 on the same actual image")
 progress("ORIGINAL_PHYSICAL_REPLAY")
 counts=q.qualify_typed_relu(native,ROOT,BUILD,DIGEST,directory,inputs)
 need(counts["cases"]==776 and counts["physical_replay"] is True and counts["protocol_controls"]==90
  and counts["actual_allocation_refusals"]==counts["identical_request_recoveries"]==4
  and len(counts["successful_unary_control_successors"])==10,
  "complete original physical replay plus ten explicit success controls")
 physical=inputs.bind(directory/"physical-qualification.json")
 need(json.loads(physical)==counts,"both unchanged physical reader invocations agree")
 report.update(status="SCOPED_PASS_ORIGINAL776_WITH_EXPLICIT_TYPED_UNARY_SUCCESSORS10",
  physical_qualification_sha256=sha(physical),counts=counts,native_execution_performed=True,Torch_executed=True)
except BaseException:
 report["error"]=traceback.format_exc()
finally:
 changes=inputs.recheck();report["input_recheck_errors"]=changes;report["all_inputs_unchanged"]=not changes
 if changes:report["status"]="FAIL_INPUT_RECHECK"
 report["inputs"]=inputs.records;dump(OUT/"report.json",report)
 print(json.dumps({k:report.get(k) for k in ("status","native_report_sha256","physical_qualification_sha256","error")}),flush=True)
raise SystemExit(0 if report["status"]=="SCOPED_PASS_ORIGINAL776_WITH_EXPLICIT_TYPED_UNARY_SUCCESSORS10" else 1)
