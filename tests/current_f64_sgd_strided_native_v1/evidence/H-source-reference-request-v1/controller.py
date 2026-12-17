#!/usr/bin/env python3
"""Complete read-only new56 reference admission under the original resource supervisor."""
import hashlib,importlib.util,json,sys,time,traceback
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-current3151-strided56-warning-source-v2/repository")
OUT=Path("/tmp/HeptaTorch-current3151-strided56-native-source-v1/reference-readback")
ARGV=json.loads("[\"/usr/bin/python3\",\"-I\",\"-S\",\"-B\",\"/tmp/HeptaTorch-current3151-strided56-warning-source-v2/repository/tests/current_f64_sgd_strided_native_v1/read_reference.py\",\"--reference\",\"/tmp/HeptaTorch-current3151-strided56-reference-v2/reference\",\"--output\",\"/tmp/HeptaTorch-current3151-strided56-native-source-v1/reference-readback/readback\"]")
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
 limits=dict(schema="heptatorch.current3151.strided56.reference-readback-resource.v1",startup_disk_bytes=3<<30,disk_reserve_bytes=2<<30,startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=1536<<20,stop_before_group_bytes=1408<<20,sample_interval_seconds=2,timeout_seconds=600)
 initial=resource.observation(OUT,OUT);save(OUT/"plan.json",dict(argv=ARGV,limits=limits,initial=initial))
 result=dict(schema="heptatorch.current3151.strided56.actual-reference-readback.v1",status="RUNNING",native_executed=False,Torch_executed=False);process=None
 try:
  need(resource.violation(initial,limits,startup=True) is None,"original full native-sized startup preserved for complete cold-only read")
  process=resource.execute(ARGV,OUT/"process",600,OUT,OUT,limits)
  need(process.get("exit_code")==0 and process.get("stdout_EOF") is True and process.get("stderr_EOF") is True and not process.get("timed_out") and not process.get("resource_violation") and not process.get("forced_cleanup") and not process.get("cleanup_errors") and not process.get("running_descendants_after_cleanup") and not process.get("execution_error"),"whole original cold-read process")
  need((OUT/"process/runner.stderr").read_bytes()==b"","whole empty cold-read stderr")
  raw=(OUT/"readback/report.json").read_bytes();reference=json.loads(raw)
  need(reference["status"]=="PASS_COMPLETE_STRIDED56_REFERENCE_ONLY" and reference["cases"]==56 and reference["events"]==392 and not reference["native_executed"] and not reference["Torch_executed"],"full original new56 physical reference admission")
  warning=reference["proof"]["complete_actual_warning_admission"]
  need(warning["all_warning_bytes_checked"] and warning["all_three_complete_sources_and_physical_identities_checked"] and len(warning["warnings"])==1,"whole actual549-byte warning and physical producer identities")
  result.update(status="PASS_COMPLETE_STRIDED56_PHYSICAL_REFERENCE_ONLY",complete_reference=dict(path=str(OUT/"readback/report.json"),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),cases=56,events=392,actual_warning_events=1)
 except BaseException:
  result.update(status="FAIL_COMPLETE_REFERENCE_READBACK_RETAINED",traceback=traceback.format_exc());raise
 finally:
  result.update(process=process,elapsed_seconds=time.monotonic()-started,final_resource=resource.observation(OUT,OUT));save(OUT/"report.json",result)
 print(json.dumps(dict(status=result["status"],elapsed_seconds=result["elapsed_seconds"],complete_reference=result["complete_reference"])),flush=True)
if __name__=="__main__":main()
