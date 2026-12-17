#!/usr/bin/env python3
"""Complete empty48 actual reference admission under the unchanged resource supervisor."""
import hashlib,importlib.util,json,sys,time,traceback
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-empty48-native-source-v4/repository")
OUT=Path("/tmp/HeptaTorch-empty48-native-source-v4/reference-admission")
ARGV=json.loads("[\"/usr/bin/python3\",\"-I\",\"-S\",\"-B\",\"/tmp/HeptaTorch-empty48-native-source-v4/repository/tests/f64_sgd_empty_v1/check_complete_reference.py\",\"--reference\",\"/tmp/HeptaTorch-f64-sgd-empty48-reference-v1\",\"--output\",\"/tmp/HeptaTorch-empty48-native-source-v4/reference-admission/readback\"]")
def need(ok,message):
 if not ok:raise ValueError(message)
def save(path,value):
 with path.open("x") as stream:json.dump(value,stream,sort_keys=True,indent=2);stream.write(chr(10))
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated full read-only admission")
 OUT.mkdir(parents=True,exist_ok=False);started=time.monotonic()
 path=ROOT/"tools/ci/common2699_original_groups_v1/resource.py";raw=path.read_bytes()
 need(hashlib.sha256(raw).hexdigest()=="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3","whole frozen resource")
 spec=importlib.util.spec_from_file_location("sgd_saved_original_resource",path);resource=importlib.util.module_from_spec(spec);spec.loader.exec_module(resource)
 limits=dict(schema="heptatorch.empty48.complete-reference.resource.v1",startup_disk_bytes=3<<30,disk_reserve_bytes=2<<30,startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=1536<<20,stop_before_group_bytes=1408<<20,sample_interval_seconds=2,timeout_seconds=600)
 initial=resource.observation(OUT,OUT);save(OUT/"plan.json",dict(argv=ARGV,limits=limits,initial=initial))
 result=dict(schema="heptatorch.empty48.complete-reference.actual-readback.v1",status="RUNNING",native_executed=False,Torch_executed=False);process=None
 try:
  need(resource.violation(initial,limits,startup=True) is None,"original full native-sized startup preserved for complete cold-only read")
  process=resource.execute(ARGV,OUT/"process",600,OUT,OUT,limits)
  need(process.get("exit_code")==0 and process.get("stdout_EOF") is True and process.get("stderr_EOF") is True and not process.get("timed_out") and not process.get("resource_violation") and not process.get("forced_cleanup") and not process.get("cleanup_errors") and not process.get("running_descendants_after_cleanup") and not process.get("execution_error"),"whole original cold-read process")
  need((OUT/"process/runner.stderr").read_bytes()==b"","whole empty cold-read stderr")
  raw=(OUT/"readback/report.json").read_bytes();lock=json.loads(raw)
  need(lock["status"]=="PASS_COMPLETE_ACTUAL_EMPTY48_REFERENCE" and lock["cases"]==48 and lock["actual_sgd_steps"]==144 and not lock["native_executed"] and not lock["Torch_executed"],"all48 complete physical reference observations")
  result.update(status="PASS_COMPLETE_PHYSICAL_EMPTY48_REFERENCE_ONLY",reference_report=dict(path=str(OUT/"readback/report.json"),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),reference=lock)
 except BaseException:
  result.update(status="FAIL_COMPLETE_EMPTY48_REFERENCE_READBACK_RETAINED",traceback=traceback.format_exc());raise
 finally:
  result.update(process=process,elapsed_seconds=time.monotonic()-started,final_resource=resource.observation(OUT,OUT));save(OUT/"report.json",result)
 print(json.dumps(dict(status=result["status"],elapsed_seconds=result["elapsed_seconds"],reference_report=result["reference_report"])),flush=True)
if __name__=="__main__":main()
