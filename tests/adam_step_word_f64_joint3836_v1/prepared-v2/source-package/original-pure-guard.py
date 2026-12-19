#!/usr/bin/env python3
"""Run only the immutable pure comparator under the original1200-second supervisor."""
import hashlib,importlib.util,json,os,sys
from pathlib import Path
R=Path("/tmp/HeptaTorch-adam-step-word-original16-H-reproduction-v1")
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
 p.chmod(0o644)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated original supervision");os.umask(0o022);inputs={}
 def read(p,want):
  raw=p.read_bytes();need(pin(raw)==want,"exact entire frozen pure input");inputs[str(p)]=want;return raw
 process=R/"basis-process.py"
 read(process,dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"))
 gate=json.loads(read(R/"pure-consumer-source-gate-v1.json",dict(bytes=7457,sha256="5ae2345535b4bfe4972d4ed477ec09edd0e8a118d541111880ae6bf3dd261cc0")))
 need(gate["status"]=="PASS_COMPLETE_PURE_CONSUMER_SOURCE_ONLY" and gate["files"]==25 and gate["original_native_files_whole_equal"]==22,"complete actual pure source gate")
 for path,want in gate["source_inputs"].items():read(Path(path),want)
 reference=Path("/tmp/HeptaTorch-adam-step-word-complete-reference-reassembly-H-v1/restored-v1/original/reference-step-word/actual-provenance/adam-step-word-f64-report.json")
 read(reference,dict(bytes=2431594,sha256="58ebf98ef8f8d1b0682d9bad6e5e273d65c72ca888dc611d63584334917fecdc"))
 read(R/"native-observed-v1/native/report.json",dict(bytes=2103127,sha256="aecc111b8e4928b072f620a2f8aa3fd681dd3b6fcb873a7701854861a4a74f37"))
 out=R/"strict-v1";out.mkdir(exist_ok=False);control=out/"control";control.mkdir()
 argv=[sys.executable,"-I","-S","-B",str(R/"pure-consumer-v1/compare_component.py"),"--native",str(R/"native-observed-v1/native"),"--reference",str(reference),"--output",str(out/"pure")]
 save(control/"request-intent.json",dict(argv=argv,cwd=str(R),timeout_seconds=1200))
 spec=importlib.util.spec_from_file_location("step_word_unchanged_pure_supervisor",process);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 receipt=P.execute(argv,control,1200,cwd=R,mirror_stderr=False)
 data_raw=(out/"pure/report.json").read_bytes() if (out/"pure/report.json").is_file() else None
 data=json.loads(data_raw) if data_raw is not None else None
 valid=bool(receipt["started"] and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in BAD))
 passed=bool(valid and receipt["exit_code"]==0 and data and data["status"]=="PASS_EXACT_FROZEN_PUBLIC12_FIELDS" and data["difference_count"]==0 and data["cases"]==16 and data["cycles"]==128 and data["snapshots"]==3168 and data["fields"]==38016 and data["frames"]==12744 and len(data["negative_controls"])==5 and data["audit"]==dict(process_attempts=0,Torch_import_attempts=0))
 for path,want in inputs.items():need(pin(Path(path).read_bytes())==want,"all whole frozen pure inputs unchanged")
 report=dict(schema="heptatorch.scalar67.step-word16.original-supervised-strict.v1",status="PASS_EXACT_F64_STEP_WORD_PUBLIC16" if passed else "FAIL_EXACT_F64_STEP_WORD_PUBLIC16",process=receipt,pure_report=pin(data_raw) if data_raw is not None else None,difference_count=data["difference_count"] if data is not None else None,inputs=inputs,all_inputs_unchanged=True,original_timeout_seconds=1200,whole_original_supervisor_unchanged=True,no_native_or_Torch_executed_in_comparator=bool(data and data["audit"]==dict(process_attempts=0,Torch_import_attempts=0)),reference_resampled=False,qualification_scope="16new F64 parameter/F64 step cases;12public fields only",full_PyTorch_rewrite_complete=False)
 save(out/"report.json",report);print(json.dumps({k:report[k] for k in ("status","pure_report","difference_count","no_native_or_Torch_executed_in_comparator")}),flush=True);return int(not passed)
if __name__=="__main__":raise SystemExit(main())
