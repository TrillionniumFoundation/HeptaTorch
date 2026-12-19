#!/usr/bin/env python3
"""One new public native observation, under the unchanged original1200s supervisor."""
import hashlib,importlib.util,json,os,sys
from pathlib import Path
R=Path("/tmp/HeptaTorch-adam-step-word-original16-H-reproduction-v1")
COLD=Path("/tmp/HeptaTorch-primary-offline-recovery-v1/shared/step67")
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(p,v):
 with p.open("x") as f:f.write(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
 p.chmod(0o644)
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated execution");os.umask(0o022)
 package=R/"native-consumer-v1";process=R/"basis-process.py";gatepath=R/"native-consumer-source-gate-v1.json";inputs={}
 def read(p,want=None):
  raw=p.read_bytes();actual=pin(raw)
  if want is not None:need(actual==want,"complete frozen admission input")
  inputs[str(p)]=actual;return raw
 need(pin(read(process))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole unchanged original supervisor")
 gate=json.loads(read(gatepath,dict(bytes=17490,sha256="0598d1e8d340ba5df9a98e70f9cd662d06f595978200039ace51fc342bee0579")))
 need(gate["status"]=="PASS_COMPLETE_STEP_WORD_PUBLIC16_CONSUMER_SOURCE_ONLY" and gate["files"]==22 and gate["planned_snapshots"]==3168 and gate["planned_frames"]==12744,"complete actual source gate")
 for name,want in gate["source_inputs"].items():read(package/name,want)
 cold=json.loads(read(COLD/"native-v2/report.json",dict(bytes=10468,sha256="2774e1f0573b3fe14972d442493012c3db5dd8a7b1c3dd5bdd8d2dc1b7cb3370")))
 need(cold["status"]=="PASS_COMPLETE_PAIRED_NATIVE_BUILD_ONLY" and cold["all_inputs_unchanged"] and cold["outer_timeout_seconds"]==3600 and cold["child_phase_timeout_seconds"]==1200,"complete existing cold supervision")
 out=R/"native-observed-v1";out.mkdir(exist_ok=False);control=out/"control";control.mkdir()
 argv=[sys.executable,"-I","-S","-B",str(package/"run_native.py"),"--root",str(COLD),"--output",str(out/"native")]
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
