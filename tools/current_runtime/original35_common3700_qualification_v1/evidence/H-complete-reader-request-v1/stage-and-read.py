import hashlib,json,os,stat,subprocess,sys,time,traceback,types
from pathlib import Path

def need(ok,message):
 if not ok:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def identity(s):return dict(device=s.st_dev,inode=s.st_ino,mode=stat.S_IMODE(s.st_mode),links=s.st_nlink,bytes=s.st_size,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
def read(path,want=None):
 need(path.is_absolute() and path.resolve(strict=True)==path,"canonical physical source path")
 a=path.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and stat.S_IMODE(a.st_mode)==0o644,"regular single-link 0644 complete source")
 raw=path.read_bytes();b=path.lstat()
 need(identity(a)==identity(b),"immutable complete physical source")
 if want is not None:need(pin(raw)["sha256"]==want["sha256"] and ("bytes" not in want or len(raw)==want["bytes"]),"whole declared source SHA and byte count")
 return raw,identity(b)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original Python isolation")
q=json.load(sys.stdin);root=Path(q["root"])
need(str(root)=="/tmp/HeptaTorch-original35-common3700-qualification-H-v1" and root.parent.resolve(strict=True)==root.parent and not root.exists(),"new independent original qualification file-admission root")
os.umask(0o022);root.mkdir();source_repo=root/"repository";source_repo.mkdir()
report=dict(schema="heptatorch.original35.current3700.complete-qualification-controller.v1",status="PREPARING",source_and_files_only=True,source_members={},processes=[],native_executed=False,Torch_executed=False,process_memory_accessed=False,original_fourteen_field_qualification=False,original35_numerically_qualified=False)
def save():
 tmp=root/"report.json.tmp"
 tmp.write_bytes(enc(report));tmp.replace(root/"report.json")
def write(path,raw):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as stream:stream.write(raw)
 path.chmod(0o644)
 need(read(path,pin(raw))[0]==raw,"complete staged byte readback")
try:
 write(root/"exact-payload.json",enc(q));save()
 need(len(q["source"])==18,"complete frozen qualification source capsule")
 for name,row in q["source"].items():
  p=Path(name);need(not p.is_absolute() and p.as_posix()==name and ".." not in p.parts,"safe exact repository path")
  raw=row["content"].encode();need(pin(raw)==row["pin"],"complete frozen stage member")
  write(source_repo/p,raw);report["source_members"][name]=pin(raw)
 package=source_repo/"tools/current_runtime/original35_common3700_qualification_v1/source"
 lock_raw=read(package/"source-lock.json",q["source_lock"])[0]
 lock=json.loads(lock_raw)
 need(set(q["source"])=={"tools/current_runtime/original35_common3700_qualification_v1/source/"+n for n in set(lock["files"])|{"source-lock.json"}},"entire closed qualification source population")
 check_raw=read(package/"source_check.py",lock["files"]["source_check.py"])[0]
 checker=types.ModuleType("original35_current3700_complete_qualification_source")
 checker.__file__=str(package/"source_check.py")
 exec(compile(check_raw,checker.__file__,"exec",dont_inherit=True,optimize=0),checker.__dict__)
 saved_argv=sys.argv[:]
 try:
  sys.argv=[checker.__file__,"--expected-lock-sha256",q["source_lock"]["sha256"],"--output",str(root/"source-only-preflight")]
  checker.main()
 finally:sys.argv=saved_argv
 preflight_raw=read(root/"source-only-preflight/report.json")[0]
 preflight=json.loads(preflight_raw)
 need(preflight["status"]=="PASS_COMPLETE_ORIGINAL_QUALIFICATION_READER_SOURCE_ONLY" and len(preflight["all_sixteen_role_and_whole_source_refusals"])==16,"complete new source gate and all actual refusals")
 policy=json.loads(read(package/"policy.json",lock["files"]["policy.json"])[0])
 need(policy["output_root"]==str(root) and policy["candidate_repository"]==str(root/"qualification-admission/candidate-repository"),"all new output paths are explicit before any child")
 repo=Path(policy["profile_repository"])
 need(repo==Path("/tmp/HeptaTorch-original35-common3700-full-profile-H-v3/repository") and repo.resolve(strict=True)==repo,"complete original immutable profile repository")
 active_profile=repo/"tools/current_runtime/original35_common3700_profile_v3"
 callback=repo/"tools/current_runtime/original35_common3700_source_inverse_v1"
 observed=json.loads(read(package/"actual-profile.json",lock["files"]["actual-profile.json"])[0])
 paired=Path(observed["build_directory"]).parent;py=["/usr/bin/python3","-I","-S","-B"]
 need(pin(read(active_profile/"profile.py")[0])==policy["original_profile_script"]["pin"],"exact original active profile entry")
 need(pin(read(callback/"source-lock.json")[0])["sha256"]==policy["callback_lock_sha256"] and pin(read(callback/"source_inverse.py")[0])["sha256"]==policy["callback_sha256"],"complete original callback entry pins")
 report.update(source_repository=str(source_repo),original_profile_repository=str(repo),source_preflight=pin(preflight_raw),source_lock=pin(lock_raw))
 save()
 phases=[
  ("original-profile-source",py+[str(active_profile/"source_check.py"),"--expected-lock-sha256","fd91dd300f5af16bd5252e8c6101fb0e14a7b71fe197aeca0c59f5e567dc4913","--recorded-builds",str(paired),"--output",str(root/"original-profile-source")]),
  ("complete-callback-source",py+[str(callback/"source_check.py"),"--expected-lock-sha256",policy["callback_lock_sha256"],"--source",str(paired/"native-first/runtime.hepta"),"--output",str(root/"complete-callback-source")]),
  ("complete-qualification-admission",py+[str(package/"run.py"),"--expected-lock-sha256",q["source_lock"]["sha256"],"--output",str(root/"qualification-admission")])
 ]
 childenv={"PATH":"/usr/bin:/bin","LC_ALL":"C.UTF-8"}
 for name,argv in phases:
  control=root/(name+"-process");control.mkdir()
  request=dict(argv=argv,cwd=str(repo),environment=childenv,timeout_seconds=1200)
  write(control/"request.json",enc(request))
  entry=dict(name=name,request=pin(enc(request)),started=False,timeout_seconds=1200)
  report["processes"].append(entry);report["status"]="RUNNING_"+name.upper().replace("-","_");save()
  start=time.monotonic()
  process=subprocess.Popen(argv,cwd=repo,env=childenv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
  entry.update(started=True,pid=process.pid);save()
  timed_out=False
  try:out,err=process.communicate(timeout=1200)
  except subprocess.TimeoutExpired:
   timed_out=True;os.killpg(process.pid,15)
   try:out,err=process.communicate(timeout=10)
   except subprocess.TimeoutExpired:os.killpg(process.pid,9);out,err=process.communicate()
  entry.update(exit_code=process.returncode,timed_out=timed_out,elapsed_seconds=time.monotonic()-start,stdout=pin(out),stderr=pin(err),stdout_EOF=True,stderr_EOF=True)
  write(control/"runner.stdout",out);write(control/"runner.stderr",err)
  write(control/"terminal.json",enc(entry));save()
  print(json.dumps(dict(phase=name,exit_code=process.returncode,timed_out=timed_out,stdout=pin(out),stderr=pin(err))),flush=True)
  need(not timed_out and process.returncode==0 and err==b"","complete source/profile child gate: "+name)
 admission_raw=read(root/"qualification-admission/report.json")[0]
 admission=json.loads(admission_raw)
 replay_raw=read(root/"qualification-admission/profile-replay/admission.json")[0]
 need(admission["status"]=="PASS_ORIGINAL_QUALIFICATION_READER_CURRENT3700_FILES_ONLY" and admission["per_build_original_physical_roles"]==[146,146] and admission["total_distinct_physical_roles"]==250,"complete original qualification reader actually returned twice")
 need(admission["complete_profile_replay_bytes_equal"] is True and admission["complete_profile_replay"]==pin(replay_raw) and pin(replay_raw)==policy["actual_admission"]["pin"],"the entire original full profile admission was independently replayed")
 need(admission["original35_numerically_qualified"] is False and admission["original_fourteen_field_qualification"] is False and admission["numerical_qualification_transferred"] is False and admission["original_build_json_created"] is False,"no replacement build or numerical qualification")
 for name,row in q["source"].items():need(read(source_repo/name,row["pin"])[0]==row["content"].encode(),"all frozen qualification producer bytes unchanged")
 report.update(status="PASS_COMPLETE_CURRENT3700_ORIGINAL_QUALIFICATION_FILES_ONLY",qualification=pin(admission_raw),complete_profile_replay=pin(replay_raw),all_18_source_members_unchanged=True,current_source=admission["source"],current_native=admission["native"],functions=3700,units=32,full_pytorch_rewrite_complete=False)
 save()
 print(json.dumps({k:report[k] for k in ("status","qualification","complete_profile_replay","current_source","current_native","original35_numerically_qualified")},sort_keys=True),flush=True)
except BaseException as error:
 report.update(status="FAIL_COMPLETE_CURRENT3700_ORIGINAL_QUALIFICATION_FILES_ONLY",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
 save();print(json.dumps(dict(status=report["status"],error=report["error"])),flush=True)
 raise
