"""Run every original numeric485 case and all original physical/control predicates."""
import contextlib,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-numeric485-current2019-src-v2")
REPO=ROOT/"repository"
OUT=Path("/home/qian-qi/heptatorch-1b03-numeric485-current2019-run-v3")
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
PREFIX=Path("/data/heptatorch-1b03-original35/private-v2")
MANIFEST=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
PYTHON=PREFIX/"bin/python3.12"
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p,expected=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),str(p)
 b=p.read_bytes();z=p.lstat()
 assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns"))
 assert expected is None or sha(b)==expected,str(p)
 return b
def pin(p):
 b=read(p);return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(Path(p).stat().st_mode))
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(read(p),str(p),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
space=os.statvfs(OUT.parent);assert space.f_bavail*space.f_frsize>=10*(1<<30),"actual output filesystem capacity"
assert not OUT.exists();OUT.mkdir();(OUT/"driver.py").write_text(sys.argv[1])
authority=json.load(sys.stdin);dump(OUT/"prepare-authority.json",authority)
assert authority["status"]["state"]=="succeeded" and authority["status"]["exit_code"]==0 and authority["status"]["output_complete"]
assert authority["streams"]["stdout"]["eof"] and authority["streams"]["stderr"]["eof"] and not authority["streams"]["stderr"]["text"]
stage_raw=read(ROOT/"derivation.json","ac657c946ba3575f1e1e622f34dd2484626ba6594230e3ab9afe91cc6b393424");stage=json.loads(stage_raw)
assert stage["status"]=="PREPARED_NUMERIC485_COMMON2019_NOT_RUN" and stage["whole_original_run_inverse_exact"] and stage["source_files"]==494
def sources():
 for name,row in stage["files"].items():assert pin(REPO/name)==row,name
 assert read(ROOT/"derivation.json")==stage_raw
 assert pin(ROOT/"original-run.py")==stage["original_run"] and pin(ROOT/"source-proof.json")==stage["source_relation"]
 control=stage["protocol_control_adaptation"]
 assert pin(ROOT/"original-native.py")==control["original_native"]
 current=read(REPO/"tests/numeric_predicates/native.py")
 old,new=bytes.fromhex(control["before_hex"]),bytes.fromhex(control["after_hex"])
 assert current.count(new)==1 and current.replace(new,old,1)==read(ROOT/"original-native.py")
 return dict(files=494,all_source_bytes_and_modes_unchanged=True,original_run_and_source_proof_unchanged=True,whole_original_unknown_control_inverse_exact=True)
def census():
 result={};inodes=set()
 for p in sorted(PREFIX.rglob("*")):
  s=p.lstat()
  if stat.S_ISDIR(s.st_mode):assert not p.is_symlink();continue
  assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink()
  inode=(s.st_dev,s.st_ino);assert inode not in inodes;inodes.add(inode)
  result[str(p.relative_to(PREFIX))]=dict(**pin(p),device=s.st_dev,inode=s.st_ino,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
 assert len(result)==17482
 return result
process_path=REPO/"tests/current_runtime_process.py"
read(process_path,"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
process=load(process_path,"numeric485_original_process")
profile=load(REPO/"tools/current_runtime/qualification.py","numeric485_whole_current2019")
executions={};failures=[];private_before=None;manifest_before=None;build_before=None
report=dict(status="RUNNING",schema="heptatorch.numeric485.common2019.complete-execution.v1",original_cases=485,required_native_sessions=496,additional_packet_controls=56,additional_FE_success=5,additional_FE_failure=5,additional_allocation_recoveries=5,source_sha256=profile.SOURCE,native_sha256=profile.IMAGE,build_sha256=BUILD_SHA,source_files=494,functions=2019,units=37,executions=executions,failures=failures,numerical_expectations_modified=False,original_reference_modified=False,original_Owner_predicates_modified=False,original_300_second_reference_budget_unchanged=True,full_pytorch_rewrite_complete=False,complete_PyTorch_contracts_closed=0,project_status="HOLD")
def phase(label,argv,budget):
 d=OUT/(label+"-execution");d.mkdir()
 try:
  with open(os.devnull,"w")as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):
   r=process.execute(argv,d,budget,cwd=REPO,mirror_stderr=False)
 finally:
  if(d/"runner.json").is_file():executions[label]=json.loads(read(d/"runner.json"))
 assert executions.get(label)==r,label
 for ch in("stdout","stderr"):
  b=read(d/("runner."+ch),r[ch+"_sha256"]);assert len(b)==r[ch+"_bytes"]
 assert r["started"] and r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and not r["forced_cleanup"] and not r.get("timed_out") and not r["cleanup_errors"],label
 dump(OUT/"driver-report.json",report)
 print(json.dumps(dict(phase=label,status="PASS_PROCESS",stdout_bytes=r["stdout_bytes"],stderr_bytes=r["stderr_bytes"])),flush=True)
 return r
def custody(label):
 checker=REPO/"tests/common2019_base270_v1/reference.py"
 read(checker,"3a5ff459c59be588b67a2e98ee0d1f963cde534394435762f2bdad3ef51ce954")
 phase(label,[str(PYTHON),"-I","-B",str(checker),"--prefix",str(PREFIX),"--manifest",str(MANIFEST),"--output",str(OUT/(label+".json"))],1200)
 v=json.loads(read(OUT/(label+".json")))
 assert v["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION" and v["wheel_members"]==12567 and v["installation_files"]==17482
 assert v["complete_wheel_member_bytes_and_modes_verified"]
 return v
try:
 report["source_before"]=sources()
 _,build_before=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-before.json",build_before)
 manifest_before=read(MANIFEST,"95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3")
 private_before=census();dump(OUT/"private-inventory-before.json",private_before)
 assert set(private_before)==set(json.loads(manifest_before))|{"strict-oracle.lock"}
 report["reference_before"]=custody("reference-before")
 phase("numeric485",[sys.executable,"-I","-S","-B",str(REPO/"tests/numeric_predicates/run.py"),"--build-directory",str(BUILD),"--expected-build-sha256",BUILD_SHA,"--torch-python",str(PYTHON),"--output",str(OUT/"numeric485")],18000)
 actual=json.loads(read(OUT/"numeric485/report.json"))
 assert actual["status"]=="PASS" and actual["cases"]==485 and len(actual["results"])==496 and not actual["failures"]
 runner=load(REPO/"tests/numeric_predicates/run.py","numeric485_independent_original_reader")
 pure=runner.qualify(actual,REPO,BUILD,BUILD_SHA,OUT/"numeric485",runner.Inputs())
 assert pure==json.loads(read(OUT/"numeric485/physical-qualification.json"))
 report["gate"]=pure
 dump(OUT/"independent-physical-qualification.json",dict(status="PASS_ALL_ORIGINAL485_PHYSICAL_PREDICATES",qualification=pure,native_executed_by_readback=False,Torch_executed_by_readback=False))
 report["status"]="PASS_COMPLETE_ORIGINAL_NUMERIC485_COMMON2019"
except BaseException as e:
 report["status"]="FAIL";failures.append(dict(stage="execution",type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
finally:
 try:
  if private_before is not None:
   report["reference_after"]=custody("reference-after")
   private_after=census();dump(OUT/"private-inventory-after.json",private_after)
   assert private_after==private_before and read(MANIFEST)==manifest_before
   report["all17482_private_file_bytes_modes_physical_identities_unchanged"]=True
  if build_before is not None:
   _,build_after=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-after.json",build_after);assert build_after==build_before
   report["all117_build_artifacts_and_all_source_ancestry_unchanged"]=True
  report["source_after"]=sources();assert report.get("source_before")==report["source_after"]
 except BaseException as e:
  report["status"]="FAIL";failures.append(dict(stage="final-custody",type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 dump(OUT/"driver-report.json",report)
print(json.dumps(dict(status=report["status"],failures=failures,gate=report.get("gate")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_COMPLETE_ORIGINAL_NUMERIC485_COMMON2019"else 1)
