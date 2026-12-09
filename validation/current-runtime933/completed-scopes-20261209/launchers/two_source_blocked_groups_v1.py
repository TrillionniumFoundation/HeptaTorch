#!/usr/bin/env python3
"""Execute two complete original groups after their explicit source-admission repairs."""
from pathlib import Path
import fcntl,hashlib,importlib.util,json,sys,time,traceback
B=Path("/home/qq/heptatorch-cbbf7222-20261208")
ROOT=B/"canonical933-original35-v6/candidate";BUILD=B/"native933-full32-preflight-v1/candidate/native"
STRICT=B/"strict-oracle-v1/bin/python";OUT=B/"canonical933-two-source-blocked-groups-v1"
DIGEST="f66caa7e62d22c01b0e5cfeaf1dbbf36401ab939310b76b44fe3f84020c22df5"
SOURCE="54809adc2c64a2738d87da5aea8b1c25deceec8b8e5656641a28673a6c8e6b10"
IMAGE="955800948b326b5457cc9b2e2b30cbeaa5d136799a4bb669c6c0675462a02284"
sys.path.insert(0,str(ROOT/"tests"))
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def dump(p,v):
 with p.open("x") as f:f.write(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n")
def need(ok,message):
 if not ok:raise ValueError(message)
sha=lambda raw:hashlib.sha256(raw).hexdigest()
q=load(ROOT/"tests/qualify_current_runtime.py","scoped_current35_resource7_original_coordinator")
ad=load(ROOT/"tools/current_runtime/canonical933_admission/runtime.py","scoped_two_group_admission")
inputs=q.Inputs();OUT.mkdir(parents=True,exist_ok=False);inputs.bind(Path(__file__).resolve())
report=dict(schema="heptatorch.canonical933.original-current35-resource7-scope.v1",status="FAIL",groups=[],
 original_group_names=["current35","resource7"],source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=DIGEST,
 original_all35_qualified=False,old_v4_failures_preserved=True,full_project_status="HOLD")
try:
 gate=json.loads(inputs.bind(B/"canonical933-source-preflight-v6/report.json"))
 need(gate["status"]=="PASS_SOURCE_ADMISSION_ONLY" and len(gate["stages"])==31 and not gate["failures"],"all31 actual source gates")
 built,old,source_proof=ad.bind_actual_build(BUILD,inputs)
 need(built["source_sha256"]==SOURCE and built["native_sha256"]==IMAGE,"same actual933 build")
 report["source_inverse"]=source_proof
 inputs.bind(ROOT/"tests/qualify_current_runtime.py");inputs.bind(Path(sys.executable).resolve())
 fixtures=q.Fixtures(OUT,inputs,STRICT)
 for name,denominator,timeout in (("current35",35,1800),("resource7",7,1200)):
  row=dict(name=name,status="FAIL",original_cases=denominator);report["groups"].append(row)
  try:
   print(json.dumps(dict(stage="WAITING_FOR_ORACLE_LOCK",group=name)),flush=True)
   wait=time.monotonic()
   with (B/"oracle.lock").open("a+b") as lock:
    fcntl.flock(lock,fcntl.LOCK_EX);row["lock_wait_seconds"]=time.monotonic()-wait
    execution=OUT/(name+"-execution");execution.mkdir();directory=OUT/name
    command=q.runner_command(name,BUILD,DIGEST,directory,fixtures,inputs,STRICT)
    need(q.SUITE_TIMEOUT_SECONDS[name]==timeout,"unchanged original group deadline")
    print(json.dumps(dict(stage="ACTUAL_NATIVE_GROUP",group=name)),flush=True)
    receipt=q.execute(command,execution,timeout);dump(execution/"process.json",receipt);row["runner"]=receipt
    raw=inputs.bind(directory/"report.json");native=json.loads(raw);row["native_report_sha256"]=sha(raw)
    need(receipt["started"] is True and receipt["exit_code"]==0
      and receipt["stdout_EOF"] is receipt["stderr_EOF"] is True and receipt["stderr_bytes"]==0
      and not receipt.get("timed_out") and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors")
      and not receipt.get("running_descendants_after_cleanup"),"complete original group process")
    need(native["source_sha256"]==SOURCE and native["native_sha256"]==IMAGE,"actual original group identity")
   qualifier=q.qualify_current35 if name=="current35" else q.qualify_resource7
   counts=qualifier(native,DIGEST,directory,inputs)
   need(counts["cases"]==denominator,"complete original group case count")
   row.update(status="PASS",counts=counts)
  except BaseException:row["error"]=traceback.format_exc()
  print(json.dumps(dict(group=name,status=row["status"],error=row.get("error"))),flush=True)
 if len(report["groups"])==2 and all(r["status"]=="PASS" for r in report["groups"]):
  report["status"]="SCOPED_PASS_COMPLETE_ORIGINAL_CURRENT35_RESOURCE7"
except BaseException:report["error"]=traceback.format_exc()
changes=inputs.recheck();report["input_recheck_errors"]=changes;report["all_inputs_unchanged"]=not changes
if changes:report["status"]="FAIL_INPUT_RECHECK"
report["inputs"]=inputs.records;dump(OUT/"report.json",report)
print(json.dumps(dict(status=report["status"],groups=[dict(name=r["name"],status=r["status"]) for r in report["groups"]])),flush=True)
raise SystemExit(0 if report["status"]=="SCOPED_PASS_COMPLETE_ORIGINAL_CURRENT35_RESOURCE7" else 1)
