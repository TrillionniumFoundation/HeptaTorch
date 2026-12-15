"""Run one complete frozen shared typed-unary group and repeat all physical predicates."""
import contextlib,fcntl,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
SRC=Path("/data/heptatorch-1b03-half-unary-current2019-src-v4")
REPO=SRC/"repository"
REFERENCE=Path("/home/qian-qi/heptatorch-1b03-half-shared-reference-run-v1")
REFERENCE_SOURCE=Path("/home/qian-qi/heptatorch-1b03-half-cohort-reference-src-v1")
PREFIX=Path("/data/heptatorch-1b03-original35/private-v2")
MANIFEST=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
PYTHON=PREFIX/"bin/python3.12"
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
STAGE_SHA="dd191727d9a102c07bc918c032ac2166b723d2b2d681652d1da86874bc4a3421"
COUNTS={"half_neg":371,"wide_neg":405,"typed_relu":776}
BUDGETS={"half_neg":1200,"wide_neg":1200,"typed_relu":1200}
REF_SHA={"half_neg":"b893fe6d9d198b7440587a3b4b754a679045e6e14db9813d60514c55bba05c86",
 "wide_neg":"c106816a25d56873650e2a82fae67cfd4e8228430dfaf22618679912b5aa6ec1",
 "typed_relu":"06138d03c26d17a86203915bd9e9655daf17f19a05f63b91413f7102d77a7ed7"}
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary input "+str(p))
 raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole read")
 need(expected is None or sha(raw)==expected,"whole input identity "+str(p));return raw
def pin(path):
 raw=read(path);return dict(bytes=len(raw),sha256=sha(raw),mode=stat.S_IMODE(Path(path).stat().st_mode))
def dump(path,value):
 Path(path).write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(read(path),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
P=json.load(sys.stdin);family=sys.argv[1]
need(family in COUNTS and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
 and not sys.flags.optimize,"complete original unoptimized group")
OUT=Path("/data/heptatorch-1b03-"+family.replace("_","-")+"-current2019-run-v2")
fs=os.statvfs(OUT.parent);need(fs.f_bavail*fs.f_frsize>=10*(1<<30),"10GiB minimum native headroom")
need(not OUT.exists(),"fresh complete native records");OUT.mkdir()
(OUT/"driver.py").write_text(P["self_source"]);dump(OUT/"preparation-authority.json",P["stage_authority"])
dump(OUT/"cohort-authority.json",P["cohort_authority"])
dump(OUT/"additional-reference-authority.json",P["additional_reference_authority"])
for authority in(P["stage_authority"],P["cohort_authority"],P["additional_reference_authority"]):
 status=authority["status"];streams=authority["streams"]
 need(status["state"]=="succeeded"and status["exit_code"]==0 and status["output_complete"]and status["output_durable"]
  and streams["stdout"]["eof"]and streams["stderr"]["eof"]and not streams["stderr"]["text"],
  "actual completed source/cohort authority")
stage_raw=read(SRC/"source-stage.json",STAGE_SHA);stage=json.loads(stage_raw)
need(stage["status"]=="PREPARED_ORIGINAL371_405_776_WITH22_EXPLICIT_SUCCESSORS_NOT_RUN"
 and stage["source_files"]==len(stage["files"])==581,"all581 frozen current sources")
sys.path.insert(0,str(REPO/"tests"))
supervisor=load(REPO/"tests/current_runtime_process.py","half_native_original_supervisor")
read(REPO/"tests/current_runtime_process.py","36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
profile=load(REPO/"tools/current_runtime/qualification.py","half_native_actual117")
source_proof=load(REPO/"tests/common2019_half_unary_v4/source_binding.py","half_native_current_source_relation")
support_path=REFERENCE_SOURCE/"repository/tests/common2019_half_cohort_v1/support.py"
support=load(support_path,"half_native_original_private_census")
executions={};failures=[];before_build=None;before_private=None;manifest=None
report=dict(schema="heptatorch.half-unary.current2019.complete-execution.v1",status="RUNNING",family=family,
 original_cases=COUNTS[family],required_native_sessions=COUNTS[family],
 executions=executions,failures=failures,source_sha256=profile.SOURCE,native_sha256=profile.IMAGE,
 build_sha256=BUILD_SHA,functions=2019,units=37,source_files=581,
 original_main_qualify_Observer_AST_unchanged=True,
 original_main_numerical_Owner_OOM_FE_lifetime_predicates_unchanged=True,
 old_refusal_predicate_scope_explicitly_changed_at22_positions=True,additional_reference_pairs=11,
 original_case_and_reference_bytes_unchanged=True,original_reference_budget_seconds=300,
 original_native_budget_seconds=BUDGETS[family],shared_reference_cohort_observations=4066,
 old_unknown125_now_registered=True,explicit_unknown_suffix_opcode=65535,
 suffix_status4_and_complete_Owner_rollback_unchanged=True,
 original_reference_ROOT_argv_PID_inventory_unchanged=True,
 historical_runtime_PASS_transferred=False,full_PyTorch_rewrite_complete=False,project_status="HOLD")
def sources():
 actual={str(p.relative_to(REPO))for p in REPO.rglob("*")if p.is_file()}
 need(actual==set(stage["files"]),"entire frozen source census")
 for name,row in stage["files"].items():need(pin(REPO/name)==row,"whole frozen producer "+name)
 need(read(SRC/"source-stage.json")==stage_raw,"unchanged source-stage receipt")
 derive=load(REPO/"tests/common2019_half_unary_v4/derive.py","half_native_original_source_inverse")
 for name,row in stage["derived"].items():
  original=read(REPO/"tests"/name/"run.py",row["original"]["sha256"])
  value,inverse=derive.derive(original,name)
  need(value==read(REPO/row["path"],row["adapted"]["sha256"])and inverse==json.loads(read(SRC/(name+"-inverse.json"),row["inverse"]["sha256"])),
       "whole original main/qualify/assertion source inverse "+name)
 baseline,proof=source_proof.restore(read(BUILD/"runtime.hepta",profile.SOURCE),read)
 need(proof==json.loads(read(SRC/"source-relation.json",stage["source_relation"]["sha256"])),"entire current source relation repeated")
 return dict(files=581,whole_source_bytes_modes_and_census_unchanged=True,whole_original_three_run_inverses_exact=True,
   complete_current2019_to800_and_all_declared_kernel_and_command_routes_repeated=True,
   all8_main_typed_unary_routes_and_both_extent_operand_source_changes_repeated=True,
   original_reference_sources=support.source_census())
def phase(label,argv,budget):
 directory=OUT/(label+"-execution");directory.mkdir()
 try:
  with open(os.devnull,"w")as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):
   result=supervisor.execute(argv,directory,budget,cwd=REPO,mirror_stderr=False)
 finally:
  if(directory/"runner.json").is_file():executions[label]=json.loads(read(directory/"runner.json"))
 need(executions.get(label)==result,"complete original supervisor record")
 for channel in("stdout","stderr"):
  data=read(directory/("runner."+channel),result[channel+"_sha256"])
  need(len(data)==result[channel+"_bytes"],"entire phase stream")
 need(result["started"]and result["exit_code"]==0 and result["stdout_EOF"]and result["stderr_EOF"]
  and not result["forced_cleanup"]and not result.get("timed_out")and not result.get("error")
  and not result.get("execution_error")and not result["cleanup_errors"]
  and not result["running_descendants_after_cleanup"]and not result["terminated_process_groups"],
  "actual clean complete phase: "+label)
 dump(OUT/"driver-report.json",report)
 print(json.dumps(dict(phase=label,status="PASS_PROCESS",stdout_bytes=result["stdout_bytes"],stderr_bytes=result["stderr_bytes"])),flush=True)
 return result
@contextlib.contextmanager
def lease():
 path=PREFIX/"strict-oracle.lock";need(read(path)==b"","existing original35 lock")
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_SH);a=os.fstat(fd)
  need((a.st_dev,a.st_ino)==(2067,37374457),"the actual original35 reader-domain lock")
  value=dict(path=str(path),device=a.st_dev,inode=a.st_ino,mode="LOCK_SH")
  yield value
 finally:
  fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
def custody(label):
 checker=REPO/"tests/common2019_base270_v1/reference.py"
 read(checker,"3a5ff459c59be588b67a2e98ee0d1f963cde534394435762f2bdad3ef51ce954")
 phase(label,[str(PYTHON),"-I","-B",str(checker),"--prefix",str(PREFIX),"--manifest",str(MANIFEST),
              "--output",str(OUT/(label+".json"))],1200)
 row=json.loads(read(OUT/(label+".json")))
 need(row["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"and row["wheel_members"]==12567
  and row["installation_files"]==17482 and row["complete_wheel_member_bytes_and_modes_verified"],"complete fixed private custody")
 return row
try:
 report["source_before"]=sources()
 _,before_build=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-before.json",before_build)
 with lease()as before_lease:
  report["lease_before"]=before_lease
  manifest=read(MANIFEST,"95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3")
  before_private=support.private_census();dump(OUT/"private-inventory-before.json",before_private)
  need(set(before_private)==set(json.loads(manifest))|{"strict-oracle.lock"},"entire private file population")
  report["reference_before"]=custody("reference-before")
  runner_path=REPO/stage["derived"][family]["path"]
  runner=load(runner_path,"half_original_reference_admission")
  inputs=runner.Inputs()
  reference=runner.read_reference(REFERENCE/family/"reference",REFERENCE/family/"reference-execution",inputs)
  need(reference["report_sha256"]==REF_SHA[family]and reference["report"]["cases"]==COUNTS[family],
       "same whole actual shared reference; no subset oracle")
  inputs.recheck()
  collector_path=Path("/data/heptatorch-1b03-half-unary-control-reference-run-v2/report.json")
  collector=json.loads(read(collector_path,P["additional_reference_report_sha256"]))
  need(collector["status"]=="PASS_COMPLETE_PRIVATE_UNARY11_REFERENCE"and not collector["failures"]
   and collector["complete_private_before_after_equal"]and collector["sources_before"]==collector["sources_after"]
   and collector["source_stage_sha256"]==STAGE_SHA,
   "complete separately executed11 actual control references and beforeafter custody")
  extra=runner._current_unary_reference
  need(extra["report_sha256"]==collector["reference"]["report_sha256"]
   and extra["process_sha256"]==collector["reference"]["process_sha256"],
   "exact complete additional actual reference within original native reader")
  report["additional_reference"]=dict(collector_report=pin(collector_path),
   report_sha256=extra["report_sha256"],process_sha256=extra["process_sha256"],pairs=11)
  report["reference"]=dict(sha256=reference["report_sha256"],cases=COUNTS[family],
   complete_original_reader_argv_PID_input_census_rows_and_blobs_replayed=True)
  argv=[sys.executable,"-I","-S","-B",str(runner_path),"--build-directory",str(BUILD),
   "--expected-build-sha256",BUILD_SHA,"--torch-python",str(PYTHON),"--output",str(OUT/"native"),
   "--reference-directory",str(REFERENCE/family/"reference"),"--reference-execution",str(REFERENCE/family/"reference-execution")]
  if family!="typed_relu":
   argv+=["--typed-relu-reference-directory",str(REFERENCE/"typed_relu/reference"),
          "--typed-relu-reference-execution",str(REFERENCE/"typed_relu/reference-execution")]
  phase("native",argv,BUDGETS[family])
  actual=json.loads(read(OUT/"native/report.json"))
  need(actual["status"]=="PASS"and actual["cases"]==len(actual["results"])==COUNTS[family]and not actual["failures"],
       "complete original native population")
  runner=load(runner_path,"half_independent_original_full_qualifier")
  domain=load(REPO/"tests/common2019_half_native_v1/domain.py","half_complete_observed_source_domain")
  pure,observed=domain.qualified_replay(runner,actual,REPO,BUILD,BUILD_SHA,OUT/"native",runner.Inputs())
  need(pure==json.loads(read(OUT/"native/physical-qualification.json"))and
       pure["cases"]==pure["native_sessions"]==COUNTS[family],"independent complete original raw replay")
  successor_records=[row for saved in actual["results"]for row in saved["result"]["current_unary_successors"]]
  extra_proof=runner._unary_successors.qualify(runner._current_unary_reference,successor_records,family)
  need(extra_proof["explicit_new_numerical_successors"]=={"half_neg":10,"wide_neg":1,"typed_relu":11}[family],
       "every declared new control slot physically replayed exactly once")
  report["gate"]=pure;report["actual_observed_source_domain"]=observed
  report["explicit_numerical_control_successors"]=extra_proof
  dump(OUT/"current-numerical-control-successors.json",extra_proof)
  dump(OUT/"independent-physical-qualification.json",dict(status="PASS_ALL_ORIGINAL_PHYSICAL_PREDICATES",
   qualification=pure,source_domain=observed,native_executed_by_readback=False,Torch_executed_by_readback=False))
  report["status"]="PASS_COMPLETE_ORIGINAL_"+family.upper()+"_COMMON2019"
except BaseException as error:
 report["status"]="FAIL"
 failures.append(dict(stage="execution",type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
finally:
 try:
  if before_private is not None:
   with lease()as after_lease:
    report["lease_after"]=after_lease;need(after_lease==report["lease_before"],"same exact read-only lock domain")
    report["reference_after"]=custody("reference-after")
    after_private=support.private_census();dump(OUT/"private-inventory-after.json",after_private)
    need(after_private==before_private and read(MANIFEST)==manifest,"all17482 physical file identities unchanged")
    report["complete_private_before_after_equal"]=True
  if before_build is not None:
   _,after_build=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-after.json",after_build)
   need(after_build==before_build,"all117 current artifacts and complete source ancestry unchanged")
   report["complete_build_before_after_equal"]=True
  report["source_after"]=sources()
  need(report["source_after"]==report["source_before"],"whole current and original sources unchanged")
 except BaseException as error:
  report["status"]="FAIL"
  failures.append(dict(stage="final-custody",type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
 dump(OUT/"driver-report.json",report)
print(json.dumps(dict(status=report["status"],family=family,failures=failures,gate=report.get("gate")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_COMPLETE_ORIGINAL_"+family.upper()+"_COMMON2019"else 1)
