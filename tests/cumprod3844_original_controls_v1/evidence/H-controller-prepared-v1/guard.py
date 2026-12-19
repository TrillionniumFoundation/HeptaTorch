#!/usr/bin/env python3
"""Run one immutable original-control suite under the exact original supervisor."""
import argparse,hashlib,importlib.util,json,os,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
PACKAGE=HERE.parent/"source-package"
SUPERVISOR=dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
SOURCE_INDEX=dict(bytes=4640,sha256="aa0196d0f83ff9f7bfcade4ae59005dbd669c2473cbb1ccedc95cd71b03495b1")
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True);b=v if isinstance(v,bytes)else(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644)
def main(a):
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated original driver settings")
 os.umask(0o022);out=Path(a.output);out.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 need(pin((PACKAGE/"source-index.json").read_bytes())==SOURCE_INDEX,"entire frozen31 source package")
 supervisor=HERE/"basis-process.py";raw=supervisor.read_bytes();need(pin(raw)==SUPERVISOR,"complete9586 original supervisor")
 spec=importlib.util.spec_from_file_location("original_bounded_process",supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 script,timeout,extra={
  "integer":("run_integers.py",7200,[]),
  "protocol":("run_protocol.py",1200,[]),
  "legacy-matrix":("run_join_controls.py",1200,["--mode","matrix","--reference",a.reference]),
  "legacy-controls":("run_join_controls.py",1200,["--mode","controls","--reference",a.reference]),
 }[a.phase]
 argv=[sys.executable,"-I","-S","-B",str(PACKAGE/script),"--binary",a.binary,
       "--admission",a.admission,"--admission-sha256",a.admission_sha256,"--output",str(out/"actual"),*extra]
 need(hashlib.sha256(Path(a.admission).read_bytes()).hexdigest()==a.admission_sha256,"complete actual3844 admission before child")
 control=out/"control";control.mkdir()
 request=dict(argv=argv,cwd=str(out),timeout_seconds=timeout,original_supervisor=SUPERVISOR,
  phase=a.phase,source_index=SOURCE_INDEX,actual_admission_path=a.admission,actual_admission_sha256=a.admission_sha256,
  original_child_session_timeout_seconds=120,resource_control_address_limit_bytes=(24<<20)if a.phase=="legacy-controls"else None)
 save(out/"request.json",request);receipt=None
 try:
  receipt=P.execute(argv,control,timeout,cwd=out)
  need(receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]
       and receipt["stderr_bytes"]==0 and not receipt.get("timed_out",False)
       and not receipt["forced_cleanup"]and not receipt["cleanup_errors"]
       and not receipt["running_descendants_after_cleanup"],"complete original phase success and cleanup")
  result_raw=(out/"actual/report.json").read_bytes();result=json.loads(result_raw)
  expected={"integer":"PASS_ALL21422_ORIGINAL_INPUTS_WITH_INDEPENDENT_INTEGER_ORACLE",
   "protocol":"PASS_RETAINED109_PROTOCOL_CONTROLS_WITH31_EXPLICIT_DOMAIN_CHANGES",
   "legacy-matrix":"PASS_ORIGINAL3386_PUBLIC156_JOIN_REFERENCE_MATRIX_ON_CURRENT3844",
   "legacy-controls":"PASS_ORIGINAL156_JOIN_CONTROLS_WITH_ONE_EXPLICIT_PROMOTION_DOMAIN_CHANGE"}[a.phase]
  need(result["status"]==expected and result["native_executed"]is True and result["Torch_executed"]is False,"actual phase-qualified result")
  need(hashlib.sha256(Path(a.admission).read_bytes()).hexdigest()==a.admission_sha256,"whole actual admission remains unchanged")
  report=dict(status="PASS_CURRENT3844_ORIGINAL_CONTROL_PHASE",phase=a.phase,request=request,
      receipt=receipt,actual_report=pin(result_raw),actual_status=result["status"],
      native=result["native"],source=result["source"],elapsed_seconds=time.monotonic()-started,
      all_historical_qualifications_transferred=False,whole_PyTorch_rewrite_complete=False)
  save(out/"report.json",report);print(json.dumps(dict(status=report["status"],phase=a.phase,actual_report=report["actual_report"]),sort_keys=True),flush=True)
 except BaseException:
  save(out/"failure.json",dict(status="FAIL",phase=a.phase,request=request,receipt=receipt,traceback=traceback.format_exc()));raise
if __name__=="__main__":
 p=argparse.ArgumentParser()
 for n in("binary","admission","admission-sha256","reference","output"):p.add_argument("--"+n,required=True)
 p.add_argument("--phase",choices=("integer","protocol","legacy-matrix","legacy-controls"),required=True);main(p.parse_args())
