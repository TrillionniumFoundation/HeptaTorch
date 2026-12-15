#!/usr/bin/env python3
"""Stage exact136 producers, supervise native and pure replay, retain complete authorities."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import support,build_binding,execution_support as X
SUPERVISOR_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n in("binary","build-report","reference","original-package","supervisor","output"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args();support.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated whole136 coordinator")
 for n in("binary","build_report","reference","original_package","supervisor"):setattr(a,n,getattr(a,n).resolve(strict=True))
 support.need(support.identity(a.supervisor)["sha256"]==SUPERVISOR_SHA,"entire unchanged process-tree supervisor")
 process=support.load(a.supervisor,"typed220_unchanged_process_supervisor")
 inventory=X.producer_inventory();out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
 for name in inventory:
  target=out/"producer"/name;target.parent.mkdir(parents=True,exist_ok=True)
  with target.open("xb")as stream:stream.write((HERE/name).read_bytes())
 support.need(inventory=={n:support.identity(out/"producer"/n)for n in inventory},"complete staged producer copy")
 records=[];report=dict(schema="heptatorch.typed-backward220.supervised136.v1",status="RUNNING",
     producer_files=inventory,supervisor=support.identity(a.supervisor),processes=records,full_pytorch_rewrite_complete=False)
 def child(label,arguments):
  destination=out/"processes"/label;destination.mkdir(parents=True)
  command=[sys.executable,"-I","-S","-B",*arguments]
  result=process.execute(command,destination,3600,cwd=a.supervisor.parents[1])
  records.append(dict(stage=label,receipt=str(destination/"runner.json"),receipt_identity=support.identity(destination/"runner.json")))
  support.need(result["started"]and result["exit_code"]==0 and result["stdout_EOF"]and result["stderr_EOF"]
      and not result.get("timed_out")and not result.get("execution_error")and not result["forced_cleanup"]
      and not result["cleanup_errors"]and not result["running_descendants_after_cleanup"],(label,"complete clean supervised process"))
  for channel in("stdout","stderr"):
   support.need(support.identity(destination/("runner."+channel))==dict(bytes=result[channel+"_bytes"],sha256=result[channel+"_sha256"]),"whole retained actual process stream")
 try:
  child("native136",[str(out/"producer/qualify.py"),"--binary",str(a.binary),"--build-report",str(a.build_report),"--reference",str(a.reference),"--original-package",str(a.original_package),"--output",str(out/"native")])
  child("raw-replay136",[str(out/"producer/read_record.py"),"--record",str(out/"native"),"--original-package",str(a.original_package),"--output",str(out/"replay.json")])
  native=json.loads((out/"native/report.json").read_bytes());replay=json.loads((out/"replay.json").read_bytes())
  support.need(native["status"]=="PASS_COMPLETE_TYPED_BACKWARD136_NATIVE"and replay["status"]=="PASS_COMPLETE_TYPED_BACKWARD136_RAW_REPLAY"
      and native["actual_counts"]==replay["actual_counts"]and replay["native_record"]==support.identity(out/"native/report.json"),"actual136 native and complete pure raw replay agree")
  support.need(all(native[n]==replay[n]for n in("frames","owner_observations","ordered_events","fields")),"all actual complete136 denominator fields")
  support.need(inventory==X.producer_inventory()=={n:support.identity(out/"producer"/n)for n in inventory}
      and report["supervisor"]==support.identity(a.supervisor),"all staged/original producer and process supervisor bytes unchanged")
  report.update(status="PASS_SUPERVISED_TYPED_BACKWARD136_WITH_COMPLETE_RAW_REPLAY",source_sha256=build_binding.SOURCE_SHA,native_sha256=build_binding.NATIVE_SHA,
      native_report=support.identity(out/"native/report.json"),replay_report=support.identity(out/"replay.json"),
      actual_counts=native["actual_counts"],frames=native["frames"],owner_observations=native["owner_observations"],ordered_events=native["ordered_events"],fields=native["fields"],
      original_reference_cases=136,native_executed=True,all120_actual_backwards_qualified=True,all136_actual_raw_replays_complete=True,
      complete_build_and_fresh_reference_bound_before_and_after=True,retained_graph_only=True,native_allocator_faults_executed=False)
 except BaseException as error:
  report.update(status="FAIL",error_type=type(error).__name__,error=str(error));raise
 finally:support.dump(out/"report.json",report)
 print(json.dumps(dict(status=report["status"],actual_counts=report["actual_counts"],frames=report["frames"],owner_observations=report["owner_observations"],ordered_events=report["ordered_events"])),flush=True)
if __name__=="__main__":main()
