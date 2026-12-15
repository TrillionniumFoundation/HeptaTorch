"""Run each complete original Half gate against one fully bound current2019 image.
The original shared reference remains immutable; this wrapper never runs Torch.
"""
import ast,contextlib,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-half264-12-current2019-src-v1")
REPO=ROOT/"repository"
REFERENCE=ROOT/"shared-reference"
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
SOURCE_SHA="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE_SHA="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
UPSTREAM=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-driver.py")
GROUP=sys.argv[1]
assert GROUP in ("half_logical264","half_transactions12")
OUT=Path("/home/qian-qi/heptatorch-1b03-"+GROUP+"-current2019-run-v2")
def sha(b):return hashlib.sha256(b).hexdigest()

def read(p,expected=None):
 p=Path(p);a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),str(p)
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

def census(prefix,expected,lock=False):
 files={};inodes=set()
 for p in sorted(prefix.rglob("*")):
  s=p.lstat()
  if stat.S_ISDIR(s.st_mode):assert not p.is_symlink();continue
  assert stat.S_ISREG(s.st_mode)and s.st_nlink==1 and not p.is_symlink(),str(p)
  inode=(s.st_dev,s.st_ino);assert inode not in inodes;inodes.add(inode)
  name=p.relative_to(prefix).as_posix();r=pin(p)
  wanted=expected[name]if name in expected else dict(bytes=0,sha256=sha(b""),mode=420)
  assert {k:wanted[k]for k in("bytes","sha256","mode")}==r,name
  files[name]=dict(**r,device=s.st_dev,inode=s.st_ino,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
 assert set(files)==set(expected)|({"strict-oracle.lock"}if lock else set())
 return files

def phase(label,argv,budget):
 d=OUT/(label+"-execution");d.mkdir();r=None
 try:
  with open(os.devnull,"w")as quiet,contextlib.redirect_stdout(quiet),contextlib.redirect_stderr(quiet):
   r=process.execute(argv,d,budget,cwd=REPO,mirror_stderr=False)
 finally:
  if(d/"runner.json").is_file():executions[label]=json.loads(read(d/"runner.json"))
 assert r is not None and executions.get(label)==r,label
 for ch in("stdout","stderr"):
  b=read(d/("runner."+ch),r[ch+"_sha256"]);assert len(b)==r[ch+"_bytes"]
 assert r["started"]and r["exit_code"]==0 and r["stdout_EOF"]and r["stderr_EOF"]and not r["forced_cleanup"]and not r.get("timed_out")and not r["cleanup_errors"]and not r["running_descendants_after_cleanup"]and not r["terminated_process_groups"],label
 dump(OUT/"driver-report.json",report)
 print(json.dumps(dict(phase=label,status="PASS_PROCESS",stdout_bytes=r["stdout_bytes"],stderr_bytes=r["stderr_bytes"])),flush=True)
 return r

def function_text(raw,name):
 lines=raw.splitlines(keepends=True)
 node=next(x for x in ast.parse(raw).body if isinstance(x,ast.FunctionDef)and x.name==name)
 return "".join(lines[node.lineno-1:node.end_lineno])
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
os.umask(0o022)
space=os.statvfs(OUT.parent);assert space.f_bavail*space.f_frsize>=10*(1<<30)
OUT.mkdir(exist_ok=False);driver_raw=read(Path(__file__));(OUT/"driver.py").write_bytes(driver_raw)
authority_raw=read(sys.argv[2],sys.argv[3]);authority=json.loads(authority_raw);(OUT/"prepare-authority.json").write_bytes(authority_raw)
def unwrap(value):
 assert not value.get("isError")
 return value.get("structuredContent")or json.loads(next(x["text"]for x in value["content"]if x["type"]=="text"))
state=unwrap(authority["preparation_status"]);streams=unwrap(authority["preparation_streams"])
assert state["job_id"]=="1a27b50ddf0-10ced-1e6db"and state["state"]=="succeeded"and state["exit_code"]==0
assert state["output_complete"]and state["output_durable"]and state["terminal_publication_confirmed"]and not state["timed_out"]and not state["cancelled"]
assert streams["stdout"]["eof"]and streams["stderr"]["eof"]and len(streams["stdout"]["text"].encode())==374 and streams["stderr"]["text"]==""
assert state["log_bytes"]["stdout"]==dict(seen=374,stored=374)and state["log_bytes"]["stderr"]==dict(seen=0,stored=0)
upstream=read(UPSTREAM,"19f8024a056d7e4663aaf623f4ae8e4ae79911d743835ffca5a18812e1b8eef2").decode()
helper_names=("sha","read","pin","dump","load","census","phase")
for name in helper_names:assert function_text(driver_raw.decode(),name)==function_text(upstream,name),name
dump(OUT/"wrapper-source-admission.json",dict(
 status="PASS_EXACT_ORIGINAL_HALF_SOURCES_AND_UNCHANGED_PHYSICAL_READ_AND_PROCESS_HELPERS",
 actual_driver=pin(Path(__file__)),upstream_driver=pin(UPSTREAM),unchanged_helper_functions=list(helper_names),
 numerical_or_Owner_test_sources_modified=False,original_runner_and_qualify_modified=False,
 private_installation_accessed=False,Torch_execution_added=False,whole_driver_inverse_claimed=False))
stage_raw=read(ROOT/"derivation.json","cd23bab6111cf3595c1609cd26bfbac03eacc5b5350ffe4b9e82ef5d5104ce6d");stage=json.loads(stage_raw)
assert stage["status"]=="PASS_COMPLETE_ORIGINAL_HALF264_AND_TRANSACTION12_SOURCE_AND_SHARED_REFERENCE"and stage["source_files"]==len(stage["files"])==518
assert stage["all_four_original_module_bytes_unchanged"]and stage["original_shared_reference_reused_exactly"]and stage["original_reference_members"]==375
reference_census_raw=read(ROOT/"shared-reference-files.json",stage["shared_reference_files"]["sha256"]);reference_expected=json.loads(reference_census_raw)
assert len(reference_expected)==375
budget_path=REPO/"tests/common2019_half264_12_v1/original_coordinator.py"
budget_raw=read(budget_path,stage["original_budget_source"]["sha256"])
budget_assignment=next(x for x in ast.parse(budget_raw).body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id=="SUITE_TIMEOUT_SECONDS"for t in x.targets))
budgets=ast.literal_eval(budget_assignment.value)
assert {g:budgets[g]for g in ("half_logical264","half_transactions12")}=={"half_logical264":1200,"half_transactions12":600}==stage["original_budgets"]
CASES=stage["original_cases"][GROUP];SESSIONS=stage["original_native_sessions"][GROUP]
assert (CASES,SESSIONS,budgets[GROUP])==((264,272,1200)if GROUP=="half_logical264"else(12,12,600))
process_path=REPO/"tests/current_runtime_process.py"
read(process_path,"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
process=load(process_path,"half264_12_original_process")
read(REPO/"tools/current_runtime/qualification.py","566dddd2c038a5228df44a034211c61a59012a8094dd091e03c3a298f43ed640")
profile=load(REPO/"tools/current_runtime/qualification.py","half264_12_current2019_profile")
assert profile.SOURCE==SOURCE_SHA and profile.IMAGE==IMAGE_SHA
runner=load(REPO/"tests/half_logical/run.py","half264_12_unchanged_original_runner")
executions={};failures=[];build_before=None;reference_before=None;reference_inputs_before=None
report=dict(status="RUNNING",schema="heptatorch.half264-12.complete-original-current2019-execution.v1",
 group=GROUP,cases=CASES,required_native_sessions=SESSIONS,
 original_suite_timeout_seconds=budgets[GROUP],actual_suite_timeout_seconds=budgets[GROUP],
 reference_sha256=runner.reference.REPORT,reference_source_commit=runner.reference.COMMIT,
 shared_reference_members=375,shared_reference_directory=str(REFERENCE),source_files=518,
 source_sha256=SOURCE_SHA,native_sha256=IMAGE_SHA,build_sha256=BUILD_SHA,functions=2019,units=37,
 reference_executed_now=False,original_actual_Torch_reference_reused_unchanged=True,private_prefix_accessed=False,
 numerical_expectations_modified=False,original_packet_controls_modified=False,original_Owner_predicates_modified=False,
 invalid_opcode_inputs_modified=False,historical_refusal12_rewritten=False,
 runtime_qualification_transferred=False,new_complete_Owner_verifier_claimed=False,
 additional_finite_offset_domain_scan_executed=False,executions=executions,failures=failures,
 complete_PyTorch_contracts_closed=0,full_pytorch_rewrite_complete=False,project_status="HOLD")
def sources():
 for name,row in stage["files"].items():assert pin(REPO/name)==row,name
 assert len(stage["files"])==518 and read(ROOT/"derivation.json")==stage_raw
 for name,row in stage["original_files"].items():
  b=read(REPO/name);assert pin(REPO/name)=={k:row[k]for k in ("bytes","sha256","mode")}
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"]
  assert row["git_commit"]=="3bc597535a2ae28accddfaa514e4490d0933196a"
 for name,row in stage["reference_package"].items():
  b=read(REPO/name);assert pin(REPO/name)=={k:row[k]for k in ("bytes","sha256","mode")}
  assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["git_blob_sha1"]
 relation_path=REPO/"tests/common2019_sum_f32_v1/source_binding.py"
 read(relation_path,"650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35")
 relation=load(relation_path,"half264_12_full_textual_source_inverse")
 actual=read(BUILD/"runtime.hepta",SOURCE_SHA);historical,proof=relation.restore_canonical(actual,read)
 assert proof==json.loads(read(ROOT/"complete-source-inverse.json",stage["whole_current2019_to800_inverse"]["sha256"]))
 assert proof["whole_inverse_exact"]and proof["whole_forward_roundtrip_exact"]and not proof["runtime_qualification_transferred"]
 assert historical==read(ROOT/"historical800.hepta",stage["historical800_source"]["sha256"])
 role=load(REPO/"tests/common2019_saved_domain_v1/offsets.py","half264_12_source_role_contract")
 assert role.source_contract(actual,historical)==json.loads(read(ROOT/"source-role-contract.json",stage["source_role_contract"]["sha256"]))
 return dict(files=518,all_four_original_modules_whole_bytes_unchanged=True,nine_original_reference_package_files_exact=True,
 whole_current2019_to800_source_inverse_reexecuted=True,source_relation_only=True,other_suites_runtime_qualification_transferred=False,
 source_sha256=SOURCE_SHA,all_source_bytes_and_modes_unchanged=True)
def reference_check(label):
 inventory=census(REFERENCE,reference_expected)
 inputs=runner.Inputs();fixed=runner.reference.read(REPO,REFERENCE,inputs.bind)
 assert len(fixed["report"]["rows"])==264 and fixed["report"]["accepted"]==222 and fixed["report"]["observed_errors"]==42
 assert len(runner.native.recipes(fixed,GROUP))==SESSIONS
 inputs.recheck()
 dump(OUT/(label+"-inventory.json"),inventory);dump(OUT/(label+"-inputs.json"),inputs.records)
 return inventory,inputs.records
try:
 report["source_before"]=sources()
 _,build_before=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-before.json",build_before)
 reference_before,reference_inputs_before=reference_check("reference-before")
 phase(GROUP,[sys.executable,"-I","-S","-B",str(REPO/"tests/half_logical/run.py"),
 "--build-directory",str(BUILD),"--expected-build-sha256",BUILD_SHA,"--output",str(OUT/GROUP),
 "--group",GROUP,"--reference-directory",str(REFERENCE)],budgets[GROUP])
 actual=json.loads(read(OUT/GROUP/"report.json"))
 assert actual["status"]=="PASS"and actual["cases"]==CASES and actual["group"]==GROUP and not actual["failures"]and len(actual["results"])==SESSIONS
 pure_inputs=runner.Inputs();pure=runner.qualify(actual,REPO,BUILD,BUILD_SHA,OUT/GROUP,pure_inputs)
 pure_inputs.recheck()
 assert pure==json.loads(read(OUT/GROUP/"physical-qualification.json"))
 assert pure["cases"]==CASES and pure["native_sessions"]==SESSIONS and pure["physical_replay"]and not pure["native_executed_by_qualifier"]and not pure["Torch_executed_by_qualifier"]
 assert pure["additional_packet_controls"]==(52 if GROUP=="half_logical264"else 0)
 assert pure["additional_allocation_recoveries"]==(6 if GROUP=="half_logical264"else 0)
 assert pure["mapping_snapshots"]==(12 if GROUP=="half_transactions12"else 0)
 dump(OUT/"independent-physical-qualification.json",dict(status="PASS_ALL_COMPLETE_ORIGINAL_PHYSICAL_PREDICATES",
 qualification=pure,native_executed_by_readback=False,Torch_executed_by_readback=False,inputs=pure_inputs.records))
 report["gate"]=pure;report["independent_pure_inputs_consumed"]=len(pure_inputs.records)
 report["status"]="PASS_COMPLETE_ORIGINAL_"+GROUP.upper()+"_COMMON2019"
except BaseException as e:
 report["status"]="FAIL";failures.append(dict(stage="execution",type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
finally:
 try:
  p=OUT/GROUP/"report.json"
  if p.is_file():
   actual=json.loads(read(p));report["actual_original_gate"]={k:actual.get(k)for k in ("status","cases","frames","checks","owner_reads","mapping_reads","failures","error","Torch_executed","native_executed","all_inputs_unchanged","elapsed_seconds")}
   report["actual_original_gate"]["native_sessions_completed"]=len(actual.get("results",[]))
  if reference_before is not None:
   reference_after,reference_inputs_after=reference_check("reference-after")
   assert reference_before==reference_after and reference_inputs_before==reference_inputs_after
   assert read(ROOT/"shared-reference-files.json")==reference_census_raw
   report["all375_reference_member_bytes_modes_and_physical_identities_unchanged"]=True
   report["full_original_shared_reference_reader_before_and_after"]=True
  if build_before is not None:
   _,build_after=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-after.json",build_after);assert build_after==build_before
   report["all117_build_artifacts_and_all_original_ancestry_unchanged"]=True
  report["source_after"]=sources();assert report.get("source_before")==report["source_after"]
 except BaseException as e:
  report["status"]="FAIL";failures.append(dict(stage="final-binding",type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 dump(OUT/"driver-report.json",report)
print(json.dumps(dict(status=report["status"],group=GROUP,failures=failures,gate=report.get("gate"),actual_original_gate=report.get("actual_original_gate")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_COMPLETE_ORIGINAL_"+GROUP.upper()+"_COMMON2019"else 1)
