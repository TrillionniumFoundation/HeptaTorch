#!/usr/bin/env python3
"""Original exact-PID resource supervision around each complete32 phase."""
import argparse,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def need(v,m):
 if not v:raise ValueError(m)
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def save(path,value):
 with path.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2)+"\n")
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--mode",choices=("native","pure"),required=True);p.add_argument("--output",type=Path,required=True);a,rest=p.parse_known_args()
 a.output=a.output.resolve();a.output.mkdir(parents=True,exist_ok=False)
 report=dict(status="FAIL_PRESERVED_RESOURCE_STAGE",mode=a.mode)
 try:
  path=ROOT/"tools/ci/common2699_original_groups_v1/resource.py"
  need(hashlib.sha256(path.read_bytes()).hexdigest()=="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3","whole unchanged original resource wrapper")
  resource=load(path,"sgd32_original_complete_resource")
  GIB=1<<30
  limits=dict(schema="heptatorch.current3147.original32.resource.v1",startup_disk_bytes=8*GIB,disk_reserve_bytes=2*GIB,startup_memory_bytes=3*GIB,memory_reserve_bytes=2*GIB,group_output_cap_bytes=4*GIB,stop_before_group_bytes=7*GIB//2,sample_interval_seconds=2,timeout_seconds=3600,original_native_child_timeout_seconds=1200,all_original_numeric_Owner_and_resource_predicates_preserved=True)
  initial=resource.observation(a.output,a.output);save(a.output/"resource-intent.json",dict(profile=limits,initial=initial))
  need(resource.violation(initial,limits,startup=True) is None,"original complete gate startup reserve")
  argv=[sys.executable,"-I","-S","-B",str(HERE/"run.py"),"--mode",a.mode,"--output",str(a.output/"execution"),*rest]
  save(a.output/"request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=3600))
  result=resource.execute(argv,a.output/"control",3600,ROOT,a.output,limits)
  need(result["started"] and result["stdout_EOF"] and result["stderr_EOF"] and result["stderr_bytes"]==0 and not result["forced_cleanup"] and not any(result.get(k) for k in ("error","execution_error","timed_out","resource_violation","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"whole original process and resource terminal")
  q=json.loads((a.output/"execution/report.json").read_text());resources=json.loads((a.output/"control/resource-report.json").read_text())
  need(resources["final_resource_violation"] is None and resources["actual_process_resource_violation"] is None,"full continuing resource profile")
  want="PASS_ACTUAL_CURRENT3147_ALL32_NATIVE" if a.mode=="native" else "PASS_CURRENT3147_ALL32_COMPLETE_RAW_REPLAY"
  need(result["exit_code"]==0 and q["status"]==want,"complete phase must actually pass")
  report.update(status="PASS_COMPLETE_ORIGINAL32_RESOURCE_STAGE",process=result,report=q,resources=resources)
 except BaseException:report["error"]=traceback.format_exc()
 save(a.output/"report.json",report)
 print(json.dumps({k:report.get(k) for k in ("status","mode","error")}),flush=True)
 return int(report["status"]!="PASS_COMPLETE_ORIGINAL32_RESOURCE_STAGE")
if __name__=="__main__":raise SystemExit(main())
