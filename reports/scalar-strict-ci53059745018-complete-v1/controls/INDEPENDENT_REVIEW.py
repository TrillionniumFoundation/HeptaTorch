#!/usr/bin/env python3
"""Independent whole-byte review using unmodified pure audit functions, never its cgroup-gated main."""
import argparse,ast,copy,hashlib,json,os,signal,stat,sys,time,traceback,types
from pathlib import Path
HEAD="997b01f442ffc7dcd10a81d1599821747114a9c0"
PREFIX="tools/current_runtime/scalar_result_contract_v1/"
AUDIT_PIN=dict(bytes=57856,sha256="26137f11704b62aa675550cb8ac34f3bd842cd7cc7cc578df1a53b05ff8160f9")
CURRENT_ROOT="/home/runner/work/_temp/heptatorch-scalar-artifact-audit-53059745018-1/"
CHECKOUT="/home/runner/work/HeptaTorch/HeptaTorch/"
def need(ok,message):
 if not ok:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git(raw):return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def parse(raw):
 def unique(rows):
  value={}
  for key,item in rows:need(key not in value,"duplicate JSON key");value[key]=item
  return value
 return json.loads(raw,object_pairs_hook=unique)
def read(path,expected=None):
 need(not any(p.is_symlink()for p in(path,*path.parents)),"ordinary fixed input")
 a=path.stat();raw=path.read_bytes();b=path.stat()
 stamp=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and stamp(a)==stamp(b)and len(raw)==a.st_size,"whole stable input")
 if expected:
  need(pin(raw)=={k:expected[k]for k in("bytes","sha256")},"whole fixed input pin "+str(path))
  if "git_blob_sha"in expected:need(git(raw)==expected["git_blob_sha"],"whole fixed Git identity")
 return raw
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
 with path.open("xb")as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 need(read(path)==raw,"whole retained report");return pin(raw)
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in("archive-root","git-root","input-bindings","extraction-report","output"):ap.add_argument("--"+name,type=Path,required=True)
 a=ap.parse_args();need(not a.output.exists(),"fresh independent audit output");a.output.mkdir(parents=True)
 need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,"isolated unchanged pure verification")
 started=time.monotonic();report=dict(schema="heptatorch.scalar-strict.independent-pure-component-review.v1",status="RUNNING")
 source_rows=parse(read(a.input_bindings));need(source_rows["head"]==HEAD and source_rows["files_count"]==53,"fixed separate Git input population")
 before={}
 for row in source_rows["files"]:before[row["path"]]=read(a.git_root/row["path"],row)
 need(sum(len(b)for b in before.values())==source_rows["total_bytes"]==1009388,"all complete separate Git bytes")
 extraction=parse(read(a.extraction_report));need(extraction["status"]=="PASS_ALL1452_COMPLETE_SHA_GIT_CRC_EOF"and extraction["members"]==1452 and extraction["decoded_bytes"]==662667853,"whole independent artifact recovery")
 audit_path=a.git_root/PREFIX/"readback-artifact-audit-v1/AUDIT_COMPLETE_READBACK_ARTIFACT.py"
 code=read(audit_path,AUDIT_PIN)
 need(code==read(a.archive_root/"formal-audit/source/AUDIT_COMPLETE_READBACK_ARTIFACT.py",AUDIT_PIN),"whole executed fixed source equals independent Git body")
 blocked=[]
 def deny(event,args):
  if event in("subprocess.Popen","os.system","os.fork","os.forkpty")or event.startswith(("os.exec","os.spawn","socket.connect","socket.bind")):
   blocked.append(event);raise RuntimeError("pure evidence audit refuses process and network execution")
 sys.addaudithook(deny)
 module=types.ModuleType("_complete_unmodified_scalar_artifact_audit");module.__file__=str(audit_path)
 exec(compile(code,str(audit_path),"exec",dont_inherit=True,optimize=0),module.__dict__)
 need(module.MEMORY==4294967296 and module.INNER==1500 and module.OUTER==1800,"unaltered original constants")
 def timeout(*_):raise TimeoutError("original1500 pure evidence component time ceiling")
 signal.signal(signal.SIGALRM,timeout);signal.alarm(1500)
 if os.getpriority(os.PRIO_PROCESS,0)<19:os.nice(19-os.getpriority(os.PRIO_PROCESS,0))
 error=None;result=None
 try:
  root=a.archive_root;formal=root/"formal-audit";hist=root/"custody/artifact/formal-readback"
  main_basis=a.git_root/PREFIX/"runtime-readback-ci-v1";live_basis=a.git_root/PREFIX/"live-family-reader-v1"
  out=a.output/"components";out.mkdir()
  args=types.SimpleNamespace(custody=root/"custody",basis=main_basis,reader_basis=live_basis)
  result=module.audit_complete(args,out)
  expected=parse(read(formal/"worker/REPORT.json"));observed=copy.deepcopy(result);old=copy.deepcopy(expected["result"])
  observed["complete_stdout_protocol_controls"].pop("complete_report");old["complete_stdout_protocol_controls"].pop("complete_report")
  need(observed==old,"whole original pure result retained except fresh traceback report identity")
  equal_reports=[]
  for name in("COMPLETE_SOURCE_RELATIONS.json","COMPLETE_ORIGINAL_RESOURCE_REVIEW.json","COMPLETE_PROOF_AND_POPULATION_REVIEW.json"):
   old_raw=read(formal/"worker"/name);new_raw=read(out/name);need(new_raw==old_raw,"byte-identical complete independent report "+name)
   equal_reports.append(dict(name=name,**pin(new_raw),whole_bytes_equal=True))
  original=parse(read(formal/"worker/COMPLETE_STDOUT_PROTOCOL_CONTROLS.json"))
  current=parse(read(out/"COMPLETE_STDOUT_PROTOCOL_CONTROLS.json"))
  need(set(original)==set(current)and len(original["cases"])==len(current["cases"])==30,"full original30 control reports")
  for key in original:
   if key!="cases":need(original[key]==current[key],"all original stdout protocol metadata")
  compared=[]
  for old_case,new_case in zip(original["cases"],current["cases"]):
   need(set(old_case)==set(new_case),"same full actual control fields")
   for key in old_case:
    if key not in("actual_error","complete_traceback"):need(old_case[key]==new_case[key],"whole refusal proof except local diagnostic paths "+key)
   old_prefix=CURRENT_ROOT+"formal-audit/worker/stdout-protocol-fixture"
   new_prefix=str(out/"stdout-protocol-fixture")
   need(old_case["actual_error"].replace(old_prefix,"<FIXTURE>")==new_case["actual_error"].replace(new_prefix,"<FIXTURE>"),"same complete actual refusal with explicit fixture-prefix normalization")
   for case in(old_case,new_case):
    need(case["complete_traceback"]and case["complete_traceback"].endswith(case["actual_error_type"]+": "+case["actual_error"]+"\n"),"complete preserved error traceback")
   compared.append(dict(name=old_case["name"],whole_structured_input_and_refusal_equal=True,original_traceback=pin(old_case["complete_traceback"].encode()),new_traceback=pin(new_case["complete_traceback"].encode()),traceback_byte_equality_claimed=False))
  source_relations=[]
  previous_after=None
  for filename in("COMPLETE_PROOF_LIMIT_SCOPE_INVERSE.json","COMPLETE_STDOUT_PROTOCOL_INVERSE.json","COMPLETE_DOWNLOADER_INVERSE.json"):
   doc=parse(read(formal/"source"/filename))
   first,last=("original","derived")if filename=="COMPLETE_DOWNLOADER_INVERSE.json"else("before","after")
   oldrow,newrow=doc[first],doc[last];oldtext=oldrow["whole_utf8"];newtext=newrow["whole_utf8"]
   for row,text_ in((oldrow,oldtext),(newrow,newtext)):
    declared=row.get("pin",row);b=text_.encode()
    need(pin(b)=={k:declared[k]for k in("bytes","sha256")}and git(b)==declared["git_blob_sha"],"whole relation body identities")
   forward=oldtext
   for edit in doc["edits"]:
    oldpart,newpart=edit["before"],edit.get("after",edit.get("replacement"))
    need(forward.count(oldpart)==edit.get("count",1),"complete declared edit population")
    forward=forward.replace(oldpart,newpart)
   need(forward==newtext,"whole source forward relation")
   inverse=newtext
   for edit in reversed(doc["edits"]):
    oldpart,newpart=edit["before"],edit.get("after",edit.get("replacement"))
    need(inverse.count(newpart)==edit.get("count",1),"whole source inverse edit population")
    inverse=inverse.replace(newpart,oldpart)
   need(inverse==oldtext,"whole source inverse")
   if filename=="COMPLETE_PROOF_LIMIT_SCOPE_INVERSE.json":previous_after=newtext
   if filename=="COMPLETE_STDOUT_PROTOCOL_INVERSE.json":need(previous_after==oldtext and newtext.encode()==code,"both source corrections compose to the complete actual audited code")
   if filename=="COMPLETE_DOWNLOADER_INVERSE.json":need(newtext.encode()==read(formal/"source/DOWNLOAD_FIXED_READBACK.py"),"actual full downloader body")
   source_relations.append(dict(name=filename,before=pin(oldtext.encode()),after=pin(newtext.encode()),edits=len(doc["edits"]),whole_forward_and_inverse_equal=True))
  current_stage=parse(read(formal/"REPORT.json"));terminal=parse(read(formal/"CHILD.json"));request=parse(read(formal/"REQUEST.json"));worker_request=parse(read(formal/"worker/REQUEST.json"))
  need(current_stage["status"]=="PASS_FIXED_COMPLETE_READBACK_ARTIFACT_AUDIT_ONLY"and current_stage["error"]is None and current_stage["current_audit_run"]==53059745018 and current_stage["current_audit_head"]==HEAD,"actual current formal audit identity")
  need(current_stage["complete_worker"]==expected and expected["status"]=="PASS_COMPLETE_READBACK_ARTIFACT_CUSTODY_AND_RESOURCE_REVIEW_ONLY"and expected["error"]is None,"complete actual original audit worker")
  resource_body=read(formal/"resource.py")
  need(resource_body==read(hist/"resource.py")and read(formal/"WHOLE_RESOURCE_INVERSE.json")==read(hist/"WHOLE_RESOURCE_INVERSE.json"),"same full original resource and EOF controller relation")
  R=module.module(formal/"resource.py","_bound_actual_strict_resource",pin(resource_body))
  observed_limits=parse(read(formal/"OBSERVED_LIMITS.json"));need(observed_limits==current_stage["observed_limits"],"complete actual observed limits")
  resources=module.resource_facts(observed_limits,current_stage["memory_events_after"],R,"heptatorch-current110-scalar-runtime-readback-53059745018-1")
  need(resources["memory_events_before"]==resources["memory_events_after"],"no actual memory event increase")
  parent=resources["stage_pid"];cg=resources["cgroup"]
  need(terminal==current_stage["worker_process"]and terminal["exit_code"]==0 and terminal["child_cgroups"]==[]and{int(p)for p in terminal["cgroup_members_after_child_exit"].split()}=={parent},"actual current process termination")
  for key in("child_reaped","stdout_EOF","stderr_EOF","all_child_processes_terminated"):need(terminal[key]is True,"actual current complete terminal "+key)
  for stream in("stdout","stderr"):
   row=terminal[stream];need(row["path"]==CURRENT_ROOT+"formal-audit/child."+stream,"exact original stream role")
   body=read(formal/("child."+stream),row)
   need(len(row["version"])==7 and stat.S_ISREG(row["version"][2])and row["version"][3]==1 and row["version"][4]==len(body),"whole historical physical stream tuple")
   if stream=="stdout":need(parse(body)==expected,"complete actual worker stdout equals full saved report")
   else:need(body==b"","actual empty worker stderr")
  need(request["new_head"]==HEAD and request["new_run_id"]==53059745018 and request["new_run_attempt"]==1 and request["actual_parent_pid"]==parent,"current exact request")
  need(terminal["argv"]==request["argv"]and terminal["environment"]==dict(LC_ALL="C",PATH="/usr/bin:/bin",PYTHONDONTWRITEBYTECODE="1")and terminal["cwd"]==CHECKOUT.rstrip("/"),"current entire worker request argv environment cwd")
  argv=request["argv"];boot=CHECKOUT+PREFIX+"runtime-readback-ci-v1/NO_NATIVE_PROCESS_BOOTSTRAP.py"
  need(argv[:11]==["/usr/bin/python3","-I","-S","-B",boot,"--script",CURRENT_ROOT+"formal-audit/source/AUDIT_COMPLETE_READBACK_ARTIFACT.py","--bytes","57856","--sha256",AUDIT_PIN["sha256"]],"exact original no-native bootstrap and complete code")
  need(argv[11:]==["--","--custody",CURRENT_ROOT+"custody","--basis",CHECKOUT+PREFIX+"runtime-readback-ci-v1","--reader-basis",CHECKOUT+PREFIX+"live-family-reader-v1","--output",CURRENT_ROOT+"formal-audit/worker","--parent-pid",str(parent),"--cgroup",cg],"all complete original worker arguments")
  need(request["no_native_process_bootstrap"]==pin(read(main_basis/"NO_NATIVE_PROCESS_BOOTSTRAP.py")),"whole fixed process denial bootstrap")
  need(worker_request["pid"]==terminal["pid"]and worker_request["parent_pid"]==parent and worker_request["cgroup"]==cg and worker_request["source"]==AUDIT_PIN,"current actual worker PID parent cgroup source")
  for value in(expected,worker_request):
   need(value["inner_seconds"]==1500 and value["outer_seconds"]==1800 and value["aggregate_memory_max_bytes"]==4294967296 and value["nice"]==19,"all current actual original budgets")
  need(request["child_seconds"]==1500 and request["outer_seconds"]==1800 and request["aggregate_memory_max_bytes"]==4294967296 and request["nice"]==19,"actual complete requested budget")
  need(0<expected["elapsed_seconds"]<1500 and 0<current_stage["elapsed_seconds"]<1800 and 0<terminal["elapsed_seconds"]<1800,"actual original elapsed bounds")
  before_inputs=parse(read(formal/"BEFORE_INPUTS.json"));final_inputs=parse(read(formal/"FINAL_INPUTS.json"))
  need(final_inputs=={**before_inputs,"all_complete_sources_unchanged":True},"whole actual before/final source observations")
  groups=[("audit_sources","readback-artifact-audit-v1"),("original_sources","runtime-readback-ci-v1"),("original_live_sources","live-family-reader-v1")]
  observed_sources=0
  for key,folder in groups:
   for name,row in before_inputs[key].items():
    relative=PREFIX+folder+"/"+name
    need(row["path"]==CHECKOUT+relative and read(a.git_root/relative,row)==before[relative],"independent complete Git binding of every actual source")
    if key=="audit_sources":need(read(formal/"source"/name)==before[relative],"entire actual audit source snapshot")
    observed_sources+=1
  need(observed_sources==51,"all source10 main20 live21 actual source roles")
  for doc in(current_stage,expected):
   module.no_qualification(doc)
   need(doc["new_combined_image_admitted"]is False,"no fresh combined image admitted")
  for path,body in before.items():need(read(a.git_root/path)==body,"all independent Git inputs remain unchanged")
  need(not blocked,"pure component audit attempted no process or network execution")
  report.update(status="PASS_INDEPENDENT_COMPLETE_STRICT_ARTIFACT_AND_ORIGINAL_PURE_AUDIT",
   original_run=53059745018,attempt=1,head=HEAD,artifact_id=18373782175,artifact=extraction["archive"],
   complete_archive_members=1452,complete_archive_decoded_bytes=662667853,independent_git_inputs=53,independent_git_bytes=1009388,
   whole_current10_original20_live21_bound=True,unmodified_pure_component="audit_complete",unmodified_component_body=AUDIT_PIN,
   complete_original_result=result,whole_identical_component_reports=equal_reports,all30_stdout_structured_controls=compared,
   complete_source_forward_inverse_relations=source_relations,actual_current_CI_resources=resources,
   actual_current_CI_outer_seconds=current_stage["elapsed_seconds"],actual_current_CI_worker_seconds=expected["elapsed_seconds"],
   current_actual_pipe_EOF_reaping_and_cgroup_terminal_bound=True,all_original7_proof_streams_checked=True,
   all_original6_mutant_archives_and_complete_member_changes_checked=True,
   whole_stdout_control_tracebacks_retained=True,local_traceback_bytes_not_claimed_equal=True)
 except BaseException as exc:error=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
 finally:signal.alarm(0)
 report.update(error=error,elapsed_seconds=time.monotonic()-started,python=sys.version,controller=pin(Path(__file__).read_bytes()),
  complete_git_input_binding=pin(read(a.input_bindings)),complete_extraction_report=pin(read(a.extraction_report)),
  blocked_process_or_network_attempts=blocked,original_main_cgroup_gate_called=False,local_cgroup_admission_claimed=False,
  new_native_or_model_execution=False,original_native_success_scope_not_expanded=True,runtime_qualified=False,
  whole_frontend_qualified=False,new_combined_image_admitted=False,full_SOURCE_admission=False,Core_gate_grant_issued=False,
  full_PyTorch_rewrite_complete=False)
 if error:report["status"]="FAIL_INDEPENDENT_STRICT_ARTIFACT_REVIEW"
 output=save(a.output/"REPORT.json",report)
 print(json.dumps(dict(status=report["status"],report=output,elapsed_seconds=report["elapsed_seconds"],error=error),sort_keys=True),flush=True)
 return int(error is not None)
if __name__=="__main__":raise SystemExit(main())
