#!/usr/bin/env python3
"""Bound all160 addition/subtraction cases with the original full native/replay resource and process predicates."""
import argparse,hashlib,importlib.util,json,sys,time,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch")
sys.path.insert(0,str(HERE))
import binding
def main():
 p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 binding.arguments(p);p.add_argument("--mode",choices=("native","replay"),required=True)
 for name in ("reference","output"):p.add_argument("--"+name,type=Path,required=True)
 p.add_argument("--evidence",type=Path);a=p.parse_args()
 binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated full gate")
 binding.need((a.mode=="replay")==(a.evidence is not None),"only full raw replay receives immutable native evidence")
 for k,v in vars(a).items():
  if isinstance(v,Path):setattr(a,k,v.absolute())
 group=a.output;group.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 binding.configure(a)
 resource_path=ROOT/"tools/ci/common2699_original_groups_v1/resource.py"
 binding.need(binding.identity(resource_path)==dict(bytes=7709,sha256="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"),"full original resource source")
 binding.need(binding.identity(ROOT/"tests/current_runtime_process.py")==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"full original exact-PID source")
 resource=binding.load(resource_path,"f64_saved_complete_original_gate_resource")
 limits=dict(schema="heptatorch.f64-saved-full-native-resource.v1",startup_disk_bytes=3<<30,disk_reserve_bytes=2<<30,
  startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=1536<<20,stop_before_group_bytes=1408<<20,
  sample_interval_seconds=2,timeout_seconds=3600,original_native_numeric_Owner_Saved_reference_and_rollback_predicates_unchanged=True)
 initial=resource.observation(group,group);binding.save(group/"resource-start.json",dict(profile=limits,actual=initial))
 binding.need(resource.violation(initial,limits,startup=True) is None,"complete explicit whole-population startup profile")
 argv=[sys.executable,"-I","-S","-B",str(HERE/"run.py")]
 for k,v in vars(a).items():
  if v is not None:argv+=["--"+k.replace("_","-"),str(group/"execution" if k=="output" else v)]
 binding.save(group/"argv.json",argv)
 source_map=binding.capture_map();pins={str(path):binding.identity(path) for path in source_map.values()}
 binding.save(group/"inputs-before.json",pins)
 result=dict(schema="heptatorch.f64-saved-full-gate-attempt.v1",status="RUNNING",mode=a.mode)
 try:
  process=resource.execute(argv,group/"control",3600,group,group,limits)
  binding.need(process.get("exit_code")==0 and process.get("stdout_EOF") is True and process.get("stderr_EOF") is True and not process.get("resource_violation") and not process.get("timed_out") and not process.get("forced_cleanup") and not process.get("cleanup_errors") and not process.get("running_descendants_after_cleanup") and not process.get("execution_error"),"complete original full gate process")
  binding.need((group/"control/runner.stderr").read_bytes()==b"","whole original strict stderr")
  after={path:binding.identity(path) for path in pins};binding.save(group/"inputs-after.json",after);binding.need(after==pins,"all whole actual producer bytes unchanged")
  current=resource.observation(group,group);binding.need(resource.violation(current,limits) is None,"entire actual output and runtime resource profile")
  report=json.loads(binding.read(group/"execution/report.json"))
  expected="PASS_160_F64_ADD_SUB_BOUNDED_GATE"+("_FULL_RAW_REPLAY" if a.mode=="replay" else "")
  binding.need(report["status"]==expected and report["cases"]==report["sessions"]==160 and report["failed_cases"]==0 and report["actual_backward_calls"]==408 and report["genuine_Saved_errors"]==0 and report["successful_backward_calls"]==408 and report["actual_mutations"]==48,"all160 complete actual addition/subtraction or pure sessions")
  result.update(status=expected,process=process,report=binding.identity(group/"execution/report.json"),all_inputs_unchanged=True,final_resource=current)
 except BaseException:
  result.update(status="FAIL_COMPLETE_F64_SAVED_GATE_RETAINED",traceback=traceback.format_exc());raise
 finally:
  result["elapsed_seconds"]=time.monotonic()-started;binding.save(group/"report.json",result)
 print(json.dumps({k:result[k] for k in ("status","mode","report","elapsed_seconds")}),flush=True)
if __name__=="__main__":main()
