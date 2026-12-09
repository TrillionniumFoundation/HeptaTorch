#!/usr/bin/env python3
"""Execute the original public192 entry after the same-repository complete F64 gate."""
from pathlib import Path
import fcntl,hashlib,importlib.util,json,sys,time,traceback
B=Path("/home/qq/heptatorch-cbbf7222-20261208")
ROOT=B/"canonical933-original35-v6/candidate";BUILD=B/"native933-full32-preflight-v1/candidate/native"
STRICT=B/"strict-oracle-v1/bin/python";OUT=B/"canonical933-public192-c6-v1"
VIEW=B/"canonical933-f64-view-c6-v1"
DIGEST="f66caa7e62d22c01b0e5cfeaf1dbbf36401ab939310b76b44fe3f84020c22df5"
SOURCE="54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"
IMAGE="955800948b326b5457cc9b2e2b30cbeaa5d136799a4bb669c6c0675462a02284"
sys.path.insert(0,str(ROOT/"tests"))
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def dump(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def need(ok,message):
 if not ok:raise ValueError(message)
sha=lambda raw:hashlib.sha256(raw).hexdigest()
q=load(ROOT/"tests/qualify_current_runtime.py","scoped_original_public192_coordinator")
ad=load(ROOT/"tools/current_runtime/canonical933_admission/runtime.py","scoped_public192_admission")
inputs=q.Inputs();OUT.mkdir(parents=True,exist_ok=False);inputs.bind(Path(__file__).resolve())
report=dict(schema="heptatorch.canonical933.original-public192-scope.v1",status="FAIL",original_cases=192,
 source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=DIGEST,
 original_all35_qualified=False,old_v4_failure_preserved=True,full_project_status="HOLD")
try:
 gate=json.loads(inputs.bind(B/"canonical933-source-preflight-v6/report.json"))
 need(gate["status"]=="PASS_SOURCE_ADMISSION_ONLY" and len(gate["stages"])==31 and not gate["failures"],"all31 source gates")
 built,old,source_proof=ad.bind_actual_build(BUILD,inputs)
 need(built["source_sha256"]==SOURCE and built["native_sha256"]==IMAGE,"same actual933 build")
 inputs.bind(ROOT/"tests/qualify_current_runtime.py");inputs.bind(Path(sys.executable).resolve())
 fixtures=q.Fixtures(OUT,inputs,STRICT)
 print(json.dumps(dict(stage="SAME_REPOSITORY_COMPLETE_F64_PHYSICAL_BINDING")),flush=True)
 view_binding,view_evidence=q.public_f64_view_binding(VIEW,BUILD,DIGEST,inputs)
 fixtures.cache["public_f64_view"]=view_binding
 report["mandatory_public_f64_view"]=view_evidence
 print(json.dumps(dict(stage="WAITING_FOR_ORACLE_LOCK",group="public_f64_logical192")),flush=True)
 wait=time.monotonic()
 with (B/"oracle.lock").open("a+b") as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);report["lock_wait_seconds"]=time.monotonic()-wait
  execution=OUT/"public192-execution";execution.mkdir();directory=OUT/"public192"
  command=q.runner_command("public_f64_logical192",BUILD,DIGEST,directory,fixtures,inputs,STRICT)
  need(q.SUITE_TIMEOUT_SECONDS["public_f64_logical192"]==1200,"original public192 deadline")
  print(json.dumps(dict(stage="ACTUAL_ORIGINAL_PUBLIC192")),flush=True)
  receipt=q.execute(command,execution,1200);dump(execution/"process.json",receipt);report["runner"]=receipt
  raw=inputs.bind(directory/"report.json");native=json.loads(raw);report["native_report_sha256"]=sha(raw)
  need(receipt["started"] is True and receipt["exit_code"]==0
   and receipt["stdout_EOF"] is receipt["stderr_EOF"] is True and receipt["stderr_bytes"]==0
   and not receipt.get("timed_out") and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors")
   and not receipt.get("running_descendants_after_cleanup"),"complete original public192 process")
  need(native["source_sha256"]==SOURCE and native["native_sha256"]==IMAGE,"actual public192 identity")
 source=fixtures.public_f64_logical192()
 counts=q.public_f64_logical192.qualify_public192(native,ROOT,BUILD,DIGEST,directory,source["root"],inputs,execution)
 need(counts["cases"]==192,"complete original public192 denominator")
 report.update(status="SCOPED_PASS_COMPLETE_ORIGINAL_PUBLIC192",counts=counts)
except BaseException:report["error"]=traceback.format_exc()
changes=inputs.recheck();report["input_recheck_errors"]=changes;report["all_inputs_unchanged"]=not changes
if changes:report["status"]="FAIL_INPUT_RECHECK"
report["inputs"]=inputs.records;dump(OUT/"report.json",report)
print(json.dumps({k:report.get(k) for k in ("status","native_report_sha256","counts","error")}),flush=True)
raise SystemExit(0 if report["status"]=="SCOPED_PASS_COMPLETE_ORIGINAL_PUBLIC192" else 1)
