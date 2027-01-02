#!/usr/bin/env python3
"""Read the complete actual CI failure roles without executing artifact programs."""
import ast,base64,hashlib,json,os,resource,signal,stat,time
from pathlib import Path
BASE=Path("/workspace/library-files/heptatorch-execution-cp175/source/disp8-ci53230079614-original-v1")
TREE=Path("/dev/shm/heptatorch-disp8-ci53230079614-recovery-v2/complete")
HEAD="49e83b6f03a6ef65d75eec2e6659429aaef14f45"
RUN=53230079614
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest(),"git_blob_sha":hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()}
def short(p):return {k:p[k]for k in("bytes","sha256")}
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,w=None):
 need(not any(x.is_symlink()for x in(p,*p.parents)),"ordinary path")
 before=p.stat();need(stat.S_ISREG(before.st_mode),"ordinary complete file")
 b=p.read_bytes();after=p.stat()
 keys=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
 need(tuple(getattr(before,k)for k in keys)==tuple(getattr(after,k)for k in keys),"physical entity unchanged")
 h=pin(b)
 if w:
  for k in h:
   if k in w:need(h[k]==w[k],"whole input "+k)
 return b
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only output")
 need(read(p)==b,"whole output inverse")
 return {"path":str(p),**pin(b)}
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
 resource.setrlimit(resource.RLIMIT_CORE,(0,0));os.nice(19-os.getpriority(os.PRIO_PROCESS,0));signal.alarm(90)
 start,cpu=time.monotonic(),time.process_time()
 out=BASE/"failure-core-v2";out.mkdir(exist_ok=False)
 censusraw=read(BASE/"COMPLETE_ARTIFACT_READBACK.v2.json",{"bytes":211250,"sha256":"e7b0291686322ab94ee3e14e1c6a4d6ea565644d4628fd8118e2f516df01f0b5"})
 census=json.loads(censusraw);rows={r["path"]:r for r in census["files"]}
 need(len(rows)==543 and census["decoded_bytes"]==203024993 and census["actual_workflow_status"]=="FAILURE","entire actual archive census")
 api={n:json.loads(read(BASE/n))for n in("ORIGINAL_RUN_FINAL.json","ORIGINAL_JOBS_FINAL.json","ORIGINAL_ARTIFACTS_FINAL.json")}
 run=api["ORIGINAL_RUN_FINAL.json"];jobs=api["ORIGINAL_JOBS_FINAL.json"];artifacts=api["ORIGINAL_ARTIFACTS_FINAL.json"]
 need(run["id"]==RUN and run["run_attempt"]==1 and run["head_sha"]==HEAD and run["status"]=="completed"and run["conclusion"]=="failure","exact official failed run")
 need(jobs["total_count"]==len(jobs["jobs"])==1,"complete one-job API")
 job=jobs["jobs"][0];need(job["id"]==164840859434 and job["run_id"]==RUN and job["run_attempt"]==1 and job["head_sha"]==HEAD and job["conclusion"]=="failure","exact official job")
 need(artifacts["total_count"]==len(artifacts["artifacts"])==1,"complete one artifact")
 artifact=artifacts["artifacts"][0]
 need(artifact["id"]==18437907880 and artifact["size_in_bytes"]==62974298 and artifact["digest"]=="sha256:4481072690e273c8922beecbd6e1ed928131df6729abfe6d5cc32701d97b5d64","whole original artifact identity")
 log=read(BASE/"ORIGINAL_JOB_LOG.txt",{"bytes":42034,"sha256":"0c596f753768eae217c468779fe14d6b7798a539c8146479142552a66ace452a"})
 logrows=[]
 for line in log.splitlines():
  marker=b"HEPTATORCH_DISP8_OBSERVED "
  if marker in line:
   rec=json.loads(line.split(marker,1)[1]);body=base64.b64decode(rec["complete_original_base64"],validate=True)
   need(base64.b64encode(body).decode()==rec["complete_original_base64"]and pin(body)==rec["content"],"complete canonical original log body")
   need(rec["head"]==HEAD and rec["run_id"]==str(RUN)and rec["attempt"]==1 and rec["name"]in rows,"same original log role")
   need(body==read(TREE/rec["name"],rows[rec["name"]]),"whole job log original terminal equals archive")
   logrows.append({"name":rec["name"],"content":pin(body),"status":rec["status"]})
 need(len(logrows)==4 and {x["name"]for x in logrows}=={s+"-process/TERMINAL.json"for s in("preflight","restore","source","prepare-bootstrap")},"all four complete original log terminals")
 captured={}
 def member(name):
  need(name in rows,"complete census role")
  b=read(TREE/name,rows[name])
  if name not in captured:captured[name]=put(out/"original"/name,b)
  return b
 workflow_root="/home/runner/work/_temp/heptatorch-disp8-e157-formal-v1-53230079614-1"
 repo="/home/runner/work/HeptaTorch/HeptaTorch"
 common=["--repo",repo,"--root",workflow_root,"--manifest-bytes","65463","--manifest-sha256","474114d9d2ea18897b0e5826f68ce8e02b617b47762df7aa4a7dcceb24c6399a","--head",HEAD]
 spec=(("preflight","CHECK_PREFLIGHT.py",60,90,536870912,"preflight/REPORT.json"),("restore","RESTORE_INPUTS.py",60,90,536870912,"restore/REPORT.json"),("source","CHECK_SOURCE.py",10,15,268435456,"source/SOURCE_CHECK_REPORT.json"),("prepare-bootstrap","PREPARE_STAGE.py",10,15,268435456,None),("log-transport","EMIT_RESULT_LOG.py",30,45,268435456,None))
 observations=[]
 for stage,controller,limit,wall,memory,report in spec:
  folder=stage+"-process"
  qb=member(folder+"/REQUEST.json");tb=member(folder+"/TERMINAL.json")
  q,t=json.loads(qb),json.loads(tb)
  expected=["/usr/bin/python3","-I","-S","-B",repo+"/tools/current_runtime/frame_disp8_e157_formal_ci_v1/"+controller,*common]
  if stage=="prepare-bootstrap":expected+=["--stage","bootstrap","--run-id",str(RUN),"--attempt","1"]
  if stage=="log-transport":expected+=["--run-id",str(RUN),"--attempt","1"]
  need(q["argv"]==expected and q["cpu_seconds"]==limit and q["wall_seconds"]==wall and q["RLIMIT_AS_bytes"]==memory and q["nice"]==19,"entire original process role and budget")
  need(t["request"]==short(pin(qb))and t["wait_returned"]is True and t["stdout_EOF"]is True and t["stderr_EOF"]is True and t["timed_out"]is False,"original request/wait/dual EOF")
  so=member(folder+"/stdout");se=member(folder+"/stderr")
  need(short(pin(so))==t["stdout"]and short(pin(se))==t["stderr"],"complete original streams")
  need(t["actual_resources_pass"]is True and t["total_child_CPU_seconds"]<=limit and t["elapsed_seconds"]<=wall,"actual process limits")
  if stage=="prepare-bootstrap":
   need(t["status"]=="FAIL"and t["exit_code"]==1 and not so and len(se)==1188 and pin(se)["sha256"]=="9b6dae907b520a0ed9645ae3e9c3a00ab2547423c8a1f7bdfa858e7c8ad91818","exact original first error")
  else:
   need(t["status"]=="PASS"and t["exit_code"]==0 and not se,"actual completed prior process")
  if report is not None:
   rb=member(report);sr=json.loads(so);need(sr["report"]==short(pin(rb)),"stdout whole report pin")
   need(json.loads(rb)["head"]==HEAD,"same original source commit")
  observations.append({"stage":stage,"request":pin(qb),"terminal":pin(tb),"stdout":pin(so),"stderr":pin(se),"actual_terminal":t})
 for name in("restore/bootstrap-audit/REPORT.json","restore/e157/REPORT.json","source/ENTRY.py","source/package/PROFILE.json","small-log/REPORT.json","restore-bootstrap.stdout","restore-e157.stdout"):member(name)
 need(not any(name.startswith(prefix+"/")for name in rows for prefix in("bootstrap/result","native","machine","paired","final")),"no fresh execution output after first preparation failure")
 skipped=[x for x in job["steps"]if x.get("conclusion")=="skipped"]
 need(len(skipped)>=7,"official later stages skipped")
 original_runner=read(BASE/"ORIGINAL_BOOTSTRAP_RUNNER.py",{"bytes":18473,"sha256":"7acf8ac50658b03db1f55365c9d9b6fe93caa042da83542523da5931533cf4b3"}).decode()
 names=("derived-source-v1/compiler/source.hepta","derived-source-v1/partition/frontend.hepta","derived-source-v1/partition/backend.hepta","derived-source-v1/REPORT.json","independent-proof-v1/REPORT.json","independent-proof-v1/COMPLETE_PROOF.json")
 base="/workspace/library-files/heptatorch-execution-cp175/source/frame-disp8-compiler-v1/"
 occurrences=[{"path":base+n,"actual_occurrences":original_runner.count(base+n)}for n in names]
 need([x["actual_occurrences"]for x in occurrences]==[1,1,1,2,2,2],"whole original source exact occurrence census")
 result={"schema":"heptatorch.disp853230079614.actual-failure-admission.v1","status":"PASS_COMPLETE_ACTUAL_FAILURE_CUSTODY_AND_FIRST_ERROR_BINDING","original_CI_status":"FAILURE","run_id":RUN,"job_id":job["id"],"attempt":1,"head":HEAD,"artifact":census["archive"],"whole_artifact_census":pin(censusraw),"official_run":pin(read(BASE/"ORIGINAL_RUN_FINAL.json")),"official_jobs":pin(read(BASE/"ORIGINAL_JOBS_FINAL.json")),"official_artifacts":pin(read(BASE/"ORIGINAL_ARTIFACTS_FINAL.json")),"whole_job_log":pin(log),"all_four_original_log_terminals_joined":logrows,"actual_processes":observations,"whole_original_runner":pin(original_runner.encode()),"all_six_path_occurrences":occurrences,"original_failure":"unique-count path rewrite rejects the first original report path with two occurrences","bootstrap17_started":False,"runtime65_started":False,"MACHINE64_started":False,"paired64_started":False,"CI_retried":False,"artifact_programs_executed_by_this_reader":False,"original_json_bytes_unmodified":True,"old_physical_identity_inherited":False,"original_first_recovery_report_body_missing":True,"current_recovery_report_body_complete":True,"full_archive_Git_transport":"pending separate complete carrier","captured_originals":captured,"limits":{"CPU":60,"wall":90,"AS":536870912,"nice":19},"CPU_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-start}
 need(result["CPU_seconds"]<=60 and result["wall_seconds"]<=90,"bounded custody read")
 rr=put(out/"REPORT.json",enc(result));signal.alarm(0)
 print(json.dumps({"status":result["status"],"report":pin(read(Path(rr["path"]))),"captured":len(captured)},sort_keys=True))
if __name__=="__main__":main()
