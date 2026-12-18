#!/usr/bin/env python3
"""Complete read-only paired cold admission under the original resource supervisor."""
import hashlib,importlib.util,json,sys,time,traceback
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-current3168-complete-admission-v1/repository")
OUT=Path("/tmp/HeptaTorch-current3168-complete-admission-v1/cold")
ARGV=json.loads("[\"/usr/bin/python3\",\"-I\",\"-S\",\"-B\",\"/tmp/HeptaTorch-current3168-complete-admission-v1/repository/tests/current3168_native_v1/observe_build.py\",\"--binary\",\"/tmp/HeptaTorch-f64-training-union3168-paired-H-v1/paired-cold/build/native-first/heptatorch\",\"--build-report\",\"/tmp/HeptaTorch-f64-training-union3168-paired-H-v1/paired-cold/build/native-first/build.json\",\"--parent-source\",\"/tmp/HeptaTorch-f64-training-union3167-paired-H-v1/paired-cold/build/composed/aggregate.hepta\",\"--parameter-nan-source\",\"/tmp/HeptaTorch-current-f64-sgd-parameter-nan-source-v1/paired-cold/build/composed/aggregate.hepta\",\"--parent3152\",\"/tmp/HeptaTorch-current-f64-sgd-empty3152-paired-H-v1/paired-cold/build/composed/aggregate.hepta\",\"--strided-source\",\"/tmp/HeptaTorch-current-f64-sgd-strided3151-paired-H-v1/paired-cold/build/composed/aggregate.hepta\",\"--binary-source\",\"/tmp/HeptaTorch-f64-binary-ad3161-paired-H-v1/paired-cold/build/composed/aggregate.hepta\",\"--parent3150\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/paired-build/composed/aggregate.hepta\",\"--parent3147\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/parent3147/aggregate.hepta\",\"--parent3146\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/parent3146/aggregate.hepta\",\"--parent3143\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/parent3143/aggregate.hepta\",\"--parent3131\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/parent3131/aggregate.hepta\",\"--parent3125\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/ancestors/3125.hepta\",\"--chain-parent\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/ancestors/3118.hepta\",\"--saved-donor\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/ancestors/3061.hepta\",\"--seed-parent\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/ancestors/2812.hepta\",\"--base3112\",\"/tmp/HeptaTorch-current-f64-retained3150-checkout-H-v1/checkout/ancestors/3112.hepta\",\"--aggregate\",\"/tmp/HeptaTorch-f64-training-union3168-paired-H-v1/paired-cold/build/composed/aggregate.hepta\",\"--paired-report\",\"/tmp/HeptaTorch-f64-training-union3168-paired-H-v1/paired-cold/build/report.json\",\"--build-repository\",\"/tmp/HeptaTorch-f64-training-union3168-paired-H-v1/repository\",\"--output\",\"/tmp/HeptaTorch-current3168-complete-admission-v1/cold/readback\"]")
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
 limits=dict(schema="heptatorch.current3168.complete-native.cold-readback-resource.v1",startup_disk_bytes=3<<30,disk_reserve_bytes=2<<30,startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=1536<<20,stop_before_group_bytes=1408<<20,sample_interval_seconds=2,timeout_seconds=1800)
 initial=resource.observation(OUT,OUT);save(OUT/"plan.json",dict(argv=ARGV,limits=limits,initial=initial))
 result=dict(schema="heptatorch.current3168.complete-native.actual-cold-readback.v1",status="RUNNING",native_executed=False,Torch_executed=False);process=None
 try:
  need(resource.violation(initial,limits,startup=True) is None,"original full native-sized startup preserved for complete cold-only read")
  process=resource.execute(ARGV,OUT/"process",1800,OUT,OUT,limits)
  need(process.get("exit_code")==0 and process.get("stdout_EOF") is True and process.get("stderr_EOF") is True and not process.get("timed_out") and not process.get("resource_violation") and not process.get("forced_cleanup") and not process.get("cleanup_errors") and not process.get("running_descendants_after_cleanup") and not process.get("execution_error"),"whole original cold-read process")
  need((OUT/"process/runner.stderr").read_bytes()==b"","whole empty cold-read stderr")
  raw=(OUT/"readback/execution-lock.json").read_bytes();lock=json.loads(raw)
  need(lock["status"]=="FROZEN_ACTUAL_COMPLETE_PAIRED_COLD_PROFILE" and lock["observed_by_complete_reader"] and lock["all_original_paired_products_read"] and lock["inputs_unchanged"],"full complete physical paired admission")
  result.update(status="PASS_COMPLETE_PHYSICAL_PAIRED_COLD_ONLY",execution_lock=dict(path=str(OUT/"readback/execution-lock.json"),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),profile=lock)
 except BaseException:
  result.update(status="FAIL_COMPLETE_COLD_READBACK_RETAINED",traceback=traceback.format_exc());raise
 finally:
  result.update(process=process,elapsed_seconds=time.monotonic()-started,final_resource=resource.observation(OUT,OUT));save(OUT/"report.json",result)
 print(json.dumps(dict(status=result["status"],elapsed_seconds=result["elapsed_seconds"],execution_lock=result["execution_lock"])),flush=True)
if __name__=="__main__":main()
