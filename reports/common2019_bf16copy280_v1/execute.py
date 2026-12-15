"""Execute original BF16 copy280 with exact current2019 admission and full official custody."""
import ast,contextlib,fcntl,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-current2019-src-v1")
REPO=ROOT/"repository"
OUT=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-current2019-run-v1")
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
PREFIX=Path("/data/heptatorch-1b03-f64-reference-official-numpy-v1/private")
MANIFEST=Path("/data/heptatorch-1b03-f64-reference-official-numpy-target-v3/private-installation-manifest.json")
PIP=Path("/data/heptatorch-1b03-f64-reference-official-numpy-target-v3/official-numpy-install.json")
SNAP=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-installed-snapshot-v1")
PYTHON=PREFIX/"bin/python3.12"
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
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
space=os.statvfs(OUT.parent);assert space.f_bavail*space.f_frsize>=10*(1<<30)
OUT.mkdir(exist_ok=False);(OUT/"driver.py").write_bytes(read(Path(__file__)))
authority=json.loads(read(sys.argv[1],sys.argv[2]));dump(OUT/"prepare-authority.json",authority)
driver_text=read(Path(__file__)).decode()
inverse=driver_text
for edit in reversed(authority["driver_derivation"]["edits"]):
 for offset in reversed(edit["after_offsets"]):
  assert inverse[offset:offset+len(edit["after"])]==edit["after"],"complete driver inverse block"
  inverse=inverse[:offset]+edit["before"]+inverse[offset+len(edit["after"]):]
upstream_path=Path("/home/qian-qi/heptatorch-1b03-index866-current2019-run-v3/driver.py")
upstream=read(upstream_path,"11a1c54ef3ae9332d14993cb0685643fdba35189dd39603085d95aa82e19b4e7").decode()
assert inverse==upstream
def function_text(raw,name):
 lines=raw.splitlines(keepends=True)
 node=next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)and n.name==name)
 return "".join(lines[node.lineno-1:node.end_lineno])
unchanged_functions=["sha","read","pin","dump","load","census","phase","custody"]
for name in unchanged_functions:assert function_text(driver_text,name)==function_text(upstream,name),name
dump(OUT/"driver-source-admission.json",dict(status="PASS_WHOLE_PREDECESSOR_DRIVER_INVERSE_AND_COMPLETE_CUSTODY_FUNCTIONS",
 original_driver=pin(upstream_path),actual_driver=pin(Path(__file__)),whole_source_inverse_exact=True,
 unchanged_functions=unchanged_functions,original_bf16_test_sources_modified=False))
for key in ("preparation","snapshot"):
 state=json.loads(authority[key+"_status"]);streams=json.loads(authority[key+"_streams"])
 assert state["state"]=="succeeded"and state["exit_code"]==0 and state["output_complete"]and state["output_durable"]and state["terminal_publication_confirmed"]
 assert streams["stdout"]["eof"]and streams["stderr"]["eof"]and not streams["stderr"]["text"]
stage_raw=read(ROOT/"derivation.json","c32873f7876a0f0c163fab1caf438274a69d36bc5f8c3a6392b03edc664582b5")
stage=json.loads(stage_raw)
assert stage["status"]=="PASS_COMPLETE_ORIGINAL_BF16COPY280_SOURCE_PREPARATION"and stage["source_files"]==507 and stage["whole_original_bf16_runner_reference_cases_unchanged"]and stage["all_original_dependency_bodies_unchanged"]
read(REPO/"compatibility/pytorch-reference-requirements.txt","cd49cdce73d64b096d08b346f171d13c29fd1c40b40e3845383b05c9ac4a0b89")
snapshot_report_raw=read(SNAP/"report.json","d465361348805847d906e83b7f4a699a8cfe8a0c264731d5c89e4a561620ef79")
snapshot_report=json.loads(snapshot_report_raw)
snapshot_raw=read(SNAP/"snapshot-files.json","6833ea7290359c10c999b35c014112021c186c61925e32c27e93fe6d7b60be7b")
snapshot_expected=json.loads(snapshot_raw)
assert snapshot_report["status"]=="PASS_COMPLETE_ORIGINAL12567_INSTALLED_SNAPSHOT"and len(snapshot_expected)==12567
def sources():
 for name,row in stage["files"].items():assert pin(REPO/name)==row,name
 assert len(stage["files"])==507 and read(ROOT/"derivation.json")==stage_raw
 for name,row in stage["original_files"].items():
  raw=read(REPO/name);assert pin(REPO/name)=={k:row[k]for k in("bytes","sha256","mode")}
  assert hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==row["git_blob_sha1"]
  assert row["git_commit"]=="3bc597535a2ae28accddfaa514e4490d0933196a"
 helper=REPO/"tests/common2019_sum_f32_v1/source_binding.py"
 read(helper,"650cd15ff37432c8ee317e89a5bcda22b9e3073fdbf1794a352833e76345da35")
 relation=load(helper,"bf16copy280_complete_textual_source_inverse")
 restored,proof=relation.restore_canonical(read(BUILD/"runtime.hepta",profile.SOURCE),read)
 assert proof==json.loads(read(ROOT/"complete-source-inverse.json","1ba5dd4b4ae6c46c32101b8874fa6fb9c8912d8de4b0a823c3e4038e4806d2e9"))
 assert proof["whole_inverse_exact"]and proof["whole_forward_roundtrip_exact"]and not proof["runtime_qualification_transferred"]
 return dict(files=507,whole_original13_test_and_dependency_files_exact=True,original_main_and_qualify_unchanged=True,
  all_source_bytes_and_modes_unchanged=True,whole_source_inverse_reexecuted=True,source_relation_only=True,
  sum_observed_domain_or_runtime_qualification_not_transferred=True,source_sha256=profile.SOURCE)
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
process_path=REPO/"tests/current_runtime_process.py"
read(process_path,"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
process=load(process_path,"bf16copy280_original_process")
profile=load(REPO/"tools/current_runtime/qualification.py","bf16copy280_whole_current2019")
executions={};failures=[];private_before=None;manifest_raw=None;build_before=None;snapshot_before=None
lock=(PREFIX/"strict-oracle.lock").open("r+b");locked=False
report=dict(status="RUNNING",schema="heptatorch.bf16copy280.common2019.complete-execution.v1",
 original_cases=280,required_native_sessions=280,additional_protocol_controls=0,
 actual_autograd_cases=0,additional_allocation_recoveries=0,
 source_sha256=profile.SOURCE,native_sha256=profile.IMAGE,build_sha256=BUILD_SHA,
 source_files=507,functions=2019,units=37,executions=executions,failures=failures,
 numerical_expectations_modified=False,original_reference_modified=False,
 original_packet_controls_modified=False,negative_opcode_inputs_only=False,all_original_packet_control_predicates_unchanged=True,original_Owner_predicates_modified=False,
 original_300_second_reference_budget_unchanged=True,local_observed_oracle=False,
 full_pytorch_rewrite_complete=False,complete_PyTorch_contracts_closed=0,project_status="HOLD")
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
def custody(label):
 checker=REPO/"tests/common2019_base270_v1/reference.py"
 read(checker,"3a5ff459c59be588b67a2e98ee0d1f963cde534394435762f2bdad3ef51ce954")
 phase(label,[str(PYTHON),"-I","-B",str(checker),"--prefix",str(PREFIX),"--manifest",str(OUT/"private-source-identity-projection.json"),"--output",str(OUT/(label+".json"))],1200)
 v=json.loads(read(OUT/(label+".json")))
 assert v["status"]=="PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION"and v["wheel_members"]==12567 and v["installation_files"]==17482
 assert v["complete_wheel_member_bytes_and_modes_verified"]and v["all_single_link"]and v["all_private_inodes_unique"]and v["public_installation_not_reused"]
 return v
try:
 report["source_before"]=sources()
 _,build_before=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-before.json",build_before)
 manifest_raw=read(MANIFEST,"1bc42a8aace60150295862f442593fea47e5d136f2f1023e8a4a96efcf372166")
 original_manifest=json.loads(manifest_raw);assert len(original_manifest)==17481
 pip_raw=read(PIP,"32b74c2a7c93f254cff9d252eaefbcfc96466b63691f6b08a843101efe39e742")
 assert read(REPO/"build/pytorch-reference-support-install.json")==pip_raw
 projected={};kinds={}
 for name,row in original_manifest.items():
  origin=row["origin"];kind=origin["kind"];kinds[kind]=kinds.get(kind,0)+1
  if kind=="unchanged-complete-original-private-copy":physical=origin["source"]["physical"]
  elif kind=="actual-official-pip-installed-file-copy":physical=origin["source_identity"]["physical"]
  else:raise AssertionError(("unrecognized original origin",kind))
  projected[name]=dict(**{k:row[k]for k in("bytes","sha256","mode")},source_device=physical["st_dev"],source_inode=physical["st_ino"])
 assert kinds=={"unchanged-complete-original-private-copy":16576,"actual-official-pip-installed-file-copy":905}
 dump(OUT/"private-source-identity-projection.json",projected)
 report["private_manifest_projection"]=dict(original_manifest=pin(MANIFEST),official_numpy_pip_report=pin(PIP),
  projection=pin(OUT/"private-source-identity-projection.json"),files=len(projected),origin_counts=kinds,
  exact_record_bijection=True,original_manifest_modified=False,private_prefix_modified=False)
 fcntl.flock(lock,fcntl.LOCK_EX);locked=True
 private_before=census(PREFIX,original_manifest,True);assert len(private_before)==17482
 dump(OUT/"private-inventory-before.json",private_before)
 snapshot_before=census(REPO/"build/pytorch-reference-installed",snapshot_expected)
 assert snapshot_before==snapshot_expected
 dump(OUT/"installed-snapshot-before.json",snapshot_before)
 report["reference_before"]=custody("reference-before")
 phase("bf16copy280",[sys.executable,"-I","-S","-B",str(REPO/"tests/bf16_copy/run.py"),"--build-directory",str(BUILD),"--expected-build-sha256",BUILD_SHA,"--torch-python",str(PYTHON),"--output",str(OUT/"bf16copy280")],1200)
 actual=json.loads(read(OUT/"bf16copy280/report.json"))
 assert actual["status"]=="PASS"and actual["cases"]==280 and len(actual["results"])==280 and not actual["failures"]
 runner=load(REPO/"tests/bf16_copy/run.py","bf16copy280_independent_original_reader")
 pure=runner.qualify(actual,REPO,BUILD,BUILD_SHA,OUT/"bf16copy280",runner.Inputs())
 assert pure==json.loads(read(OUT/"bf16copy280/physical-qualification.json"))
 report["gate"]=pure
 dump(OUT/"independent-physical-qualification.json",dict(status="PASS_ALL_ORIGINAL280_PHYSICAL_PREDICATES",qualification=pure,native_executed_by_readback=False,Torch_executed_by_readback=False))
 report["status"]="PASS_COMPLETE_ORIGINAL_BF16COPY280_COMMON2019"
except BaseException as e:
 report["status"]="FAIL";failures.append(dict(stage="execution",type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
finally:
 try:
  actual_path=OUT/"bf16copy280/report.json"
  if actual_path.is_file():
   actual=json.loads(read(actual_path));report["actual_original_gate"]={k:actual.get(k)for k in("status","cases","frames","checks","owner_reads","mapping_reads","failures","error","Torch_executed","native_executed","all_inputs_unchanged","full_installation_provenance_verified")}
   report["actual_original_gate"]["native_sessions_completed"]=len(actual.get("results",[]))
  if private_before is not None:
   report["reference_after"]=custody("reference-after")
   private_after=census(PREFIX,original_manifest,True);dump(OUT/"private-inventory-after.json",private_after)
   assert private_after==private_before and read(MANIFEST)==manifest_raw and read(PIP)==pip_raw
   assert json.loads(read(OUT/"private-source-identity-projection.json"))==projected
   report["all17482_private_file_bytes_modes_physical_identities_unchanged"]=True
  if snapshot_before is not None:
   snapshot_after=census(REPO/"build/pytorch-reference-installed",snapshot_expected)
   assert snapshot_after==snapshot_before and read(SNAP/"snapshot-files.json")==snapshot_raw and read(SNAP/"report.json")==snapshot_report_raw
   dump(OUT/"installed-snapshot-after.json",snapshot_after)
   report["all12567_installed_snapshot_files_unchanged"]=True
  if build_before is not None:
   _,build_after=profile.complete_binding(BUILD,read,BUILD_SHA);dump(OUT/"build-after.json",build_after);assert build_after==build_before
   report["all117_build_artifacts_and_all_source_ancestry_unchanged"]=True
  report["source_after"]=sources();assert report.get("source_before")==report["source_after"]
 except BaseException as e:
  report["status"]="FAIL";failures.append(dict(stage="final-custody",type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
 finally:
  if locked:fcntl.flock(lock,fcntl.LOCK_UN)
  lock.close()
 dump(OUT/"driver-report.json",report)
print(json.dumps(dict(status=report["status"],failures=failures,gate=report.get("gate"),actual_original_gate=report.get("actual_original_gate")),sort_keys=True),flush=True)
raise SystemExit(0 if report["status"]=="PASS_COMPLETE_ORIGINAL_BF16COPY280_COMMON2019"else 1)
