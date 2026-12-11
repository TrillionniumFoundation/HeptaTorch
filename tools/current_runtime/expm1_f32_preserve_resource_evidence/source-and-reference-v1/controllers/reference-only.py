#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,os,signal,subprocess,sys,time,traceback
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d");R=B/"HeptaTorch";T=R/"tools/current_runtime/expm1_f32_preserve_resource_v1"
O=B/"expm1-preserve-resource-reference-v1";P=B/"native-activation-oracle-v1";COLD=B/"expm11104-independent-cold-v3"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def dump(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"fixed pure controller")
need(sha((T/"reference.py").read_bytes())=="bbea10d7e30dc8c716e673c484124ca4778dd8815cc62abbd46ad63858b2c999","entire frozen observer")
need(sha((T/"input-contract.json").read_bytes())=="76b831e2727b66011ed7fe3f1f01c8e1f6764b4a66164d08c217af868abe24f5","premeasurement fixture")
O.mkdir(exist_ok=False)
argv=[P/"oracle/bin/python","-I","-B",T/"reference.py","--build",COLD/"native-1","--second-build",COLD/"native-2",
 "--output",O/"reference","--oracle-lock",P/"strict-oracle.lock","--reference-directory",B/"expm1-native-draft-v1/reference-execution-v1",
 "--expected-first-build-sha256","861b316cf89e79179052b473d84cd329885cdf0348c6b7b688b7a1af08c482e2",
 "--expected-second-build-sha256","7fc2e2e2a84d881d6e827c1f22ab173c1a0ab15153ec1220fe7e04a6cbfcc2c2",
 "--expected-qualifier-sha256","e09b665d23fe3cfe27321acf38c2786a1c4db7432228e2d09eeed3376c113168",
 "--expected-source-contract-sha256","84312e51c5cd1dc2c8147d19114a95b84d4201189f778110319908d567c7c32f",
 "--expected-reference-sha256","bbea10d7e30dc8c716e673c484124ca4778dd8815cc62abbd46ad63858b2c999",
 "--expected-resource-input-sha256","76b831e2727b66011ed7fe3f1f01c8e1f6764b4a66164d08c217af868abe24f5"]
argv=[str(x) for x in argv];fixed={"ATEN_CPU_CAPABILITY":"avx2","OMP_NUM_THREADS":"1","MKL_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1","PATH":"/bin:/usr/bin","LANG":"C.UTF-8","LC_ALL":"C.UTF-8"}
env={k:v for k,v in os.environ.items() if not k.startswith("HEPTA_")};env.update(fixed)
dump(O/"intent.json",dict(argv=argv,cwd=str(R),environment=fixed,native_executed=False,resource_limits_changed=False))
start=time.monotonic()
with (O/"reference.stdout").open("xb") as out,(O/"reference.stderr").open("xb") as err:
 child=subprocess.Popen(argv,cwd=R,env=env,stdin=subprocess.DEVNULL,stdout=out,stderr=err,start_new_session=True)
 try:code=child.wait(timeout=14400);timed_out=False
 except subprocess.TimeoutExpired:
  timed_out=True;os.killpg(child.pid,signal.SIGTERM)
  try:code=child.wait(timeout=10)
  except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
row=dict(exit_code=code,timed_out=timed_out,pid=child.pid,seconds=time.monotonic()-start,stdout_EOF=True,stderr_EOF=True,
 stdout_bytes=(O/"reference.stdout").stat().st_size,stderr_bytes=(O/"reference.stderr").stat().st_size,
 stdout_sha256=sha((O/"reference.stdout").read_bytes()),stderr_sha256=sha((O/"reference.stderr").read_bytes()),
 native_executed=False,resource_limits_changed=False)
dump(O/"process.json",row);print(json.dumps(row,sort_keys=True),flush=True)
need(code==0 and not timed_out,"complete source and strict reference failed")
report=json.loads((O/"reference/report.json").read_bytes())
need(report["status"]=="PASS_FOUR_DECLARED_C_F_RESOURCE_REFERENCES_ONLY" and report["resource_cases"]==4
 and report["Torch_executed"] and not report["native_executed"] and not report["resource_limits_changed"]
 and report["reference_custody"]["installed_before_members"]==report["reference_custody"]["installed_after_members"]==12567
 and len(report["reference_custody"]["original_eleven_checks"])==11
 and all(v is True for v in report["reference_custody"]["original_eleven_checks"].values()),"all declared references with full original custody")
summary=dict(status="PASS_FOUR_EXPM_REFERENCE_CASES_ONLY",report_sha256=sha((O/"reference/report.json").read_bytes()),resource_cases=4,process=row,
 native_executed=False,Torch_executed=True,source_observer_bytes_unchanged=True)
dump(O/"report.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
