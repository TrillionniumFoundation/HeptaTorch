#!/usr/bin/env python3
"""Stage complete fixed inputs, supervise full24 numerical execution and pure replay."""
import argparse,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import core
SUPERVISOR_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for name in ("profile","repository","binary","build-report","reference","output"):p.add_argument("--"+name,type=Path,required=True)
 p.add_argument("--inherited",type=Path,default=HERE.parent/"typed_view_vjp_common_v1")
 p.add_argument("--supervisor",type=Path)
 p.add_argument("--mode",choices=("extension","inherited212"),required=True);a=p.parse_args()
 core.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated full fixed24 process coordinator")
 c=core.Context(a.profile,a.inherited,a.mode);inventory=c.inventory();sources=c.source_paths()
 core.need(set(sources)==set(inventory),"all exact staged producer paths")
 repository=a.repository.resolve(strict=True)
 supervisor=(a.supervisor or repository/"tests/current_runtime_process.py").resolve(strict=True)
 core.need(core.identity(supervisor)["sha256"]==SUPERVISOR_SHA,"fixed complete process-tree supervisor")
 process=core.load(supervisor,"original_complete_successor_process_supervisor")
 output=a.output.resolve();output.mkdir(parents=True,exist_ok=False)
 for name,path in sources.items():
  target=output/"producer"/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(path.read_bytes())
 core.need(inventory=={name:core.identity(output/"producer"/name) for name in inventory},"every actual newly executed producer copied completely")
 records=[];report=dict(schema="heptatorch.original24-successor-scope.supervised.v1",status="RUNNING",scope=c.description,producer_files=inventory,supervisor=core.identity(supervisor),processes=records,full_pytorch_rewrite_complete=False)
 staged=output/"producer";common=["--profile",str(staged/"profile.py"),"--inherited",str(staged/"inherited"),"--mode",a.mode]
 def execute(label,arguments):
  destination=output/"processes"/label;destination.mkdir(parents=True)
  result=process.execute([sys.executable,"-I","-S","-B",*arguments],destination,1200,cwd=repository)
  records.append(dict(stage=label,receipt=str(destination/"runner.json"),receipt_identity=core.identity(destination/"runner.json")))
  core.need(result["started"] and result["exit_code"]==0 and result["stdout_EOF"] and result["stderr_EOF"] and not result.get("timed_out") and not result.get("execution_error") and not result["forced_cleanup"] and not result["cleanup_errors"] and not result["running_descendants_after_cleanup"],(label,"entire clean supervised process"))
  for channel in ("stdout","stderr"):
   core.need(core.identity(destination/("runner."+channel))==dict(bytes=result[channel+"_bytes"],sha256=result[channel+"_sha256"]),"whole actual supervised process streams")
 try:
  execute("native24",[str(staged/"core/qualify.py"),*common,"--repository",str(repository),"--binary",str(a.binary.resolve(strict=True)),"--build-report",str(a.build_report.resolve(strict=True)),"--reference",str(a.reference.resolve(strict=True)),"--output",str(output/"native")])
  execute("raw-replay",[str(staged/"core/read_record.py"),*common,"--record",str(output/"native"),"--output",str(output/"replay.json")])
  native=json.loads((output/"native/report.json").read_bytes());replay=json.loads((output/"replay.json").read_bytes())
  core.need(native["status"]=="PASS_FIXED24_SUCCESSOR_SCOPE_NATIVE" and replay["status"]=="PASS_COMPLETE_FIXED24_SUCCESSOR_SCOPE_RAW_REPLAY" and native["actual_counts"]==replay["actual_counts"] and native["complete_denominators"]==replay["complete_denominators"] and native["scope"]==replay["scope"]==c.description and replay["native_record"]==core.identity(output/"native/report.json"),"actual complete numerical/Owner execution and entire pure raw replay agree")
  core.need(c.inventory()==inventory=={name:core.identity(staged/name) for name in inventory},"all original and newly executed producer bytes unchanged")
  core.need(report["supervisor"]==core.identity(supervisor),"whole process supervisor unchanged")
  report.update(status="PASS_SUPERVISED_FIXED24_SUCCESSOR_SCOPE_AND_RAW_REPLAY",source_sha256=c.profile.SOURCE_SHA,native_sha256=c.profile.NATIVE_SHA,functions=c.profile.FUNCTIONS,native_report=core.identity(output/"native/report.json"),replay_report=core.identity(output/"replay.json"),actual_counts=native["actual_counts"],complete_denominators=native["complete_denominators"],original_reference_cases=24,scope_supported=12+len(c.added),scope_refused=12-len(c.added),complete_native_execution_and_raw_replay=True,native_executed=True,full_build_bound_before_and_after=True,complete_fresh_reference_bound_before_and_after=True,original24_inputs_and_labels_unmodified=True,new_gate_cases_complete_byte_inverse=True,other_runtime_acceptance_inherited=False,explicit_seeded_VJP_executed=True,automatic_backward=False,native_allocator_failures_executed=False)
 except BaseException as error:
  report.update(status="FAIL",error_type=type(error).__name__,error=str(error));raise
 finally:core.dump(output/"report.json",report)
 print(json.dumps(dict(status=report["status"],scope=c.profile.SCOPE,mode=c.mode,actual_counts=report["actual_counts"],complete_denominators=report["complete_denominators"]),sort_keys=True),flush=True)
if __name__=="__main__":main()
