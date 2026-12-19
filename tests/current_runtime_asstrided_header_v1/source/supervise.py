"""Preserve the original1200-second AsStrided group and900-second workers."""
from pathlib import Path
import hashlib,importlib.util,json,sys,traceback
HERE=Path(__file__).resolve().parent
REPOSITORY=Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate")
BUILD=Path("/tmp/HeptaTorch-original35-retain800-ai395-fresh-pair-v1/actual-v1/native/build/native-first")
EXPECTED_BUILD="54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e"
def need(v,m):
 if not v:raise ValueError(m)
def module(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def save(p,v):
 with p.open("xb")as f:f.write((json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode())
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original checked isolated interpreter")
 source=module(HERE/"source_check.py","asstrided16_original_header_source_check").main()
 process_path=REPOSITORY/"tests/current_runtime_process.py";raw=process_path.read_bytes()
 need(len(raw)==9586 and hashlib.sha256(raw).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","entire original supervisor")
 P=module(process_path,"asstrided16_original_group_supervisor");execution=HERE.parent/"execution";execution.mkdir()
 command=[sys.executable,"-I","-S","-B",str(HERE/"qualify.py"),"--repository",str(REPOSITORY),"--build-directory",str(BUILD),"--expected-build-sha256",EXPECTED_BUILD,"--reference-directory",str(REPOSITORY/"validation/tensor-to-original16-recovery"),"--output",str(HERE.parent/"actual")]
 save(execution/"request.json",dict(argv=command,timeout_seconds=1200,original_worker_timeout_seconds=900))
 receipt=P.execute(command,execution,1200,cwd=REPOSITORY,mirror_stderr=False)
 result=dict(status="FAIL",source_check=source,receipt=receipt,original_group_timeout_seconds=1200,original_worker_timeout_seconds=900,full_pytorch_rewrite_complete=False)
 try:
  need(receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and receipt["stderr_bytes"]==0 and not receipt.get("timed_out")and not receipt.get("forced_cleanup")and not receipt.get("cleanup_errors")and not receipt.get("running_descendants_after_cleanup"),"actual original group exited cleanly")
  raw=(HERE.parent/"actual/report.json").read_bytes();report=json.loads(raw)
  need(report["status"]=="PASS_CURRENT_ASSTRIDED16"and report["cases"]==16 and report["readback"]["cases"]==16 and report["readback"]["native_sessions"]==16,"all original16 actual sessions and independent full readback")
  result.update(status="PASS_ACTUAL_ASSTRIDED16_WITH_FULL_HEADER_DOMAIN",actual_report=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),readback=report["readback"])
 except BaseException as error:result.update(error=repr(error),traceback=traceback.format_exc())
 save(HERE.parent/"supervised.json",result)
 print(json.dumps({k:v for k,v in result.items()if k not in("source_check","receipt","traceback")},sort_keys=True),flush=True)
 return 0 if result["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
