"""Execute the complete original47 on admitted current2019, then pure full replay."""
import ast,contextlib,fcntl,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
SRC=Path("/data/heptatorch-1b03-half47-current2019-src-v6")
REPO=SRC/"repository"
OUT=Path("/data/heptatorch-1b03-half47-current2019-run-v5")
MATERIAL=Path("/home/qian-qi/heptatorch-1b03-half47-original-material-v1")
REFERENCE=Path("/home/qian-qi/heptatorch-1b03-half-shared-reference-run-v1")
REFERENCE_SOURCE=Path("/home/qian-qi/heptatorch-1b03-half-cohort-reference-src-v1")
PREFIX=Path("/data/heptatorch-1b03-original35/private-v2")
MANIFEST=Path("/data/heptatorch-1b03-original35/private-copy-manifest-v2.json")
PYTHON=PREFIX/"bin/python3.12"
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
STAGE_SHA="70ccbc938dc527af2ac83a1e2c468df387c6ffc17c8ca8d5b9d400eabfedd096"
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,expected=None):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),"ordinary input "+str(p))
 raw=p.read_bytes();b=p.lstat();need(all(getattr(a,k)==getattr(b,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 need(expected is None or sha(raw)==expected,"complete source identity "+str(p));return raw
def pin(path):
 r=read(path);return dict(bytes=len(r),sha256=sha(r),mode=stat.S_IMODE(Path(path).stat().st_mode))
def dump(path,value):
 Path(path).write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
 exec(compile(read(path),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
P=json.load(sys.stdin)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"isolated full original predicates")
fs=os.statvfs(OUT.parent);need(fs.f_bavail*fs.f_frsize>=12*(1<<30),"10GiB reserve plus2GiB initial complete raw budget")
need(not OUT.exists(),"fresh native47 output");OUT.mkdir()
(OUT/"driver.py").write_text(P["self_source"])
(OUT/"original-coordinator.py").write_bytes(read(P["coordinator_path"],"ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618"))
(OUT/"offsets.py").write_text(P["offsets"])
dump(OUT/"source-preflight-authority.json",P["source_authority"])
dump(OUT/"additional-reference-authority.json",P["additional_reference_authority"])
coordinator=read(OUT/"original-coordinator.py","ad0beeee9884c313db46a089011043e634cc255d06718f6349b3377ecfc98618")
assignments=[n for n in ast.parse(coordinator).body if isinstance(n,ast.Assign)and any(isinstance(x,ast.Name)and x.id=="SUITE_TIMEOUT_SECONDS"for x in n.targets)]
need(len(assignments)==1 and ast.literal_eval(assignments[0].value)["half47"]==1200,"actual original coordinator budget1200")
extra_authority=P["additional_reference_authority"]
need(extra_authority["status"]["state"]=="succeeded"and extra_authority["status"]["exit_code"]==0
 and extra_authority["status"]["output_complete"]and extra_authority["status"]["output_durable"]
 and extra_authority["streams"]["stdout"]["eof"]and extra_authority["streams"]["stderr"]["eof"]
 and not extra_authority["streams"]["stderr"]["text"],"actual complete additional ten reference authority")
authority=P["source_authority"]
need(authority["status"]["state"]=="succeeded"and authority["status"]["exit_code"]==0
 and authority["status"]["output_complete"]and authority["status"]["output_durable"]
 and authority["streams"]["stdout"]["eof"]and authority["streams"]["stderr"]["eof"]
 and not authority["streams"]["stderr"]["text"],"actual complete source preflight")
preflight=json.loads(read(SRC/"source-stage.json",STAGE_SHA))
need(preflight["status"]=="PREPARED_HALF47_WITH_TEN_EXPLICIT_SUCCESSORS_NOT_RUN"
 and preflight["full_current_cold_rebinding_required"]and not preflight["native_executed"],
 "exact source-only successor preparation requires complete actual build below")
stage_raw=read(SRC/"source-stage.json",STAGE_SHA);stage=json.loads(stage_raw)
need(stage["source_files"]==len(stage["files"])==597 and stage["historical_source_files"]==len(stage["historical_files"])==560,"complete actual and historical namespaces")
sys.path.insert(0,str(REPO/"tests"))
supervisor=load(REPO/"tests/current_runtime_process.py","half47_original_process_supervisor")
read(REPO/"tests/current_runtime_process.py","36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
profile=load(REPO/"tools/current_runtime/qualification.py","half47_full_actual2019_binding")
support=load(REFERENCE_SOURCE/"repository/tests/common2019_half_cohort_v1/support.py","half47_full_private_custody")
offsets=load(OUT/"offsets.py","half47_correct_original_role_offset_supplement")
read(OUT/"offsets.py","0a1b088241b61ae649d39bdfe27b209fe4e837eed80dd90d49c90130ba84280b")
executions={};failures=[];before_build=None;before_private=None;manifest=None
report=dict(schema="heptatorch.half47.current2019.complete-execution.v1",status="RUNNING",
 executions=executions,failures=failures,source_sha256=SOURCE,native_sha256=IMAGE,
 build_sha256=BUILD_SHA,functions=2019,units=37,source_files=597,historical_source_files=560,
 original_cases=47,original_native_sessions=47,original_input_values=908216,
 original_numeric_groups=26,original_boundary_cases=16,original_entry_sessions=1,original_allocation_sessions=4,
 original_coordinator_budget_seconds=1200,shared_reference_observations=4066,
 additional_exact_original_controls=10,original_refusal_scope_explicitly_changed_at_ten_requests=True,
 old_dense_only_half_owner_role_has_four_explicit_view_families=True,
 old_missing_reference_argv_interpreter_terminal_receipts_remain_missing=True,
 prior_native_PASS_transferred=False,full_PyTorch_rewrite_complete=False,project_status="HOLD")
def sources():
 for root,key in((REPO,"files"),(Path(stage["historical_repository"]),"historical_files")):
  expected=stage[key];need({str(p.relative_to(root))for p in root.rglob("*")if p.is_file()}==set(expected),"complete frozen source census")
  for name,row in expected.items():need(pin(root/name)==row,"whole source bytes/mode unchanged "+name)
 need(read(SRC/"source-stage.json")==stage_raw,"source-stage receipt unchanged")
 derive=load(REPO/"tests/common2019_half47_successors_v2/derive.py","half47_repeat_complete_derivation")
 for old,new,fn in(("current_runtime_half_fixtures.py","run.py",derive.derive_wrapper),("current_runtime_half_readback.py","readback.py",derive.derive_readback)):
  raw,inverse=fn(read(REPO/"tests"/old))
  need(raw==read(REPO/"tests/common2019_half47_successors_v2"/new)
   and inverse==stage["whole_original_wrapper_and_readback_inverses"][new],"whole original source inverse repeated")
 return dict(source_files=597,historical_source_files=560,whole_source_bytes_modes_and_census_unchanged=True,
             whole_original_wrapper_and_physical_reader_inverses_exact=True,cohort_source=support.source_census())
def phase(label,argv,budget):
 directory=OUT/(label+"-execution");directory.mkdir()
 try:
  with open(os.devnull,"w")as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):
   result=supervisor.execute(argv,directory,budget,cwd=REPO,mirror_stderr=False)
 finally:
  if(directory/"runner.json").is_file():executions[label]=json.loads(read(directory/"runner.json"))
 need(executions.get(label)==result,"complete original outer process receipt")
 for name in("stdout","stderr"):
  raw=read(directory/("runner."+name),result[name+"_sha256"])
  need(len(raw)==result[name+"_bytes"],"whole original outer stream")
 need(result["started"]and result["exit_code"]==0 and result["stdout_EOF"]and result["stderr_EOF"]
  and not result["forced_cleanup"]and not result.get("timed_out")and not result.get("error")
  and not result.get("execution_error")and not result["cleanup_errors"]
  and not result["running_descendants_after_cleanup"]and not result["terminated_process_groups"],"actual clean complete phase: "+label)
 dump(OUT/"driver-report.json",report)
 print(json.dumps(dict(phase=label,status="PASS_PROCESS",stdout_bytes=result["stdout_bytes"],stderr_bytes=result["stderr_bytes"])),flush=True)
 return result
@contextlib.contextmanager
def lease():
 lock=PREFIX/"strict-oracle.lock";need(read(lock)==b"","existing original35 clone lock")
 fd=os.open(lock,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  fcntl.flock(fd,fcntl.LOCK_SH);a=os.fstat(fd)
  need((a.st_dev,a.st_ino)==(2067,37374457),"the actual exact private reader domain")
  yield dict(path=str(lock),device=a.st_dev,inode=a.st_ino,mode="LOCK_SH")
 finally:fcntl.flock(fd,fcntl.LOCK_UN);os.close(fd)
def custody(label):
 path=REPO/"tests/common2019_base270_v1/reference.py"
 read(path,"3a5ff459c59be588b67a2e98ee0d1f963cde534394435762f2bdad3ef51ce954")
 phase(label,[str(PYTHON),"-I","-B",str(path),"--prefix",str(PREFIX),"--manifest",str(MANIFEST),"--output",str(OUT/(label+".json"))],1200)
 r=json.loads(read(OUT/(label+".json")))
 need(r["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"and r["wheel_members"]==12567
  and r["installation_files"]==17482 and r["complete_wheel_member_bytes_and_modes_verified"],"full private reference custody")
 return r
try:
 report["source_before"]=sources()
 _,before_build=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-before.json",before_build)
 with lease()as before_lease:
  report["lease_before"]=before_lease;manifest=read(MANIFEST,"95cb5aed9fb317d633097da6bd03a4a25e2a4c0f53451879f8c08d0acf39a6d3")
  before_private=support.private_census();dump(OUT/"private-inventory-before.json",before_private)
  need(set(before_private)==set(json.loads(manifest))|{"strict-oracle.lock"},"all private files accounted")
  report["reference_before"]=custody("reference-before")
  collector_path=Path("/data/heptatorch-1b03-half47-ten-control-reference-run-v1/report.json")
  collector=json.loads(read(collector_path,P["additional_reference_report_sha256"]))
  need(collector["status"]=="PASS_COMPLETE_PRIVATE_HALF47_TEN_REFERENCE"and not collector["failures"]
   and collector["complete_private_before_after_equal"]and collector["sources_before"]==collector["sources_after"]
   and collector["source_stage_sha256"]==STAGE_SHA,"complete ten-reference custody and current source identity")
  from common2019_half47_successors_v2.reference_reader import read_reference as ten_reference
  from numeric_predicates.run import Inputs as TenInputs
  ten_inputs=TenInputs();extra=ten_reference(REPO,ten_inputs);ten_inputs.recheck()
  need(extra["report_sha256"]==collector["reference"]["report_sha256"]
   and extra["process_sha256"]==collector["reference"]["process_sha256"],"whole exact ten reference rows blobs argv and PID")
  report["ten_actual_reference"]=dict(collector=pin(collector_path),report_sha256=extra["report_sha256"],
   process_sha256=extra["process_sha256"],all_original_ten_input_bytes_and_stages_replayed=True)
  wrapper_path=REPO/"tests/common2019_half47_successors_v2/run.py";wrapper=load(wrapper_path,"half47_actual_transport")
  pure=load(REPO/"tests/common2019_half47_successors_v2/readback.py","half47_original_physical_reader")
  original_inputs=pure.Inputs()
  old_reference=wrapper.bind_reference(REPO,MATERIAL/"original-reference",MATERIAL/"original-source",original_inputs)
  references=[dict(root=REFERENCE/f/"reference",execution=REFERENCE/f/"reference-execution")for f in("half_mul","half_neg","half_addsub","half_div")]
  argv=[sys.executable,"-I","-S","-B",str(wrapper_path)]+wrapper.reader_cli(REPO,BUILD,BUILD_SHA,old_reference,*references)+["--output",str(OUT/"native")]
  phase("native",argv,1200)
  actual=json.loads(read(OUT/"native/report.json"))
  need(actual["status"]=="PASS"and actual["native_children"]==47 and actual["failures"]==[],"all47 original native children")
  capacity=[json.loads(x)for x in read(OUT/"native/capacity-before-child.jsonl").splitlines()]
  need(len(capacity)==47 and all(r["admitted"]and r["available_bytes"]>=r["reserve_bytes"]==10*(1<<30)for r in capacity),"all47 original children had actual complete raw headroom")
  report["capacity_before_each_child"]=capacity
  original=pure.RecordedCase;observed=dict(owners=0,tensors=0,saved=0,weak=0,empty=0,live_nodes=0,maximum_offset=0)
  ranks=set();dtypes=set();ops=set();public=set()
  class BoundedOriginalCase(original):
   def endpoint(self,reference,label):
    result=super().endpoint(reference,label);snapshot=result[0]
    row=offsets.verify_offsets(snapshot)
    observed["owners"]+=1;observed["tensors"]+=row["tensor_rows"];observed["saved"]+=row["saved_rows"]
    observed["weak"]+=row["weak_rows"];observed["empty"]+=int(row["empty_owner"])
    observed["maximum_offset"]=max(observed["maximum_offset"],row["maximum_Tensor_or_Saved_byte_offset"])
    for node in snapshot["nodes"].values():
     need(len(node)==84,"all original descriptor words")
     if not node[38]:continue
     need(0<=node[0]<=4 and node[72]in(0,1,2,3,4,5,6)and node[5]in(0,3,44)and node[25]in(0,1),"actual bounded original low-rank dtype graph/public domain")
     observed["live_nodes"]+=1;ranks.add(node[0]);dtypes.add(node[72]);ops.add(node[5]);public.add(node[25])
    if snapshot["length"]:
     for row in snapshot["tables"]["6"]:
      if row[1]:need(row[4]in(0,1,2,3),"original low-rank Hold roles")
    return result
  pure.RecordedCase=BoundedOriginalCase
  try:
   qualification=pure.qualify_half47(actual,REPO,BUILD,BUILD_SHA,OUT/"native",
    MATERIAL/"original-source",MATERIAL/"original-reference",pure.Inputs(),OUT/"native-execution")
  finally:pure.RecordedCase=original
  need(qualification["status"]=="PASS_PHYSICAL_HALF47"and qualification["cases"]==47
   and qualification["all_physical_inputs_unchanged"]and qualification["complete_snapshot_predicate_calls"]==observed["owners"],"entire original physical reader and every full Owner")
  counts=dict(original_entry_requests=239,retained_refusals=141,accepted_sqrt_successors=2,
   accepted_view_successors=4,accepted_FE_view_successors=2,accepted_detach_successors=2,
   accepted_data_alias_successors=2,actual_alias_version_probes=4,accepted_multiplication_successors=22,
   accepted_negation_successors=2,accepted_addsub_successors=42,accepted_division_successors=22,original_OOM_controls=4)
  need(all(qualification[k]==v for k,v in counts.items()),"all original239 requests with141 retained refusals and98 explicit numerical/view/alias successes")
  domain=dict(schema="heptatorch.half47.current2019.observed-source-domain.v1",**observed,
   ranks=sorted(ranks),dtypes=sorted(dtypes),graph_operations=sorted(ops),public_counts=sorted(public),
   actual_Tensor_kind=1,actual_Tensor_offset_word=4,actual_Saved_kind=5,actual_Saved_offset_word=5,
   Weak_not_counted_as_Saved=True,original_complete_Owner_verifier_executed_first=True,
   source_contract=offsets.source_contract(read(BUILD/"runtime.hepta",SOURCE),read(REPO/"tools/current_runtime/source/runtime.hepta")),
   new_numerical_expected_values_computed=False)
  dump(OUT/"physical-qualification.json",qualification);dump(OUT/"observed-source-domain.json",domain)
  report["gate"]={k:qualification[k]for k in("status","cases","frames","checks","native_child_EOFs","owner_blobs","complete_snapshot_predicate_calls","tensor_public_storage_reconstructions","strict_cold_physical_inputs")}
  report["gate"].update(counts);report["observed_source_domain"]=domain
  report["status"]="PASS_COMPLETE_ORIGINAL_HALF47_EXPLICIT_CURRENT_TEN_COMMON2019"
except BaseException as e:
 report["status"]="FAIL";failures.append(dict(stage="execution",type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
finally:
 try:
  if before_private is not None:
   with lease()as after_lease:
    report["lease_after"]=after_lease;need(after_lease==report["lease_before"],"exact same read-only private domain")
    report["reference_after"]=custody("reference-after")
    after_private=support.private_census();dump(OUT/"private-inventory-after.json",after_private)
    need(after_private==before_private and read(MANIFEST)==manifest,"all17482 installed physical identities remain unchanged")
    report["complete_private_before_after_equal"]=True
  if before_build is not None:
   _,after_build=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-after.json",after_build)
   need(after_build==before_build,"complete actual117 and all source ancestry beforeafter equal")
   report["complete_build_before_after_equal"]=True
  report["source_after"]=sources();need(report["source_after"]==report["source_before"],"all original/current source files unchanged")
 except BaseException as e:
  report["status"]="FAIL";failures.append(dict(stage="final-custody",type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 dump(OUT/"driver-report.json",report)
print(json.dumps(dict(status=report["status"],gate=report.get("gate"),failures=failures),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_COMPLETE_ORIGINAL_HALF47_EXPLICIT_CURRENT_TEN_COMMON2019"else 1)
