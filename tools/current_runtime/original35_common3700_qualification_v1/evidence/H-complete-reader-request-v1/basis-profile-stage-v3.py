import hashlib,json,os,stat,subprocess,sys,time,traceback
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
need(str(root)=="/tmp/HeptaTorch-original35-common3700-full-profile-H-v3" and root.parent.resolve(strict=True)==root.parent and not root.exists(),"new independent complete source/profile root")
os.umask(0o022);root.mkdir();repo=root/"repository";repo.mkdir()
report=dict(schema="heptatorch.original35.current3700.complete-profile-controller.v3",status="PREPARING",source_only=True,source_members={},physical_copy_sources={},processes=[],native_executed=False,Torch_executed=False,process_memory_accessed=False,original_fourteen_field_qualification=False,original35_numerically_qualified=False)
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
 need(len(q["source"])==51 and len(q["copy"])==24,"complete frozen producer populations")
 for name,row in q["source"].items():
  p=Path(name);need(not p.is_absolute() and p.as_posix()==name and ".." not in p.parts,"safe exact repository path")
  raw=row["content"].encode();need(pin(raw)==row["pin"],"complete frozen stage member")
  write(repo/p,raw);report["source_members"][name]=pin(raw)
 for name,row in q["copy"].items():
  p=Path(name);need(not p.is_absolute() and p.as_posix()==name and ".." not in p.parts and name not in q["source"],"distinct full original source copy")
  original=Path(row["path"]);raw,physical=read(original,row["pin"])
  write(repo/p,raw);report["physical_copy_sources"][name]=dict(path=str(original),pin=pin(raw),identity=physical)
 save()
 frozen_name="tools/current_runtime/successor_admission/frozen-inputs.json"
 frozen_raw=read(repo/frozen_name,dict(bytes=3038,sha256="352ed86b0ce08eb9c7cd3cd433d8222ac382c292397c59a72c35e89e892c15bd"))[0]
 frozen=json.loads(frozen_raw);canonical_name="tools/current_runtime/source/runtime.hepta"
 need(len(frozen)==23 and set(q["copy"])==set(frozen)|{canonical_name},"entire original23 plus exact canonical source")
 for name,digest in frozen.items():need(q["copy"][name]["pin"]["sha256"]==digest,"every original frozen source digest")
 profile=repo/"tools/current_runtime/original35_common3700_profile_v1"
 active_profile=repo/"tools/current_runtime/original35_common3700_profile_v3"
 callback=repo/"tools/current_runtime/original35_common3700_source_inverse_v1"
 policy=json.loads(read(profile/"policy.json")[0])
 need(policy["source"]["sha256"]=="e9f1ce5fedf32ec56eedc73687686afeffeee02e78b4f614f9e4d48665b8cb03","actual current image")
 paired=Path(policy["paired"]);py=["/usr/bin/python3","-I","-S","-B"]
 phases=[
  ("original-profile-source",py+[str(active_profile/"source_check.py"),"--expected-lock-sha256","fd91dd300f5af16bd5252e8c6101fb0e14a7b71fe197aeca0c59f5e567dc4913","--recorded-builds",str(paired),"--output",str(root/"original-profile-source")]),
  ("complete-callback-source",py+[str(callback/"source_check.py"),"--expected-lock-sha256",q["callback_lock_sha256"],"--source",str(paired/"native-first/runtime.hepta"),"--output",str(root/"complete-callback-source")]),
  ("complete-profile-admission",py+[str(active_profile/"profile.py"),"--first",str(paired/"native-first"),"--second",str(paired/"native-second"),"--source-inverse",str(callback/"source_inverse.py"),"--expected-first-build-sha256",policy["builds"][0]["sha256"],"--expected-second-build-sha256",policy["builds"][1]["sha256"],"--expected-source-inverse-sha256",q["callback_sha256"],"--output",str(root/"actual-profile")])
 ]
 need(q["callback_lock_sha256"]==pin(read(callback/"source-lock.json")[0])["sha256"] and q["callback_sha256"]==pin(read(callback/"source_inverse.py")[0])["sha256"],"complete callback entry pins")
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
 admission_raw=read(root/"actual-profile/admission.json")[0]
 profile_raw=read(root/"actual-profile/profile.json")[0]
 admission=json.loads(admission_raw);actual_profile=json.loads(profile_raw)
 need(admission["status"]=="PASS_TWO_COLD_BUILD_AND_SOURCE_ADMISSION_ONLY" and actual_profile["functions"]==3700 and actual_profile["units"]==32,"complete actual source/profile returned")
 need(admission["original35_numerically_qualified"] is False and admission["numerical_qualification_transferred"] is False,"no numeric qualification transfer")
 for name,row in q["source"].items():need(read(repo/name,row["pin"])[0]==row["content"].encode(),"all frozen producer bytes unchanged")
 for name,row in q["copy"].items():
  raw,physical=read(Path(row["path"]),row["pin"])
  need(physical==report["physical_copy_sources"][name]["identity"] and read(repo/name,pin(raw))[0]==raw,"all complete original copied source identities unchanged")
 report.update(status="PASS_COMPLETE_CURRENT3700_ORIGINAL35_SOURCE_PROFILE_ONLY",profile=pin(profile_raw),admission=pin(admission_raw),all_75_source_members_unchanged=True,current_source=policy["source"],current_native=policy["native"],functions=3700,units=32,full_pytorch_rewrite_complete=False)
 save()
 print(json.dumps({k:report[k] for k in ("status","profile","admission","current_source","current_native","functions","units","original35_numerically_qualified")},sort_keys=True),flush=True)
except BaseException as error:
 report.update(status="FAIL_COMPLETE_CURRENT3700_SOURCE_PROFILE_ONLY",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc())
 save();print(json.dumps(dict(status=report["status"],error=report["error"])),flush=True)
 raise
