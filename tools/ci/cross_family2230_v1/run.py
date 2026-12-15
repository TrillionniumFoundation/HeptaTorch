#!/usr/bin/env python3
"""Run every original mixed88 numerical/Owner predicate on the fresh CI cold pair."""
import argparse,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
def need(ok,message):
 if not ok:raise ValueError(message)
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary complete input")
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"whole stable input")
 return raw
def pin(p):b=read(p);return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in("gate","build-root","reference","original-package","supervisor","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
 gate=a.gate.resolve(strict=True);build=a.build_root.resolve(strict=True);out=a.output.absolute();out.mkdir(parents=True,exist_ok=False)
 sup=a.supervisor.resolve(strict=True);need(pin(sup)["sha256"]=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523","whole original process-tree supervisor")
 spec=importlib.util.spec_from_file_location("mixed2230_original_supervisor",sup);process=importlib.util.module_from_spec(spec);spec.loader.exec_module(process)
 command=[sys.executable,"-I","-S","-B",str(gate/"run.py"),"--binary",str(build/"cold-a/native/heptatorch"),
  "--build-report",str(build/"cold-a/native/build.json"),"--reference",str(a.reference.resolve(strict=True)),
  "--original-package",str(a.original_package.resolve(strict=True)),"--supervisor",str(sup),"--output",str(out/"gate")]
 report=dict(status="RUNNING",independent_CI=True,ci_commit=os.environ.get("GITHUB_SHA"),
  canonical_default_runtime_changed=False,full_pytorch_rewrite_complete=False,complete_PyTorch_contracts_closed=0)
 (out/"execution").mkdir()
 try:
  receipt=process.execute(command,out/"execution",10800,cwd=gate,mirror_stderr=False);report["execution"]=receipt
  need(receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]
   and not receipt.get("timed_out")and not receipt.get("execution_error")and not receipt["forced_cleanup"]
   and not receipt["cleanup_errors"]and not receipt["running_descendants_after_cleanup"],"whole actual88 clean native/replay process")
  for channel in("stdout","stderr"):
   need(pin(out/"execution"/("runner."+channel))==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"entire original CI process stream")
  need(receipt["stderr_bytes"]==0,"no hidden stderr")
  native=json.loads(read(out/"gate/native/report.json"));pure=json.loads(read(out/"gate/replay.json"));outer=json.loads(read(out/"gate/report.json"))
  need(native["status"]=="PASS_COMPLETE_TYPED_BACKWARD88_NATIVE"and pure["status"]=="PASS_COMPLETE_TYPED_BACKWARD88_RAW_REPLAY"
   and outer["status"]=="PASS_SUPERVISED_TYPED_BACKWARD88_WITH_COMPLETE_RAW_REPLAY","complete original three gates")
  for key,value in dict(frames=5440,owner_observations=18268,ordered_events=23708,fields=117232).items():
   need(native[key]==pure[key]==outer[key]==value,"whole original88 field count "+key)
  need(len(native["children"])==pure["children"]==outer["original_reference_cases"]==88,"all88 original sessions")
  need(pure["files_consumed"]==2675,"every original raw file consumed")
  need(native["actual_counts"]==pure["actual_counts"]==outer["actual_counts"],"all original independent counts")
  for key,value in dict(backwards=500,late_rollbacks=500,views_created=352,chain_holds_reclaimed=352,
   create_refusals=304,legacy_family_refusals=352,snapshots=6896).items():
   need(native["actual_counts"][key]==value,"every original lifecycle count "+key)
  report.update(status="PASS_INDEPENDENT_COLD2230_MIXED88_NATIVE_AND_COMPLETE_REPLAY",
   source_sha256=native["source_sha256"],native_sha256=native["native_sha256"],
   original_reference_cases=88,actual_supported_cases=80,domain_refusals=8,
   fresh_actual_Torch=True,actual_counts=native["actual_counts"],
   frames=native["frames"],owner_observations=native["owner_observations"],
   ordered_events=native["ordered_events"],fields=native["fields"],files_consumed=pure["files_consumed"],
   native_report=pin(out/"gate/native/report.json"),pure_report=pin(out/"gate/replay.json"),supervised_report=pin(out/"gate/report.json"),
   multi_parent_Add_qualified=False,retained_graph_only=True,native_allocator_faults_executed=False)
 except BaseException as error:
  report.update(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc());raise
 finally:(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
 print(json.dumps({k:report[k]for k in("status","original_reference_cases","actual_supported_cases","frames","fields","files_consumed")}))
if __name__=="__main__":main()
