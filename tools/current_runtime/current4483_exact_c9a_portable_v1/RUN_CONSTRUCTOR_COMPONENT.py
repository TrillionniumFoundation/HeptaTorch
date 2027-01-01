"""One original constructor source component from a complete resource-refused transform."""
import importlib.util,json,os,resource,signal,subprocess,sys,time,traceback,zlib
from pathlib import Path
BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
R=BASE/"source/portable9d-c9a-v1"
A=R/"PORTABLE_9D_TO_C9A_V3.py"
AP={"bytes":16938,"sha256":"23975c98220a25fc289cd12168b52cf9cab960e02869cffc04b13496645a41e2"}
PRIOR=R/"actual-v2-python313"
FROZEN=BASE/"ci-pure-frozen-v1"
PACKAGE=BASE/"source/recovered9d0b/package"
OUT=R/"constructor-component-v1"
REPORT={"bytes":39615,"sha256":"4e787a7712f322b299d20fac398c242cd08d49bbd2062f53df40f62cf1d8af51"}
GENERATOR={"bytes":11832,"sha256":"3c92cf0ab32f18770bb3f677f150d83f932322cedc2b96289eeba173e002d079"}
TERMINAL={"bytes":402,"sha256":"4261720bb5cd0607f08b5d7c0d6d110091bd78fc5b222d1a9a9d16d3bbee5314"}
STDOUT={"bytes":1151,"sha256":"5599e3d81443199a17e219ab70eb07782c0e86e064b5a1e4fb734ea195fd177c"}
def main():
 start=time.monotonic();cpu=time.process_time()
 resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))
 signal.signal(signal.SIGALRM,lambda *_: (_ for _ in ()).throw(TimeoutError("180s component bound")));signal.alarm(180)
 os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
 import hashlib
 raw=A.read_bytes()
 assert {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}==AP
 s=importlib.util.spec_from_file_location("portable_fixed",A);M=importlib.util.module_from_spec(s);s.loader.exec_module(M)
 OUT.mkdir(parents=True,exist_ok=False);(OUT/"controls").mkdir()
 result={"schema":"heptatorch.portable-c9a-constructor-functional-component.v1","status":"FAIL",
         "input_transform_within_CPU_budget":False,"complete_portable_chain_qualified":False,
         "full_SOURCE_admission":None,"native_executed":False,"new_native_qualification":None}
 try:
  M.put(OUT/"controls"/Path(__file__).name,Path(__file__).read_bytes())
  M.read(A,AP);transformed=json.loads(M.read(PRIOR/"transformed/REPORT.json",REPORT))
  terminal=json.loads(M.read(PRIOR/"transform-process/TERMINAL.json",TERMINAL))
  stdout=json.loads(M.read(PRIOR/"transform-process/stdout",STDOUT))
  M.need(terminal["returncode"]==0 and terminal["timeout"]is False and terminal["stdout_EOF"]is True and
         terminal["stderr_EOF"]is True and terminal["CPU_seconds"]==10.236555 and
         terminal["CPU_seconds"]>10 and terminal["stdout"]==STDOUT and terminal["stderr"]["bytes"]==0,
         "exact prior functional success and resource failure, not requalified")
  M.need(M.ident(stdout["report"])==REPORT and transformed["status"]==stdout["status"]==
         "PASS_COMPLETE61_TOTAL_DEAD_SCALAR_SOURCE_REWRITE","whole actual prior report role")
  M.need(M.ident(transformed["source"])==M.C9A and len(transformed["units"])==64 and
         transformed["counts"]=={"changed_functions":85,"functions_examined":4428,"operations_examined":208569,"removed_operations":263},
         "fixed complete functional transformation")
  gen=M.read(PRIOR/"controls/ACTUAL_TRANSFORM.py",GENERATOR)
  M.need(M.read(PRIOR/"transformed/PROGRAM.py",GENERATOR)==gen,"actual producer control equal recorded copy")
  t=M.read(FROZEN/"CONSTRUCT_TEMPLATE.py",M.FIXED["CONSTRUCT_TEMPLATE.py"]);ci,_,_=M.extract(t)
  ci["root"]=str(OUT/"complete113");ci["parent_package"]=str(PACKAGE)
  ci["transformation_report"]={"path":str(PRIOR/"transformed/REPORT.json"),**REPORT}
  ci["proof"]=transformed["proof"];ci["runtime"]=transformed["source"]
  ci["units"]=[u for u in transformed["units"]if u["changed_functions"]]
  ci["generator"]={"sha":M.git(gen),**GENERATOR}
  M.need(ci["parent_profile"]==M.PARENT and len(ci["units"])==32,"unchanged parent and32 changed units")
  compressed=M.read(Path(ci["proof"]["compressed"]["path"]),ci["proof"]["compressed"])
  d=zlib.decompressobj();proof=d.decompress(compressed,ci["proof"]["decoded"]["bytes"]+1)
  M.need(d.eof and not d.unused_data and not d.unconsumed_tail and M.pin(proof)==ci["proof"]["decoded"],
         "whole prior proof complete EOF")
  program,relation=M.derive(t,ci,OUT/"controls/ACTUAL_CONSTRUCT.py",
       ("root","parent_package","transformation_report","proof","runtime","units","generator"))
  M.put(OUT/"COMPLETE_CONSTRUCTOR_INVERSE.json",M.enc(relation))
  proc=OUT/"construct-process";proc.mkdir()
  request={"argv":[sys.executable,program["path"]],"cwd":"/","original_control":program,
   "CPU_seconds":10,"wall_seconds":15,"AS_bytes":268435456,"purpose":"independent source component",
   "prior_transform_resource_failure_kept":True,"full_SOURCE_admission":None}
  M.put(proc/"REQUEST.json",M.enc(request));begin=time.monotonic();ub=resource.getrusage(resource.RUSAGE_CHILDREN)
  child=subprocess.Popen(request["argv"],cwd="/",stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  timed=False
  try:o,e=child.communicate(timeout=15)
  except subprocess.TimeoutExpired:
   timed=True;os.killpg(child.pid,signal.SIGKILL);o,e=child.communicate()
  ua=resource.getrusage(resource.RUSAGE_CHILDREN)
  term={"pid":child.pid,"returncode":child.returncode,"timeout":timed,"stdout_EOF":True,"stderr_EOF":True,
        "stdout":M.pin(o),"stderr":M.pin(e),"elapsed_seconds":time.monotonic()-begin,
        "CPU_seconds":ua.ru_utime-ub.ru_utime+ua.ru_stime-ub.ru_stime}
  M.put(proc/"stdout",o);M.put(proc/"stderr",e);M.put(proc/"TERMINAL.json",M.enc(term))
  M.need(not timed and child.returncode==0 and not e,"original constructor not completed; full original failure retained")
  osummary=json.loads(o);cr=json.loads(M.read(Path(osummary["report"]["path"]),osummary["report"]))
  M.need(osummary["status"]==cr["status"]=="PASS_COMPLETE113_PURE_SCALAR_COMPOSITION_ORIGINAL64",
         "actual constructor/source gate/report/terminal")
  pkg=OUT/"complete113/package";praw=M.read(pkg/"PROFILE.json",cr["candidate_profile"]);actual=json.loads(praw)
  ref=json.loads(M.read(FROZEN/"REFERENCE_C9A_PROFILE.json",M.FIXED["REFERENCE_C9A_PROFILE.json"]))
  M.need(M.enc(M.profile_without_two(actual))==M.enc(M.profile_without_two(ref)),
         "type-sensitive complete profile equal except two provenance fields")
  M.need(actual["source_derivation"]["generator"]==ci["generator"]and
         actual["source_derivation"]["complete_source_relation"]==ci["proof"],
         "actual two provenance roles")
  outrows=[]
  for name,w in sorted(M.rows(ref).items()):
   b=M.read(M.relative(pkg,name),w);outrows.append({"name":name,**M.pin(b),"git_blob_sha":M.git(b)})
  M.need({p.relative_to(pkg).as_posix()for p in pkg.rglob("*")if p.is_file()}==
         set(M.rows(ref))|{"PROFILE.json"},"all and only113 members")
  for path,ob in list(M.READS.items()):M.read(Path(path),ob["pin"])
  result.update(status="PASS_COMPLETE113_FUNCTIONAL_COMPONENT_RESOURCE_HOLD",
    candidate_package=str(pkg),candidate_profile={**M.pin(praw),"git_blob_sha":M.git(praw)},
    runtime=M.C9A,source_counts=actual["source_counts"],
    actual_constructor_process=term,constructor_observed_resource_bounds_met=term["CPU_seconds"]<=10 and term["elapsed_seconds"]<=15,
    actual_constructor_report=osummary["report"],actual_generator=ci["generator"],
    actual_input_transform_report=REPORT,actual_input_transform_terminal=terminal,
    all112_nonprofile_file_pins_identical=True,complete113_output_rows=outrows,
    allowed_profile_differences=["source_derivation.generator","source_derivation.complete_source_relation"],
    complete_type_sensitive_profile_comparison=True,
    all_original14_limits_unchanged=actual["original14_limits"]==ref["original14_limits"],
    physical_input_reads=M.READS)
 except BaseException as exc:
  result["exception"]={"type":type(exc).__name__,"message":str(exc),"traceback":traceback.format_exc()}
 finally:
  result.update(elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,
    parent_limits={"CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"AS":list(resource.getrlimit(resource.RLIMIT_AS)),
                   "wall_alarm_seconds":180,"nice":os.getpriority(os.PRIO_PROCESS,0)})
  signal.alarm(0);rp=M.put(OUT/"REPORT.json",M.enc(result))
  print(json.dumps({"status":result["status"],"report":rp,"candidate_profile":result.get("candidate_profile"),
                    "constructor_resources_met":result.get("constructor_observed_resource_bounds_met"),
                    "exception":result.get("exception")},sort_keys=True),flush=True)
 return 0 if result["status"]=="PASS_COMPLETE113_FUNCTIONAL_COMPONENT_RESOURCE_HOLD"else 1
if __name__=="__main__":raise SystemExit(main())
