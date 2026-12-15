import fcntl,hashlib,json,os,stat,sys,time,traceback,types
from pathlib import Path
SOURCE=Path("/data/heptatorch-1b03-f64-view-common2019-official-numpy-src-v2")
PREFIX=Path("/data/heptatorch-1b03-f64-reference-official-numpy-v1/private")
RECOVERY=Path("/data/heptatorch-1b03-f64-reference-official-numpy-target-v3")
OUT=Path("/data/heptatorch-1b03-f64-official-numpy-prepare-v2")
MANIFEST_SHA="1bc42a8aace60150295862f442593fea47e5d136f2f1023e8a4a96efcf372166"
DRIVER_SHA="bc1342b79326a78643f4161595ffb157e79e2e93629a63c6bc77972aa5e8e2b4"
SUPERVISOR_SHA="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
def need(ok,message):
 if not ok:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def dump(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load_module(path,name,expected):
 raw=path.read_bytes();need(sha(raw)==expected,"complete fixed producer")
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
OUT.mkdir(exist_ok=False);(OUT/"processes").mkdir()
report=dict(status="FAIL",native_executed=False,Torch_executed=False,original_gate_executed=False)
before=None;lock=(PREFIX/"strict-oracle.lock").open("r+b")
try:
 recovery=json.loads((RECOVERY/"report.json").read_bytes())
 need(recovery["status"]=="PASS_INDEPENDENT_OFFICIAL_NUMPY_INSTALL_COPY_AND_FULL_PREFIX_CUSTODY"
      and recovery["pip_process"]["exit_code"]==0 and recovery["complete_shared_private_before_after_equal"]
      and recovery["new_manifest"]["sha256"]==MANIFEST_SHA and recovery["derived_driver_sha256"]==DRIVER_SHA,
      "actual complete genuine-official-NumPy recovery")
 driver=load_module(SOURCE/"tests/common2019_originalf64view_official_numpy_v2/driver.py","f64_prepare_new_driver",DRIVER_SHA)
 manifest_raw=(RECOVERY/"private-installation-manifest.json").read_bytes()
 need(sha(manifest_raw)==MANIFEST_SHA,"complete new physical-copy provenance")
 manifest=json.loads(manifest_raw);need(len(manifest)==17481,"complete new member population")
 def inventory():
  paths={str(p.relative_to(PREFIX)):p for p in PREFIX.rglob("*") if p.is_file() or p.is_symlink()}
  need(set(paths)==set(manifest)|{"strict-oracle.lock"},"whole current private census")
  result={}
  for name,p in sorted(paths.items()):
   row=driver.stable(p)
   expected=manifest[name] if name!="strict-oracle.lock" else dict(bytes=0,sha256=sha(b""),mode=420)
   need({k:row[k]for k in ("bytes","sha256","mode")}=={k:expected[k]for k in ("bytes","sha256","mode")},"entire current private byte identity")
   result[name]=row
  return result
 fcntl.flock(lock,fcntl.LOCK_EX)
 before=inventory();dump(OUT/"private-before.json",before)
 S=load_module(SOURCE/"tests/current_runtime_process.py","f64_prepare_exact_supervisor",SUPERVISOR_SHA)
 argv=[str(PREFIX/"bin/python3.12"),"-B",str(SOURCE/"tests/pinned_reference_custody.py"),"--prepare-installed","--repository",str(SOURCE),"--wheel",str(SOURCE/"build/pytorch-reference-wheel.whl")]
 dump(OUT/"processes/request.json",dict(argv=argv,cwd=str(SOURCE),timeout_seconds=1200,environment=dict(PATH=os.defpath,LANG="C.UTF-8",LC_ALL="C.UTF-8")))
 receipt=S.execute(argv,OUT/"processes",1200,cwd=SOURCE,mirror_stderr=False)
 dump(OUT/"processes/process.json",receipt)
 need(receipt["argv"]==argv and receipt["started"] and receipt["exit_code"]==0 and receipt["stdout_EOF"] and receipt["stderr_EOF"]
      and not receipt["forced_cleanup"] and not receipt.get("timed_out") and not receipt.get("execution_error")
      and receipt["cleanup_errors"]==[] and receipt["running_descendants_after_cleanup"]==[] and receipt["terminated_process_groups"]==[],
      "whole real original installed preparation process")
 for stream in ("stdout","stderr"):
  row=driver.stable(OUT/"processes"/("runner."+stream));need(row["bytes"]==receipt[stream+"_bytes"] and row["sha256"]==receipt[stream+"_sha256"],"whole preparation stream")
 prepared=json.loads((OUT/"processes/runner.stdout").read_bytes())
 need(prepared["installed_members"]==12567 and prepared["installed_bytes"]==751277549
      and prepared["native_executed"] is False and prepared["Torch_executed"] is False,"actual whole original installed snapshot preparation")
 after=inventory();dump(OUT/"private-after.json",after)
 need(before==after and (RECOVERY/"private-installation-manifest.json").read_bytes()==manifest_raw,"all17482 new private bytes/modes/physical entities unchanged")
 report.update(status="PASS_ORIGINAL_F64_OFFICIAL_NUMPY_REFERENCE_PREPARATION",original_installed_preparation=prepared,
  complete_private_files=17482,complete_private_before_after_equal=True,private_manifest_sha256=MANIFEST_SHA,
  genuine_official_numpy_receipt=driver.stable(RECOVERY/"official-numpy-install.json"),
  complete_original_source_driver_inverse=json.loads((SOURCE/"tests/common2019_originalf64view_official_numpy_v2/driver-inverse.json").read_bytes()))
except BaseException as error:report["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
finally:
 dump(OUT/"report.json",report);fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
print(json.dumps(report,sort_keys=True))
raise SystemExit(0 if report["status"]=="PASS_ORIGINAL_F64_OFFICIAL_NUMPY_REFERENCE_PREPARATION" else 1)
