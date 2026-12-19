#!/usr/bin/env python3
"""One new public native observation, under the unchanged original1200s supervisor."""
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
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated execution");os.umask(0o022)
 a=arguments();R=a.root;package=HERE;process=HERE/"basis-consumer/basis-process.py";gatepath=a.source_gate;inputs={}
 def read(p,want=None):
  raw=p.read_bytes();actual=pin(raw)
  if want is not None:need(actual==want,"complete frozen admission input")
  inputs[str(p)]=actual;return raw
 need(pin(read(process))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole unchanged original supervisor")
 gate=json.loads(read(gatepath,dict(bytes=a.source_gate_bytes,sha256=a.source_gate_sha256)))
 need(gate["status"]=="PASS_UNCHANGED_F64_STEP16_JOINT3837_CONSUMER_SOURCE_ONLY" and gate["original_native_files"]==22 and gate["complete_original_native_gate"]["files"]==22 and gate["all_original_source_checks_actually_executed"] and gate["source_index"]["sha256"]==a.source_lock_sha256 and gate["planned_snapshots"]==3168 and gate["planned_frames"]==12744,"complete actual source gate")
 for name,want in gate["source_inputs"].items():read(package/name,want)
 need(gate["audit"]==dict(process_attempts=0,Torch_import_attempts=0),"whole original source gates execute no backend")
 out=R/"native-observed-v1";out.mkdir(exist_ok=False);control=out/"control";control.mkdir()
 argv=[sys.executable,"-I","-S","-B",str(package/"run_native.py"),"--source-root",str(a.source_root),"--build-root",str(a.build_root),"--basis",str(a.basis),"--source-package",str(a.source_package),"--source-lock-sha256",a.source_lock_sha256,"--output",str(out/"native")]
 save(control/"request-intent.json",dict(argv=argv,cwd=str(R),timeout_seconds=1200))
 spec=importlib.util.spec_from_file_location("step_word_original_process_supervisor",process);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 receipt=P.execute(argv,control,1200,cwd=R,mirror_stderr=False)
 need(receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"] and receipt["stderr_bytes"]==0 and not any(receipt.get(k) for k in BAD),"whole actual zero native terminal")
 data_raw=(out/"native/report.json").read_bytes();data=json.loads(data_raw)
 need(data["status"]=="PASS_COMPLETE_PUBLIC16_STEP_WORD_NATIVE_OBSERVATIONS" and data["cases"]==16 and data["cycles"]==128 and data["snapshots"]==3168 and data["frames"]==12744 and not data["failed_cases"],"all original public phases and new complete snapshots")
 for path,want in inputs.items():need(pin(Path(path).read_bytes())==want,"whole admitted source inputs unchanged")
 report=dict(schema="heptatorch.scalar67.public-step-word-native16.original-supervision.v1",status="PASS_COMPLETE_STEP_WORD_F64_NATIVE16_OBSERVATIONS",cases=16,cycles=128,snapshots=3168,frames=12744,source=data["source"],native=data["native"],native_report=pin(data_raw),process=receipt,inputs=inputs,all_inputs_unchanged=True,original_child_timeout_seconds=1200,whole_original_supervisor_unchanged=True,Torch_executed=False,fixed_reference_compared=False,numerical_qualification_granted=False,old_reference_resampled=False)
 save(out/"report.json",report);print(json.dumps({k:report[k] for k in ("status","cases","cycles","snapshots","frames","native_report")}),flush=True)
if __name__=="__main__":main()
