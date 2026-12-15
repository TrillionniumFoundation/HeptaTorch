"""Collect one complete frozen reference under the existing read-only shared lease."""
import argparse,contextlib,fcntl,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
SUPPORT=Path(__file__).with_name("support.py")
spec=importlib.util.spec_from_file_location("half_cohort_readonly_support",SUPPORT)
S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument("--family",choices=tuple(S.COUNTS),required=True)
 parser.add_argument("--output",type=Path,required=True)
 parser.add_argument("--stage-sha256",required=True)
 a=parser.parse_args();out=a.output.absolute()
 S.need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated nonoptimized wrapper")
 S.need(not out.is_relative_to(S.PREFIX)and not S.PREFIX.is_relative_to(out),"output outside private prefix")
 S.space(out.parent);out.mkdir(exist_ok=False)
 stage_raw=S.read(S.TOP/"source-stage.json",a.stage_sha256);stage=json.loads(stage_raw)
 S.need(a.family in stage["cases"] and stage["cases"][a.family]["cases"]==S.COUNTS[a.family],"complete original cohort member")
 process_path=S.ROOT/"tests/current_runtime_process.py";S.read(process_path,S.SUPERVISOR)
 process=S.load(process_path,"half_cohort_original_supervisor_"+a.family)
 executions={};failures=[];before=None;manifest=None;locked=False
 report=dict(schema="heptatorch.half-shared-reference.actual-member.v1",status="RUNNING",family=a.family,
 required_cases=S.COUNTS[a.family],stage_sha256=a.stage_sha256,executions=executions,failures=failures,
 native_executed=False,host_expected_values_computed=False,original_reference_budget_seconds=300,
 original_reference_cases_and_full_reader_unchanged=True,original35_native_cases_added=0)
 def phase(label,argv,budget):
  directory=out/(label+"-execution");directory.mkdir()
  result=None
  try:
   with open(os.devnull,"w")as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):
    result=process.execute(argv,directory,budget,cwd=S.ROOT,mirror_stderr=False)
  finally:
   if(directory/"runner.json").is_file():executions[label]=json.loads(S.read(directory/"runner.json"))
  S.need(result==executions.get(label),"whole original supervisor report")
  for channel in("stdout","stderr"):
   raw=S.read(directory/("runner."+channel),result[channel+"_sha256"])
   S.need(len(raw)==result[channel+"_bytes"],"complete original phase stream")
  S.need(result["started"] and result["exit_code"]==0 and result["stdout_EOF"] and result["stderr_EOF"]
   and not result["forced_cleanup"] and not result.get("timed_out") and not result.get("error")
   and not result.get("execution_error") and not result["cleanup_errors"]
   and not result["running_descendants_after_cleanup"] and not result["terminated_process_groups"],"actual clean phase "+label)
  S.need(result["stderr_bytes"]==0,"empty phase stderr")
  print(json.dumps(dict(family=a.family,phase=label,status="PASS_ORIGINAL_PROCESS",stdout_bytes=result["stdout_bytes"])),flush=True)
  return result
 def custody(label):
  checker=S.ROOT/"tests/common2019_base270_v1/reference.py";S.read(checker,S.CHECKER)
  phase(label,[str(S.PYTHON),"-I","-B",str(checker),"--prefix",str(S.PREFIX),"--manifest",str(S.MANIFEST),"--output",str(out/(label+".json"))],1200)
  value=json.loads(S.read(out/(label+".json")))
  S.need(value["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"and value["wheel_members"]==12567
   and value["installation_files"]==17482 and value["complete_wheel_member_bytes_and_modes_verified"],"all original private custody")
  return value
 def metadata(s):return dict(device=s.st_dev,inode=s.st_ino,mode=s.st_mode,bytes=s.st_size,links=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
 lock=S.PREFIX/"strict-oracle.lock";fd=None;identity=None
 def lock_identity():
  x=lock.lstat();f=os.fstat(fd);p=S.PREFIX.lstat()
  S.need(stat.S_ISREG(x.st_mode)and x.st_nlink==1 and x.st_size==0 and not lock.is_symlink(),"existing ordinary lock")
  S.need(metadata(x)==metadata(f) and (x.st_dev,x.st_ino)==(2067,37374457),"same explicit original35 lock fd/inode")
  S.need(stat.S_ISDIR(p.st_mode)and not S.PREFIX.is_symlink()and(p.st_dev,p.st_ino)==(2067,37355623),"same explicit original35 prefix inode")
  return dict(lock_path=str(lock),lock=metadata(x),prefix_path=str(S.PREFIX),prefix=metadata(p),mode="LOCK_SH")
 try:
  report["source_before"]=S.source_census()
  fd=os.open(lock,os.O_RDONLY|os.O_NOFOLLOW);identity=lock_identity()
  fcntl.flock(fd,fcntl.LOCK_SH);locked=True
  S.need(lock_identity()==identity,"lock and prefix identities survive acquisition")
  report["lease_before"]=identity
  manifest=S.read(S.MANIFEST,S.MANIFEST_SHA);before=S.private_census()
  S.need(set(before)==set(json.loads(manifest))|{"strict-oracle.lock"},"exact entire private population")
  S.dump(out/"private-inventory-before.json",before)
  report["custody_before"]=custody("custody-before")
  ref=out/"reference"
  result=phase("reference",[str(S.PYTHON),"-B",str(S.ROOT/"tests"/a.family/"reference.py"),"--output",str(ref)],300)
  S.dump(out/"reference-execution/process.json",result)
  reader=S.load(S.ROOT/"tests"/a.family/"run.py","half_cohort_original_reader_"+a.family)
  inputs=reader.Inputs();observed=reader.read_reference(ref,out/"reference-execution",inputs)
  S.need(observed["report"]["cases"]==len(observed["report"]["rows"])==S.COUNTS[a.family],"whole original reference denominator")
  inputs.recheck()
  S.dump(out/"original-reader-inputs.json",inputs.records)
  report["reference"]=dict(path=str(ref),execution=str(out/"reference-execution"),cases=S.COUNTS[a.family],
   report_sha256=observed["report_sha256"],case_sha256=observed["report"]["case_sha256"],
   original_complete_argv_PID_source_mode_stream_and_blob_predicates_reexecuted=True)
  report["status"]="PASS_COMPLETE_ORIGINAL_REFERENCE_MEMBER"
 except BaseException as error:
  report["status"]="FAIL";failures.append(dict(stage="collection",type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
 finally:
  try:
   if before is not None:
    report["custody_after"]=custody("custody-after")
    after=S.private_census();S.dump(out/"private-inventory-after.json",after)
    S.need(after==before and S.read(S.MANIFEST)==manifest,"all17482 bytes/modes/physical identities and manifest unchanged")
    report["complete_private_before_after_equal"]=True
   report["source_after"]=S.source_census()
   S.need(report.get("source_before")==report["source_after"] and S.read(S.TOP/"source-stage.json")==stage_raw,"all frozen sources unchanged")
   if fd is not None:
    report["lease_after"]=lock_identity();S.need(report["lease_after"]==identity,"same lock and prefix throughout lease")
  except BaseException as error:
   report["status"]="FAIL";failures.append(dict(stage="final-custody",type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
  finally:
   if fd is not None:
    if locked:fcntl.flock(fd,fcntl.LOCK_UN)
    os.close(fd)
  S.dump(out/"report.json",report)
 print(json.dumps(dict(family=a.family,status=report["status"],cases=report.get("reference",{}).get("cases",0),failures=failures)),flush=True)
 return 0 if report["status"]=="PASS_COMPLETE_ORIGINAL_REFERENCE_MEMBER"and not failures else 1
if __name__=="__main__":raise SystemExit(main())
