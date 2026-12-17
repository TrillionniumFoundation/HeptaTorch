"""Run six whole frozen reference producers in independent supervised workers."""
import argparse,concurrent.futures,importlib.util,json,os,subprocess,sys,time,traceback
from pathlib import Path
path=Path(__file__).with_name("support.py")
spec=importlib.util.spec_from_file_location("half_cohort_controller_support",path)
S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);p.add_argument("--stage-sha256",required=True)
 a=p.parse_args();out=a.output.absolute();S.space(out.parent)
 S.need(not out.exists()and not out.is_relative_to(S.PREFIX)and not S.PREFIX.is_relative_to(out),"fresh independent cohort output")
 S.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated controller")
 out.mkdir();source_before=S.source_census();stage=json.loads(S.read(S.TOP/"source-stage.json",a.stage_sha256))
 authority=json.load(sys.stdin);S.dump(out/"source-preparation-authority.json",authority)
 status=authority["status"];streams=authority["streams"]
 S.need(status["state"]=="succeeded"and status["exit_code"]==0 and status["output_complete"]and status["output_durable"],"actual complete source preparation")
 S.need(streams["stdout"]["eof"]and streams["stderr"]["eof"]and streams["stderr"]["size"]==0,"complete source-preparation streams")
 result=json.loads(streams["stdout"]["text"])
 S.need(result["source_stage"]["sha256"]==a.stage_sha256 and result["total_reference_observations"]==4066,"exact actual prepared source identity")
 records={}
 def work(family):
  argv=[sys.executable,"-I","-S","-B",str(Path(__file__).with_name("collect.py")),"--family",family,"--output",str(out/family),"--stage-sha256",a.stage_sha256]
  S.space(out);start=time.monotonic();proc=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  stdout,stderr=proc.communicate()
  with(out/(family+".stdout")).open("xb")as f:f.write(stdout)
  with(out/(family+".stderr")).open("xb")as f:f.write(stderr)
  receipt=dict(argv=argv,pid=proc.pid,exit_code=proc.returncode,elapsed_seconds=time.monotonic()-start,
   stdout_EOF=True,stderr_EOF=True,stdout=S.pin(out/(family+".stdout")),stderr=S.pin(out/(family+".stderr")))
  S.dump(out/(family+"-process.json"),receipt)
  S.need(proc.returncode==0 and not stderr,"actual complete cohort worker "+family)
  report=json.loads(S.read(out/family/"report.json"))
  S.need(report["status"]=="PASS_COMPLETE_ORIGINAL_REFERENCE_MEMBER"and not report["failures"],"original complete reference member "+family)
  S.need(report["reference"]["cases"]==S.COUNTS[family]and report["complete_private_before_after_equal"],"whole denominator and private custody")
  S.need(report["lease_before"]==report["lease_after"]and report["lease_before"]["mode"]=="LOCK_SH","complete same-inode reader lease")
  return dict(family=family,cases=S.COUNTS[family],reference=report["reference"],report=S.pin(out/family/"report.json"),process=receipt)
 failures=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:
  futures={pool.submit(work,family):family for family in S.COUNTS}
  for future in concurrent.futures.as_completed(futures):
   family=futures[future]
   try:records[family]=future.result();print(json.dumps(dict(family=family,status="PASS_COMPLETE_MEMBER",cases=S.COUNTS[family])),flush=True)
   except BaseException as error:failures.append(dict(family=family,type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
 source_after=S.source_census();S.need(source_after==source_before,"all cohort sources unchanged")
 report=dict(schema="heptatorch.half-shared-reference.complete-cohort.v1",
 status="PASS_COMPLETE_ORIGINAL_SHARED_REFERENCE_COHORT"if not failures and set(records)==set(S.COUNTS)else"FAIL",
 producer_root=str(S.ROOT),stage_sha256=a.stage_sha256,source_before=source_before,source_after=source_after,
 expected_cases=S.COUNTS,total_reference_observations=4066,members=records,failures=failures,
 original300_second_collection_budgets_unchanged=True,original_complete_reference_readers_retained=True,
 same_actual776_required_for_half_neg_and_wide_neg_and_typed_relu=True,
 same_actual312_371_1006_1196_required_for_originalHalf47=True,
 same_actual1006_and1196_required_for_Half_mul_addsub=True,
 same_actual405_reserved_for_originalF6448=True,
 reference_prefix=str(S.PREFIX),lock_path=str(S.PREFIX/"strict-oracle.lock"),lock_device=2067,lock_inode=37374457,
 worker_parallelism=3,outputs_outside_prefix=True,native_executed=False,host_expected_values_computed=False,
 original35_native_groups_added=0,original35_native_cases_added=0,full_PyTorch_rewrite_qualified=False)
 S.dump(out/"cohort.json",report)
 print(json.dumps(dict(status=report["status"],members=len(records),total_reference_observations=sum(x["cases"]for x in records.values()),failures=failures)),flush=True)
 return 0 if report["status"]=="PASS_COMPLETE_ORIGINAL_SHARED_REFERENCE_COHORT"else 1
if __name__=="__main__":raise SystemExit(main())
