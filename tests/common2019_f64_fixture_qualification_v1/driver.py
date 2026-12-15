"""Execute and independently replay every original F64_48 case on the exact current2019 image."""
import fcntl,hashlib,json,os,shutil,stat,sys,time,traceback,types
from pathlib import Path
REPOSITORY=Path("/home/qian-qi/heptatorch-1b03-f6448-current2019-src-v5/repository")
STAGE=REPOSITORY.parent/"source-stage.json"
STAGE_SHA="064c2ff3d1a96d0eedfafa15a733827c1f1731e6ef97eab0129ed5c58d3fac8e"
BUILD=Path("/home/qian-qi/heptatorch-1b03-typed-vjp-src/common216-v2-b/native")
SOURCE="0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
IMAGE="babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
BUILD_SHA="1d921763bdf6b848bfb155420547b9466716cfdf7dadbab2a726f1d9b5f9dbae"
PREFLIGHT=Path("/home/qian-qi/heptatorch-1b03-f6448-current2019-preflight-v4/report.json")
PREFLIGHT_SHA="28554387e6193f65223a55d60ce088e3033bb873ed0514473a98401b85fe65df"
PREREQUISITE=Path("/home/qian-qi/heptatorch-1b03-f6448-view-prerequisite-v1/readback")
PRIVATE=Path("/data/heptatorch-1b03-f64-reference-official-numpy-v1/private")
PRIVATE_MANIFEST=Path("/data/heptatorch-1b03-f64-reference-official-numpy-target-v3/private-installation-manifest.json")
PRIVATE_SHA="1bc42a8aace60150295862f442593fea47e5d136f2f1023e8a4a96efcf372166"
READER=Path("/home/qian-qi/heptatorch-1b03-f6448-frozen-source-review-v1/original110")
REFERENCE=Path("/home/qian-qi/heptatorch-1b03-f6448-original-reference-v1/restore-v1/original190")
REFERENCE_SHA="b1dafeed270b4dd226c349dece9d7f6213c2dabd34681685d97ec13c068e9b11"
WIDE=Path("/home/qian-qi/heptatorch-1b03-half-shared-reference-run-v1/wide_neg")
ARITHMETIC=Path("/home/qian-qi/heptatorch-1b03-public2541-current2019-run-v2")
VIEW=Path("/data/heptatorch-1b03-originalf64view-run-v3/original")
SUPERVISOR_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
PHYSICAL_KEYS=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")
def require(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):
 with Path(path).open("x")as stream:
  json.dump(value,stream,sort_keys=True,indent=2,allow_nan=False);stream.write("\n")
def stable(path):
 path=Path(path);require(path.is_absolute(),"explicit absolute input")
 a=path.lstat();require(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"ordinary one-link complete input: "+str(path))
 h=hashlib.sha256();n=0
 with path.open("rb")as stream:
  for chunk in iter(lambda:stream.read(1024*1024),b""):n+=len(chunk);h.update(chunk)
 b=path.lstat();require(n==a.st_size and all(getattr(a,k)==getattr(b,k)for k in PHYSICAL_KEYS),"stable full read: "+str(path))
 return dict(bytes=n,sha256=h.hexdigest(),mode=stat.S_IMODE(a.st_mode),
  physical={k:getattr(a,k)for k in PHYSICAL_KEYS})
def census(root):
 root=Path(root);rows=set()
 for folder,dirs,files in os.walk(root,followlinks=False):
  for name in dirs:require(not(Path(folder)/name).is_symlink(),"no directory symlinks")
  for name in files:
   p=Path(folder)/name;require(not p.is_symlink(),"no file symlinks");rows.add(p.relative_to(root).as_posix())
 return rows
def load_source(path,name,record,pin=None):
 path=Path(path);row=record(path)
 require(pin is None or row["sha256"]==pin,"fixed complete source "+name)
 raw=path.read_bytes();require(sha(raw)==row["sha256"],"source read equals bound whole bytes")
 module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__);return module
def check_execution(directory,argv,budget,record):
 receipt=json.loads((directory/"runner.json").read_bytes())
 require(receipt["argv"]==argv and receipt["timeout_seconds"]==budget and receipt["started"]is True
  and receipt["exit_code"]==0 and receipt["stdout_EOF"]is True and receipt["stderr_EOF"]is True
  and receipt["forced_cleanup"]is False and type(receipt["pid"])is int and receipt["pid"]>0,"complete successful original process and EOF")
 for key in("timed_out","execution_error","error","cleanup_errors","running_descendants_after_cleanup","terminated_process_groups"):
  require(not receipt.get(key),"original process error: "+key)
 for name in("stdout","stderr"):
  row=record(directory/("runner."+name))
  require(row["bytes"]==receipt[name+"_bytes"]and row["sha256"]==receipt[name+"_sha256"],"entire original process stream")
  if name=="stderr":require(row["bytes"]==0,"original successful stderr empty")
 record(directory/"runner.json");return receipt
def main():
 require(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated interpreter with all assertions enabled")
 output=Path(sys.argv[1]).absolute();require(not output.exists()and output.parent.is_dir(),"fresh explicit qualification output")
 free=shutil.disk_usage(output.parent).free;require(free>=8*1024**3,"6GiB complete output budget plus2GiB reserve on actual output filesystem")
 output.mkdir();started=time.monotonic();records={};lock=None;private_names=None;source=None
 report=dict(schema="heptatorch.current2019.original-f64-48.qualification.v1",status="FAIL",
  full_project_status="HOLD",native_executed=False,Torch_executed=False,compiler_executed=False,
  original_suite_timeout_seconds=1200,all_original33_numeric_12_boundary_1_entry_2_allocation_preserved=True,
  original48_input_values=1798174,original_failed_attempts_relabelled=False,
  original1124_prerequisite_is_not_an_additional_original35_group=True,
  output_budget_bytes=6*1024**3,reserve_bytes=2*1024**3,output_filesystem_free_before=free,
  source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=BUILD_SHA)
 def record(path,expected=None):
  path=Path(path);row=stable(path)
  if expected:
   for key in("bytes","sha256","mode"):
    if key in expected:require(row[key]==expected[key],"exact expected "+key+": "+str(path))
   if "git_blob_sha1"in expected:
    raw=path.read_bytes();require(len(raw)==row["bytes"]and sha(raw)==row["sha256"],"same complete staged source bytes")
    require(hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()==expected["git_blob_sha1"],"actual staged Git blob")
  require(str(path)not in records or records[str(path)]==row,"same physical input on repeated read: "+str(path))
  records[str(path)]=row;return row
 def read_json(path,pin=None):
  row=record(path);require(pin is None or row["sha256"]==pin,"whole fixed JSON bytes")
  raw=Path(path).read_bytes();require(sha(raw)==row["sha256"],"same JSON bytes after binding");return json.loads(raw)
 try:
  record(Path(__file__).resolve());record(Path(sys.executable).resolve())
  lock_path=PRIVATE/"strict-oracle.lock"
  require(record(lock_path)["bytes"]==0,"same existing empty private lock")
  lock=lock_path.open("r+b");fcntl.flock(lock,fcntl.LOCK_SH)
  require(lock.fileno()>=0 and os.fstat(lock.fileno()).st_ino==records[str(lock_path)]["physical"]["st_ino"],"same private lock inode")
  source=read_json(STAGE,STAGE_SHA)
  require(source["repository"]==str(REPOSITORY)and len(source["files"])==611 and len(source["historical_files"])==560,"complete current611 and historical560 source populations")
  for key,root in(("files",REPOSITORY),("historical_files",Path(source["historical_repository"]))):
   require(census(root)==set(source[key]),"entire actual source directory census")
   for relative,expected in source[key].items():record(root/relative,expected)
  prepared=read_json(PREFLIGHT,PREFLIGHT_SHA)
  require(prepared["status"]=="PREPARED_NOT_RUN"and prepared["native_executed"]is False and prepared["failures"]==[]
   and prepared["source_sha256"]==SOURCE and prepared["native_sha256"]==IMAGE
   and prepared["actual_build_sha256"]==BUILD_SHA and prepared["all_inputs_unchanged"]is True,"actual same-source complete preflight")
  for path,row in prepared["inputs"].items():record(Path(path),row)
  need=read_json(PREREQUISITE/"report.json","98bf28e1d6591922f1ef6566a891bd4e8bf59665040fbf283c3722fed40ebfcd")
  require(need["status"]=="PASS_SAME2019_COMPLETE1124_1175_VIEW_PREREQUISITE"
   and need["source_sha256"]==SOURCE and need["native_sha256"]==IMAGE and need["actual_build_sha256"]==BUILD_SHA
   and need["physical_sessions"]==1175 and need["tensor_cases"]==1124
   and need["complete_original1175_replayed"]is True and need["exact_original_physical_result_equal"]is True
   and need["original_complete_current117_build_and_source_admission_executed"]is True
   and need["all11_original_reference_provenance_checks_recomputed"]is True,"full same-image original view prerequisite actually replayed")
  pnames=census(PREREQUISITE)
  for relative in sorted(pnames):record(PREREQUISITE/relative)
  prior=read_json(PREREQUISITE/"inputs.json","e821e6bca2805fa91bdd4e0a8e5626d8446f1becf1daf2804f43b98dd980af3a")
  require(len(prior)==44291 and prior==read_json(PREREQUISITE/"final-inputs.json"),"all44291 actual prerequisite inputs and original after recheck")
  for path,row in prior.items():record(Path(path),row)
  for path,row in read_json(PREREQUISITE/"fixed-inputs.json").items():
   got=record(Path(path),row);require(got["physical"]==row["identity"],"prerequisite fixed physical identity retained")
  private=read_json(PRIVATE_MANIFEST,PRIVATE_SHA);require(len(private)==17481,"original private manifest exact17481")
  private_names=set(private)|{"strict-oracle.lock"};require(census(PRIVATE)==private_names,"all17482 actual private entities")
  for relative,row in private.items():record(PRIVATE/relative,row)
  record(BUILD/"runtime.hepta",{"sha256":SOURCE});record(BUILD/"heptatorch",{"sha256":IMAGE});record(BUILD/"build.json",{"sha256":BUILD_SHA})
  report["same_view_prerequisite_full_input_files"]=len(prior);report["private_files"]=len(private_names)
  report["all_before_inputs"]=len(records);dump(output/"before-inputs.json",records)
  supervisor=load_source(REPOSITORY/"tests/current_runtime_process.py","f6448_exact_original_supervisor",record,SUPERVISOR_SHA)
  fixture=load_source(REPOSITORY/"tests/current_runtime_f64_fixtures.py","f6448_exact_original_cli",record,
   "16fc0df715400049a09cd38a00122d1f0eeb40c2a0fa5b74467dc281100d61b9")
  original_cli=fixture.reader_cli
  cli=types.FunctionType(original_cli.__code__,dict(original_cli.__globals__,CURRENT_SOURCE=SOURCE,CURRENT_IMAGE=IMAGE),
   original_cli.__name__,original_cli.__defaults__,original_cli.__closure__)
  cli.__kwdefaults__=original_cli.__kwdefaults__
  require(cli.__code__ is original_cli.__code__ and cli.__closure__ is original_cli.__closure__,"whole original CLI code and closure")
  references=(dict(source=READER,report=REFERENCE/"report.json"),
   dict(root=WIDE/"reference",execution=WIDE/"reference-execution"),
   dict(root=ARITHMETIC/"reference",execution=ARITHMETIC/"reference-execution"),
   dict(root=VIEW/"reference",execution=VIEW/"reference-execution"))
  native=output/"native";execution=output/"native-execution";execution.mkdir()
  python=Path(sys.executable).resolve(strict=True);observer=record(python)
  command=[str(python),"-I","-S","-B",str(REPOSITORY/"tests/common2019_f64_fixture_v1/run.py")]
  command+=cli(REPOSITORY,BUILD,BUILD_SHA,*references)+["--output",str(native)]
  intent=dict(argv=command,observer_python=dict(path=str(python),**{k:observer[k]for k in("bytes","sha256","mode")}))
  dump(execution/"intent.json",intent);record(execution/"intent.json")
  report["exact_original_cli_code_and_closure_preserved"]=True
  report["native_argv"]=command;dump(output/"execution-request.json",dict(argv=command,cwd=str(REPOSITORY),timeout_seconds=1200))
  actual=supervisor.execute(command,execution,1200,cwd=REPOSITORY)
  report["native_executed"]=actual["started"];report["native_receipt"]=actual
  require(check_execution(execution,command,1200,record)==actual,"entire native execution receipt unchanged")
  observed=read_json(native/"report.json")
  require(observed["status"]=="PASS"and observed["native_executed"]is True and observed["failures"]==[]
   and observed["all_inputs_unchanged"]is True and observed["native_children"]==48,
   "every original48 native child passed without omissions")
  require([len(observed[k])for k in("numeric_groups","boundary_cases","entry_groups","allocation_controls")]==[33,12,1,2],
   "complete original48 categorical population")
  require(observed["source_sha256"]==SOURCE and observed["native_sha256"]==IMAGE and observed["actual_build_sha256"]==BUILD_SHA,
   "same exact current2019 native subject")
  for path,row in observed["inputs"].items():record(Path(path),row)
  native_names=census(native)
  for relative in sorted(native_names):record(native/relative)
  dump(output/"native-census.json",sorted(native_names));report["native_raw_files"]=len(native_names)
  pure=output/"physical-execution";pure.mkdir()
  physical=output/"physical-readback.json"
  physical_command=[str(python),"-I","-S","-B",str(REPOSITORY/"tests/common2019_f64_fixture_v1/readback.py"),
   "--repository",str(REPOSITORY),"--build-directory",str(BUILD),"--expected-build-sha256",BUILD_SHA,
   "--directory",str(native),"--reader-directory",str(READER),"--reference-directory",str(REFERENCE),
   "--execution-directory",str(execution),"--output",str(physical)]
  dump(pure/"intent.json",dict(argv=physical_command,observer_python=intent["observer_python"]));record(pure/"intent.json")
  # The original physical qualifier was an inline coordinator call. This additional
  # independent process has a3600-second outer safety budget; native remains1200.
  actual_pure=supervisor.execute(physical_command,pure,3600,cwd=REPOSITORY)
  report["physical_receipt"]=actual_pure
  require(check_execution(pure,physical_command,3600,record)==actual_pure,"entire physical replay execution receipt unchanged")
  proof=read_json(physical)
  require(proof["status"]=="PASS_PHYSICAL_F64_48"and proof["cases"]==48 and proof["original_counts"]==dict(numeric=33,boundary=12,entry=1,allocation=2)
   and proof["original_input_values"]==1798174 and proof["original_refusal_recipes"]==87 and proof["native_child_EOFs"]==96
   and proof["all_physical_inputs_unchanged"]is True and proof["source_sha256"]==SOURCE and proof["native_sha256"]==IMAGE
   and proof["actual_build_sha256"]==BUILD_SHA and proof["original_recipe_code_preserved"]is True,
   "complete independent original48 numeric/Owner/lifetime/transport/resource replay")
  for path,row in proof["physical_inputs"].items():record(Path(path),row)
  require(census(native)==native_names,"entire native evidence census unchanged through replay")
  report.update(status="PASS_CURRENT2019_ORIGINAL_F64_48",cases=48,
   original_counts=proof["original_counts"],frames=proof["frames"],checks=proof["checks"],
   exact_non_nan=proof["exact_non_nan"],nan_classification=proof["nan_classification"],
   owner_blobs=proof["owner_blobs"],original_OOM_controls=2,
   complete_independent_physical_replay=True,native_child_EOFs=96,
   physical_result_sha256=records[str(physical)]["sha256"],
   native_report_sha256=records[str(native/"report.json")]["sha256"],
   same_image_original1124_1175_full_prerequisite_retained=True)
 except BaseException as error:
  report["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
 finally:
  try:
   before=dict(records)
   for path,row in before.items():require(stable(Path(path))==row,"full final physical input recheck: "+path)
   require(records==before,"complete original input population retained")
   if source is not None:
    for key,root in(("files",REPOSITORY),("historical_files",Path(source["historical_repository"]))):
     require(census(root)==set(source[key]),"final source directory exact census")
   if private_names is not None:require(census(PRIVATE)==private_names,"final all17482 private census")
   report["all_inputs_unchanged"]=True;dump(output/"after-inputs.json",records)
  except BaseException as error:
   report["status"]="FAIL";report["after_error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
  if lock is not None:fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
  dump(output/"complete-inputs.json",records);report["input_files"]=len(records)
  report["elapsed_seconds"]=time.monotonic()-started
  report["output_filesystem_free_after"]=shutil.disk_usage(output.parent).free
  dump(output/"report.json",report)
 print(json.dumps({k:report.get(k)for k in("status","cases","frames","checks","native_executed","input_files","error","after_error")},sort_keys=True),flush=True)
 return 0 if report["status"]=="PASS_CURRENT2019_ORIGINAL_F64_48"else 1
if __name__=="__main__":raise SystemExit(main())
