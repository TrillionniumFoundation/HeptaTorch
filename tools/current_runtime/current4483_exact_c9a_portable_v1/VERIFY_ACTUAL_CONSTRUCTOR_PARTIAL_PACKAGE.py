"""Read a complete113 package left by a timed-out constructor; never promotes its execution."""
import importlib.util,json,os,resource,signal,sys,time,traceback,types
from pathlib import Path
BASE=Path("/workspace/library-files/heptatorch-execution-cp175")
ROOT=BASE/"source/portable9d-c9a-v1"
PKG=ROOT/"constructor-component-v1/complete113/package"
OUT=ROOT/"constructor-partial-independent-read-v1"
PROFILE={"bytes":41693,"sha256":"c52e52197e7bc74a7fb495ddb79776b0b015f5a18bbc4438b27ce5b09d6ac1ad"}
ENTRY={"bytes":11421,"sha256":"b9448743b2b750061fbe0ae8eeb6072be6462ca0e5c5ea4fb5cb132b397a4697"}
AP={"bytes":16938,"sha256":"23975c98220a25fc289cd12168b52cf9cab960e02869cffc04b13496645a41e2"}
TP={"bytes":399,"sha256":"c468f9131f39d6f160223c4b78a374076d75eb37c210bf3c60bf0ca56e6cba8b"}
def main():
 import hashlib
 started=time.monotonic();cpu=time.process_time()
 resource.setrlimit(resource.RLIMIT_CPU,(120,120));resource.setrlimit(resource.RLIMIT_AS,(2<<30,2<<30))
 signal.signal(signal.SIGALRM,lambda *_: (_ for _ in ()).throw(TimeoutError("180 second read bound")));signal.alarm(180)
 os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
 p=ROOT/"PORTABLE_9D_TO_C9A_V3.py";b=p.read_bytes();assert len(b)==AP["bytes"] and hashlib.sha256(b).hexdigest()==AP["sha256"]
 s=importlib.util.spec_from_file_location("read_helpers",p);M=importlib.util.module_from_spec(s);s.loader.exec_module(M)
 OUT.mkdir(parents=True,exist_ok=False)
 result={"status":"FAIL","native_executed":False,"full_SOURCE_admission":None,
         "complete_original_constructor_execution_passed":False,
         "complete_portable_chain_qualified":False,"runtime_qualified":False,
         "aggregate_cgroup_qualification":None}
 try:
  M.put(OUT/"PROGRAM.py",Path(__file__).read_bytes())
  M.read(p,AP)
  term=json.loads(M.read(ROOT/"constructor-component-v1/construct-process/TERMINAL.json",TP))
  M.need(term["returncode"]==-9 and term["timeout"]is True and term["stdout_EOF"]is True and
         term["stderr_EOF"]is True and term["CPU_seconds"]==10.487826,"exact failed constructor retained")
  profile_raw=M.read(PKG/"PROFILE.json",PROFILE);profile=json.loads(profile_raw)
  ref_raw=M.read(BASE/"ci-pure-frozen-v1/REFERENCE_C9A_PROFILE.json",M.FIXED["REFERENCE_C9A_PROFILE.json"])
  reference=json.loads(ref_raw)
  M.need(M.enc(M.profile_without_two(profile))==M.enc(M.profile_without_two(reference)),
         "entire type-sensitive profile except two fields")
  gen_path=ROOT/"actual-v2-python313/controls/ACTUAL_TRANSFORM.py";gen=M.read(gen_path)
  pr=json.loads(M.read(ROOT/"actual-v2-python313/transformed/REPORT.json",
         {"bytes":39615,"sha256":"4e787a7712f322b299d20fac398c242cd08d49bbd2062f53df40f62cf1d8af51"}))
  M.need(profile["source_derivation"]["generator"]=={"sha":M.git(gen),**M.pin(gen)} and
         profile["source_derivation"]["complete_source_relation"]==pr["proof"],
         "two mutable provenance fields are exact actual transform roles")
  entry_path=ROOT/"constructor-component-v1/complete113/controls/ENTRY.py";entry_raw=M.read(entry_path,ENTRY)
  template=M.read(BASE/"ci-pure-frozen-v1/CONSTRUCT_TEMPLATE.py",M.FIXED["CONSTRUCT_TEMPLATE.py"])
  inputs,_,_=M.extract(template);original=inputs["original_entry"]["raw"].encode()
  old=inputs["profile_line_before"].encode();new=("EXPECTED_PROFILE = "+json.dumps(PROFILE,separators=(",",":"))).encode()
  M.need(original.count(old)==1 and original.replace(old,new,1)==entry_raw and
         entry_raw.replace(new,old,1)==original,"entire original entry sole exact profile literal binding")
  E=types.ModuleType("_independent_exact_generated_entry");E.__file__=str(entry_path)
  exec(compile(entry_raw,str(entry_path),"exec"),E.__dict__)
  c=E.load(PKG);source_check=E.check(c);E.recheck(c)
  M.need(len(c["data"])==113 and source_check["source"]["complete_core_bodies_matched"]==4483 and
         source_check["native_tools_executed"]is False,"actual original full64 source-only gate")
  rows=[]
  for name,w in sorted(M.rows(reference).items()):
   b=M.read(M.relative(PKG,name),w);rows.append({"name":name,**M.pin(b),"git_blob_sha":M.git(b)})
  M.need(M.rows(profile)==M.rows(reference) and len(rows)==112 and
         {p.relative_to(PKG).as_posix()for p in PKG.rglob("*")if p.is_file()}==set(M.rows(reference))|{"PROFILE.json"},
         "complete113 exact membership; all112 nonprofile bytes identical")
  for name,ob in list(M.READS.items()):M.read(Path(name),ob["pin"])
  result.update(status="PASS_INDEPENDENT_COMPLETE113_SOURCE_ONLY_ORIGINAL_CONSTRUCTOR_FAILED",
    candidate_package=str(PKG),candidate_profile={**PROFILE,"git_blob_sha":M.git(profile_raw)},
    runtime=M.C9A,original64_source_gate=source_check,
    full_original_entry_inverse=True,all112_nonprofile_files=rows,
    type_sensitive_whole_profile_except_exact_two_fields=True,
    permitted_fields=["source_derivation.generator","source_derivation.complete_source_relation"],
    input_constructor_terminal=term,all_physical_input_reads=M.READS)
 except BaseException as exc:
  result["exception"]={"type":type(exc).__name__,"message":str(exc),"traceback":traceback.format_exc()}
 finally:
  signal.alarm(0);result.update(elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,
   parent_budget={"CPU":120,"wall":180,"AS":2<<30,"nice":19},
   observed={"CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"AS":list(resource.getrlimit(resource.RLIMIT_AS)),
             "nice":os.getpriority(os.PRIO_PROCESS,0),"maxrss_KiB":resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})
  rp=M.put(OUT/"REPORT.json",M.enc(result));print(json.dumps({"status":result["status"],"report":rp,
     "profile":result.get("candidate_profile"),"exception":result.get("exception")},sort_keys=True),flush=True)
 return 0 if result["status"].startswith("PASS_INDEPENDENT_COMPLETE113_SOURCE_ONLY")else 1
if __name__=="__main__":raise SystemExit(main())
