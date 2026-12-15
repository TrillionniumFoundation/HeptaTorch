"""Run the original private Torch snapshot preparer and verify all12567 files."""
import fcntl,hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
ROOT=Path("/home/qian-qi/heptatorch-1b03-spatial344-installed-snapshot-v3");ROOT.mkdir(exist_ok=False)
REPO=Path("/home/qian-qi/heptatorch-1b03-spatial344-current2019-src-v2/repository")
PREFIX=Path("/data/heptatorch-1b03-f64-reference-official-numpy-v1/private")
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 a=p.lstat();assert stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not p.is_symlink(),str(p)
 b=p.read_bytes();z=p.lstat();assert all(getattr(a,k)==getattr(z,k)for k in("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns"))
 return b
def pin(p):b=read(p);return dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(p.stat().st_mode))
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(p,name):
 spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
(ROOT/"prepare.py").write_text(sys.argv[1])
prior_raw=sys.stdin.buffer.read();(ROOT/"prior-attempt-authority.json").write_bytes(prior_raw)
prior=json.loads(prior_raw);previous=json.loads(prior["status"]);previous_streams=json.loads(prior["streams"])
assert previous["state"]=="timed_out"and previous["exit_code"]==124 and previous["output_complete"]and previous["output_durable"]
assert previous_streams["stdout"]["eof"]and previous_streams["stderr"]["eof"]and previous_streams["stdout"]["size"]==previous_streams["stderr"]["size"]==0
fence=json.loads(prior["v2_fence"]);assert fence["future_original_launch_fenced"]and fence["historical_execution_outcome"]=="unknown"and fence["original_request_must_not_be_replayed"]
assert not Path("/home/qian-qi/heptatorch-1b03-spatial344-installed-snapshot-v2").exists(),"unknown attempt has application files; reconcile before new execution"
observation=json.loads(prior["observation"]);assert observation["groups"]["spatial344"]["execution_files"]==[]and not observation["groups"]["spatial344"]["snapshot_exists"]
supervisor=REPO/"tests/current_runtime_process.py";assert sha(read(supervisor))=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
source=REPO/"tests/pinned_reference_custody.py";assert sha(read(source))=="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
assert pin(REPO/"build/pytorch-reference-wheel.whl")["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
assert not(REPO/"build/pytorch-reference-installed").exists()
process=load(supervisor,"spatial344_original_snapshot_supervisor");(ROOT/"execution").mkdir()
report=dict(status="RUNNING",native_executed=False,Torch_operations_executed=False,private_installation_modified=False)
lock_path=PREFIX/"strict-oracle.lock"
lock_fd=os.open(lock_path,os.O_RDONLY|os.O_NOFOLLOW)
lock_initial=os.fstat(lock_fd)
def lock_identity(s):return {k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")}
assert stat.S_ISREG(lock_initial.st_mode)and lock_initial.st_nlink==1 and lock_initial.st_size==0 and stat.S_IMODE(lock_initial.st_mode)==420
assert lock_identity(lock_path.lstat())==lock_identity(lock_initial)
fcntl.flock(lock_fd,fcntl.LOCK_SH)
assert lock_identity(os.fstat(lock_fd))==lock_identity(lock_path.lstat())==lock_identity(lock_initial)
report["frozen_prefix_read_lock"]=dict(mode="LOCK_SH",path=str(lock_path),identity=lock_identity(lock_initial),prefix_modifications=False,snapshot_output_outside_prefix=True,original_supervisor_child_environment_unchanged=True,per_run_Torch_cache_isolation_not_asserted=True)
try:
 receipt=process.execute([str(PREFIX/"bin/python3.12"),"-I","-B",str(source),"--prepare-installed","--repository",str(REPO),"--wheel",str(REPO/"build/pytorch-reference-wheel.whl")],ROOT/"execution",1200,cwd=REPO,mirror_stderr=False)
 report["execution"]=receipt
 assert receipt["started"]and receipt["exit_code"]==0 and receipt["stdout_EOF"]and receipt["stderr_EOF"]and not receipt["forced_cleanup"]and not receipt.get("timed_out")and not receipt["cleanup_errors"]and not receipt["running_descendants_after_cleanup"]
 for channel in("stdout","stderr"):
  b=read(ROOT/"execution"/("runner."+channel));assert len(b)==receipt[channel+"_bytes"]and sha(b)==receipt[channel+"_sha256"]
 assert receipt["stderr_bytes"]==0
 observed=json.loads(read(ROOT/"execution/runner.stdout"));assert observed["installed_members"]==12567 and observed["installed_bytes"]==751277549 and observed["Torch_executed"]is False
 module=load(source,"spatial344_original_complete_wheel_custodian");anchor=module.wheel_anchor(REPO);members=module.immutable_members(anchor)
 snapshot=REPO/"build/pytorch-reference-installed";files={};inodes=set()
 assert {p.relative_to(snapshot).as_posix()for p in snapshot.rglob("*")if p.is_file()}==set(members)
 for name,wanted in members.items():
  p=snapshot/name;row=pin(p);assert row==dict(bytes=wanted["bytes"],sha256=wanted["sha256"],mode=wanted["mode"]&~0o022)
  stat0=p.stat();inode=(stat0.st_dev,stat0.st_ino);assert inode not in inodes;inodes.add(inode)
  files[name]=dict(**row,device=stat0.st_dev,inode=stat0.st_ino,mtime_ns=stat0.st_mtime_ns,ctime_ns=stat0.st_ctime_ns)
 dump(ROOT/"snapshot-files.json",files)
 report.update(status="PASS_COMPLETE_ORIGINAL12567_INSTALLED_SNAPSHOT",files=12567,bytes=751277549,snapshot_inventory=pin(ROOT/"snapshot-files.json"),all_single_link=True,all_unique_inodes=True,official_wheel_members_verified=True,original_preparer_source=pin(source))
except BaseException as e:report.update(status="FAIL",error=repr(e),traceback=traceback.format_exc());raise
finally:
 assert lock_identity(os.fstat(lock_fd))==lock_identity(lock_path.lstat())==lock_identity(lock_initial)
 report["same_existing_lock_inode_and_all_lock_metadata_unchanged"]=True
 dump(ROOT/"report.json",report)
 fcntl.flock(lock_fd,fcntl.LOCK_UN);os.close(lock_fd)
print(json.dumps({k:report[k]for k in("status","files","bytes","all_single_link","private_installation_modified")},sort_keys=True))
