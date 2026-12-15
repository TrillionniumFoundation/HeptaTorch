"""Execute the complete original same-F645088 on actual common2019."""
import contextlib,fcntl,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-samef64-current2019-src-v4")
REPO=ROOT/"repository"
OUT=Path("/home/qian-qi/heptatorch-1b03-samef64-current2019-run-v1")
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
PREFIX=Path("/data/heptatorch-1b03-original35/private-v2")
MANIFEST=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
PYTHON=PREFIX/"bin/python3.12"
STAGE_SHA="a251e44cd21d9d2e549977f0b311ff6b5a332495e7ce2a843fc732a4857e3d54"
def need(ok,label):
 if not ok:raise ValueError(label)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),str(p))
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable original bytes "+str(p))
 need(expected is None or sha(raw)==expected,"entire input identity "+str(p));return raw
def pin(path):
 raw=read(path);return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(path).stat().st_mode))
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(read(path),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated original numerical predicates")
space=os.statvfs(OUT.parent);need(space.f_bavail*space.f_frsize>=10*(1<<30),"at least10GiB available for complete physical records")
need(not OUT.exists(),"fresh complete native output");OUT.mkdir()
(OUT/"driver.py").write_text(sys.argv[1]);authority=json.load(sys.stdin);dump(OUT/"prepare-authority.json",authority)
need(authority["status"]["state"]=="succeeded" and authority["status"]["exit_code"]==0
 and authority["status"]["output_complete"] and authority["status"]["output_durable"],"actual terminal source preflight")
need(authority["streams"]["stdout"]["eof"] and authority["streams"]["stderr"]["eof"]
 and not authority["streams"]["stderr"]["text"],"complete original source-preflight streams")
stage_raw=read(ROOT/"derivation.json",STAGE_SHA);stage=json.loads(stage_raw)
need(stage["status"]=="PREPARED_ORIGINAL5088_COMMON2019_NOT_RUN"
 and stage["source_files"]==len(stage["files"])==508,"all508 explicitly frozen source files")
def sources():
 actual={str(p.relative_to(REPO)) for p in REPO.rglob("*") if p.is_file()}
 need(actual==set(stage["files"]),"whole source census without additions/omissions")
 for name,row in stage["files"].items():need(pin(REPO/name)==row,"whole frozen source "+name)
 need(read(ROOT/"derivation.json")==stage_raw,"unchanged source-stage report")
 for filename,key in [("original-run.py","original_run"),("run-inverse.json","run_inverse"),
  ("source-proof.json","source_relation"),("historical-source-proof.json","historical_source_relation")]:
  need(pin(ROOT/filename)==stage[key],"entire current and historical source proof "+filename)
 derive=load(REPO/"tests/common2019_same_f64_5088_v1/derive.py","samef64_frozen_entire_run_inverse")
 derived,inverse=derive.derive_run(read(ROOT/"original-run.py"))
 need(derived==read(REPO/"tests/same_f64_arithmetic/run.py") and inverse==json.loads(read(ROOT/"run-inverse.json")),"whole original run.py inverse repeated")
 return dict(files=508,all_source_bytes_and_modes_unchanged=True,whole_original_run_inverse_exact=True,
  original_reference_cases_main_qualify_and_Owner_predicates_retained=True)
def census():
 result={};inodes=set()
 for p in sorted(PREFIX.rglob("*")):
  s=p.lstat()
  if stat.S_ISDIR(s.st_mode):need(not p.is_symlink(),"private directory");continue
  need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink(),"private regular unique file")
  inode=(s.st_dev,s.st_ino);need(inode not in inodes,"no private hardlink aliases");inodes.add(inode)
  result[str(p.relative_to(PREFIX))]=dict(**pin(p),device=s.st_dev,inode=s.st_ino,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
 need(len(result)==17482,"complete fixed private installation census");return result
@contextlib.contextmanager
def reference_lock():
 path=PREFIX/"strict-oracle.lock";need(read(path)==b"","existing exact shared lock")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_EX);yield
 finally:
  fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
process_path=REPO/"tests/current_runtime_process.py"
read(process_path,"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
process=load(process_path,"samef64_original_complete_supervisor")
profile=load(REPO/"tools/current_runtime/qualification.py","samef64_actual_complete2019")
executions={};failures=[];private_before=None;manifest_before=None;build_before=None
report=dict(status="RUNNING",schema="heptatorch.same-f645088.common2019.complete-execution.v1",
 original_cases=5088,original_prefix_cases=3288,appended_cases=1800,required_native_sessions=5088,
 original_protocol_controls=88,original_genuine_allocation_recoveries=4,
 source_sha256=profile.SOURCE,native_sha256=profile.IMAGE,build_sha256=BUILD_SHA,
 source_files=508,functions=2019,units=37,executions=executions,failures=failures,
 original_numerical_and_Owner_predicates_modified=False,reference_or_cases_modified=False,
 original_300_second_reference_budget_unchanged=True,original_3600_second_suite_budget_unchanged=True,
 original_two_historical_numeric_failures_relabelled=False,full_PyTorch_rewrite_complete=False,
 complete_PyTorch_contracts_closed=0,project_status="HOLD")

def phase(label,argv,budget):
 directory=OUT/(label+"-execution");directory.mkdir()
 try:
  with open(os.devnull,"w") as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):
   result=process.execute(argv,directory,budget,cwd=REPO,mirror_stderr=False)
 finally:
  if (directory/"runner.json").is_file():executions[label]=json.loads(read(directory/"runner.json"))
 need(executions.get(label)==result,"original complete supervisor report")
 for channel in ("stdout","stderr"):
  value=read(directory/("runner."+channel),result[channel+"_sha256"])
  need(len(value)==result[channel+"_bytes"],"complete phase stream")
 need(result["started"] and result["exit_code"]==0 and result["stdout_EOF"] and result["stderr_EOF"]
  and not result["forced_cleanup"] and not result.get("timed_out") and not result.get("error")
  and not result.get("execution_error") and not result["cleanup_errors"]
  and not result["running_descendants_after_cleanup"] and not result["terminated_process_groups"],"actual clean terminal phase "+label)
 dump(OUT/"driver-report.json",report)
 print(json.dumps(dict(phase=label,status="PASS_PROCESS",stdout_bytes=result["stdout_bytes"],stderr_bytes=result["stderr_bytes"])),flush=True)
 return result
def custody(label):
 checker=REPO/"tests/common2019_base270_v1/reference.py"
 read(checker,"3a5ff459c59be588b67a2e98ee0d1f963cde534394435762f2bdad3ef51ce954")
 phase(label,[str(PYTHON),"-I","-B",str(checker),"--prefix",str(PREFIX),"--manifest",str(MANIFEST),"--output",str(OUT/(label+".json"))],1200)
 value=json.loads(read(OUT/(label+".json")))
 need(value["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION" and value["wheel_members"]==12567
  and value["installation_files"]==17482 and value["complete_wheel_member_bytes_and_modes_verified"],"complete original fixed private custody")
 return value
try:
 report["source_before"]=sources()
 _,build_before=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-before.json",build_before)
 with reference_lock():
  manifest_before=read(MANIFEST,"95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3")
  private_before=census();dump(OUT/"private-inventory-before.json",private_before)
  need(set(private_before)==set(json.loads(manifest_before))|{"strict-oracle.lock"},"complete original private manifest and existing lock")
  report["reference_before"]=custody("reference-before")
  refdir=OUT/"same-f64-reference"
  refprocess=phase("same-f64-reference",[str(PYTHON),"-B",str(REPO/"tests/same_f64_arithmetic/reference.py"),"--output",str(refdir)],300)
  refexecution=OUT/"same-f64-reference-execution"
  dump(refexecution/"process.json",refprocess)
  runner=load(REPO/"tests/same_f64_arithmetic/run.py","samef64_original_reference_readback")
  reference=runner.read_reference(refdir,refexecution,runner.Inputs())
  need(reference["report"]["cases"]==len(reference["report"]["rows"])==5088,"all freshly observed original5088")
  report["fresh_reference"]=dict(cases=5088,original_prefix=3288,appended=1800,sha256=reference["report_sha256"],
   cpu_capability=reference["report"]["cpu_capability"],all11_original_checks=True,
   all_actual_argv_PID_raw_rows_and_physical_blobs_verified=True)
  report["reference_after_collection"]=custody("reference-after-collection")
  need(census()==private_before and read(MANIFEST)==manifest_before,"full private custody unchanged across actual5088 Torch observations")
  dump(OUT/"driver-report.json",report)
 phase("same-f64-native",[sys.executable,"-I","-S","-B",str(REPO/"tests/same_f64_arithmetic/run.py"),
  "--build-directory",str(BUILD),"--expected-build-sha256",BUILD_SHA,"--torch-python",str(PYTHON),
  "--output",str(OUT/"same-f64-native"),"--reference-directory",str(refdir),"--reference-execution",str(refexecution)],3600)
 actual=json.loads(read(OUT/"same-f64-native/report.json"))
 need(actual["status"]=="PASS" and actual["cases"]==len(actual["results"])==5088 and not actual["failures"],"complete original5088 native gate")
 runner=load(REPO/"tests/same_f64_arithmetic/run.py","samef64_independent_original_physical_reader")
 domain=load(REPO/"tests/common2019_same_f64_5088_v1/domain.py","samef64_additional_source_domain_reader")
 pure,observed_domain=domain.qualified_replay(runner,actual,REPO,BUILD,BUILD_SHA,OUT/"same-f64-native",runner.Inputs())
 need(pure==json.loads(read(OUT/"same-f64-native/physical-qualification.json")),"independent original full physical replay exactly agrees")
 need(pure["cases"]==pure["native_sessions"]==5088 and pure["protocol_controls"]==88
  and pure["actual_allocation_refusals"]==pure["identical_request_recoveries"]==4,"complete original numerical/control/resource denominator")
 report["gate"]=pure;report["actual_observed_source_domain"]=observed_domain
 dump(OUT/"independent-physical-qualification.json",dict(status="PASS_ALL_ORIGINAL5088_PHYSICAL_PREDICATES",
  qualification=pure,source_domain=observed_domain,native_executed_by_readback=False,Torch_executed_by_readback=False))
 report["status"]="PASS_COMPLETE_ORIGINAL_SAME_F645088_COMMON2019"
except BaseException as error:
 report["status"]="FAIL"
 failures.append(dict(stage="execution",type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
finally:
 try:
  if private_before is not None:
   with reference_lock():
    report["reference_after"]=custody("reference-after")
    private_after=census();dump(OUT/"private-inventory-after.json",private_after)
    need(private_after==private_before and read(MANIFEST)==manifest_before,"all17482 original private files and physical identities unchanged")
    report["all17482_private_file_bytes_modes_physical_identities_unchanged"]=True
  if build_before is not None:
   _,build_after=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-after.json",build_after)
   need(build_after==build_before,"all117 current artifacts and complete ancestry unchanged")
   report["all117_build_artifacts_and_all_source_ancestry_unchanged"]=True
  report["source_after"]=sources();need(report.get("source_before")==report["source_after"],"all508 source files unchanged")
 except BaseException as error:
  report["status"]="FAIL"
  failures.append(dict(stage="final-custody",type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
 dump(OUT/"driver-report.json",report)
print(json.dumps(dict(status=report["status"],failures=failures,gate=report.get("gate")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_COMPLETE_ORIGINAL_SAME_F645088_COMMON2019" else 1)
