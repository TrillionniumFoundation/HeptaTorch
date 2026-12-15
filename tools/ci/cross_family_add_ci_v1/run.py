#!/usr/bin/env python3
"""Execute the unchanged complete Add92 or inherited88 gate on the cold2281 pair."""
import argparse,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
SOURCE="150d612de44a8566c9f08519375e1d4412b5d197b903d99618a3d297f6f8b3b4"
IMAGE="57329d5a9792f9823943f136e8727f89ba7fa26723f5ccf741c324f1e3c0e10a"
EXPECTED={
 92:dict(frames=6668,owner_observations=22056,ordered_events=28724,fields=164152,files_consumed=3075,supported=64,refusals=28,
  counts=dict(add_create_rollbacks=88,add_holds_reclaimed=88,add_role_refusals=264,adds_created=88,backwards=452,
   chain_holds_reclaimed=432,clear_rollbacks=64,clears=64,create_refusals=216,create_rollbacks=432,domain_refusals=28,
   format_refusals=276,gradients_created=164,late_rollbacks=452,legacy_family_refusals=460,private_chain_backwards=128,
   private_intermediates_retained=424,private_leaf_backwards=64,private_leaves_retained=108,snapshots=9656,tensors_retired=896,views_created=432)),
 88:dict(frames=5440,owner_observations=18268,ordered_events=23708,fields=117232,files_consumed=2675,supported=80,refusals=8,
  counts=dict(backwards=500,late_rollbacks=500,views_created=352,chain_holds_reclaimed=352,create_refusals=304,legacy_family_refusals=352,snapshots=6896))}
def need(ok,message):
 if not ok:raise ValueError(message)
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"whole ordinary input")
 raw=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable complete input")
 return raw
def pin(p):b=read(p);return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--cases",type=int,choices=(92,88),required=True)
 for n in("gate","build-root","reference","original-package","supervisor","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
 count=a.cases;wanted=EXPECTED[count];gate=a.gate.resolve(strict=True);build=a.build_root.resolve(strict=True)
 out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);sup=a.supervisor.resolve(strict=True)
 need(pin(sup)["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","whole original supervisor")
 spec=importlib.util.spec_from_file_location("add_ci_original_supervisor",sup);process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
 argv=[sys.executable,"-I","-S","-B",str(gate/"run.py"),"--binary",str(build/"cold-a/native/heptatorch"),
  "--build-report",str(build/"cold-a/native/build.json"),"--reference",str(a.reference.resolve(strict=True)),
  "--original-package",str(a.original_package.resolve(strict=True)),"--supervisor",str(sup),"--output",str(out/"gate")]
 report=dict(status="RUNNING",independent_CI=True,ci_commit=os.environ.get("GITHUB_SHA"),cases=count,
  canonical_default_runtime_changed=False,full_pytorch_rewrite_complete=False,complete_PyTorch_contracts_closed=0)
 (out/"execution").mkdir()
 try:
  receipt=process.execute(argv,out/"execution",10800,cwd=gate,mirror_stderr=False);report["execution"]=receipt
  need(receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]
   and not receipt.get("timed_out")and not receipt.get("execution_error")and not receipt["forced_cleanup"]
   and not receipt["cleanup_errors"]and not receipt["running_descendants_after_cleanup"]and not receipt["terminated_process_groups"],
   "whole clean complete original native and replay process")
  for ch in("stdout","stderr"):
   need(pin(out/"execution"/("runner."+ch))==dict(bytes=receipt[ch+"_bytes"],sha256=receipt[ch+"_sha256"]),"every actual whole process stream")
  need(receipt["stderr_bytes"]==0,"no discarded stderr")
  native=json.loads(read(out/"gate/native/report.json"));pure=json.loads(read(out/"gate/replay.json"));outer=json.loads(read(out/"gate/report.json"))
  need(native["status"]=="PASS_COMPLETE_TYPED_BACKWARD%d_NATIVE"%count
   and pure["status"]=="PASS_COMPLETE_TYPED_BACKWARD%d_RAW_REPLAY"%count
   and outer["status"]=="PASS_SUPERVISED_TYPED_BACKWARD%d_WITH_COMPLETE_RAW_REPLAY"%count,"complete original three gates")
  for k in("frames","owner_observations","ordered_events","fields"):
   need(native[k]==pure[k]==outer[k]==wanted[k],"complete exact original "+k)
  need(len(native["children"])==pure["children"]==outer["original_reference_cases"]==count,"all original sessions")
  need(pure["files_consumed"]==wanted["files_consumed"],"complete exact original raw file population")
  need(native["actual_counts"]==pure["actual_counts"]==outer["actual_counts"],"all original independent lifecycle counts")
  for key,value in wanted["counts"].items():need(native["actual_counts"][key]==value,"exact original lifecycle count "+key)
  if count==92:need(native["actual_counts"]==wanted["counts"],"complete predetermined Add92 counts")
  need(native["source_sha256"]==pure["source_sha256"]==outer["source_sha256"]==SOURCE,"one complete fixed source")
  need(native["native_sha256"]==pure["native_sha256"]==outer["native_sha256"]==IMAGE,"same fixed2281 native image")
  need(native["build"]["functions"]==2281 and native["build"]["units"]==41,"complete current build denominator")
  report.update(status="PASS_INDEPENDENT_COLD2281_COMPLETE_%d_NATIVE_AND_REPLAY"%count,
   source_sha256=SOURCE,native_sha256=IMAGE,original_reference_cases=count,actual_supported_cases=wanted["supported"],domain_refusals=wanted["refusals"],
   fresh_actual_Torch=True,actual_counts=native["actual_counts"],frames=native["frames"],owner_observations=native["owner_observations"],
   ordered_events=native["ordered_events"],fields=native["fields"],files_consumed=pure["files_consumed"],
   native_report=pin(out/"gate/native/report.json"),pure_report=pin(out/"gate/replay.json"),supervised_report=pin(out/"gate/report.json"),
   retained_graph_only=True,native_allocator_faults_executed=False,original_predicates_unchanged=True)
 except BaseException as e:
  report.update(status="FAIL",error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc());raise
 finally:(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:report[k]for k in("status","original_reference_cases","actual_supported_cases","frames","fields","files_consumed")}))
if __name__=="__main__":main()
