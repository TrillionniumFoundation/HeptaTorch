#!/usr/bin/env python3
"""Run only the immutable pure comparator under the original1200-second supervisor."""
import argparse,hashlib,importlib.util,json,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
 p.chmod(0o644)
def arguments(pure=False):
 p=argparse.ArgumentParser(allow_abbrev=False)
 for n in("root","source-root","build-root","basis","source-package","source-gate"):p.add_argument("--"+n,type=Path,required=True)
 p.add_argument("--source-lock-sha256",required=True);p.add_argument("--source-gate-sha256",required=True);p.add_argument("--source-gate-bytes",type=int,required=True)
 if pure:
  p.add_argument("--reference",type=Path,required=True);p.add_argument("--native-report-sha256",required=True);p.add_argument("--native-report-bytes",type=int,required=True)
 return p.parse_args()
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated original supervision");os.umask(0o022);inputs={}
 def read(p,want):
  raw=p.read_bytes();need(pin(raw)==want,"exact entire frozen pure input");inputs[str(p)]=want;return raw
 a=arguments(True);R=a.root;process=HERE/"basis-consumer/basis-process.py"
 read(process,dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"))
 gate=json.loads(read(a.source_gate,dict(bytes=a.source_gate_bytes,sha256=a.source_gate_sha256)))
 need(gate["status"]=="PASS_UNCHANGED_F64_STEP16_JOINT3837_CONSUMER_SOURCE_ONLY" and gate["original_pure_files"]==25 and gate["complete_original_pure_gate"]["original_native_files_whole_equal"]==22 and gate["all_original_source_checks_actually_executed"] and gate["source_index"]["sha256"]==a.source_lock_sha256,"complete actual pure source gate")
 for path,want in gate["source_inputs"].items():read(HERE/path,want)
 reference=a.reference
 read(reference,dict(bytes=2431594,sha256="58ebf98ef8f8d1b0682d9bad6e5e273d65c72ca888dc611d63584334917fecdc"))
 read(R/"native-observed-v1/native/report.json",dict(bytes=a.native_report_bytes,sha256=a.native_report_sha256))
 out=R/"strict-v1";out.mkdir(exist_ok=False);control=out/"control";control.mkdir()
 argv=[sys.executable,"-I","-S","-B",str(HERE/"run_pure.py"),"--source-root",str(a.source_root),"--build-root",str(a.build_root),"--basis",str(a.basis),"--source-package",str(a.source_package),"--source-lock-sha256",a.source_lock_sha256,"--native-report-sha256",a.native_report_sha256,"--native",str(R/"native-observed-v1/native"),"--reference",str(reference),"--output",str(out/"pure")]
 save(control/"request-intent.json",dict(argv=argv,cwd=str(R),timeout_seconds=1200))
 spec=importlib.util.spec_from_file_location("step_word_unchanged_pure_supervisor",process);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 receipt=P.execute(argv,control,1200,cwd=R,mirror_stderr=False)
 data_raw=(out/"pure/report.json").read_bytes() if (out/"pure/report.json").is_file() else None
 data=json.loads(data_raw) if data_raw is not None else None
 valid=bool(receipt["started"] and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in BAD))
 passed=bool(valid and receipt["exit_code"]==0 and data and data["status"]=="PASS_EXACT_F64_STEP16_JOINT3837" and data["difference_count"]==0 and data["cases"]==16 and data["cycles"]==128 and data["snapshots"]==3168 and data["fields"]==38016 and data["frames"]==12744 and len(data["negative_controls"])==5 and data["audit"]==dict(process_attempts=0,Torch_import_attempts=0))
 for path,want in inputs.items():need(pin(Path(path).read_bytes())==want,"all whole frozen pure inputs unchanged")
 report=dict(schema="heptatorch.scalar67.step-word16.original-supervised-strict.v1",status="PASS_EXACT_F64_STEP_WORD_PUBLIC16" if passed else "FAIL_EXACT_F64_STEP_WORD_PUBLIC16",process=receipt,pure_report=pin(data_raw) if data_raw is not None else None,whole_original_comparator_report=data["pure_report"] if data is not None else None,difference_count=data["difference_count"] if data is not None else None,inputs=inputs,all_inputs_unchanged=True,original_timeout_seconds=1200,whole_original_supervisor_unchanged=True,no_native_or_Torch_executed_in_comparator=bool(data and data["audit"]==dict(process_attempts=0,Torch_import_attempts=0)),reference_resampled=False,qualification_scope="16new F64 parameter/F64 step cases;12public fields only",full_PyTorch_rewrite_complete=False)
 save(out/"report.json",report);print(json.dumps({k:report[k] for k in ("status","pure_report","difference_count","no_native_or_Torch_executed_in_comparator")}),flush=True);return int(not passed)
if __name__=="__main__":raise SystemExit(main())
