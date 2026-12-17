#!/usr/bin/env python3
"""Add a frozen candidate source namespace; keep every existing reference producer byte unchanged."""
import gzip,hashlib,importlib.util,json,os,stat,sys,time,traceback
from pathlib import Path
GROUP=Path("/tmp/HeptaTorch-current3147-sgd-saved-source-v1")
ROOT=Path("/tmp/HeptaTorch-unified3131-sgd-saved-warning-source-v1/repository")
OLD=Path("/tmp/HeptaTorch-unified3131-sgd-saved-warning-payload-v1.json.gz")
NEW=Path("/tmp/HeptaTorch-current3147-sgd-saved-source-payload-v1.json.gz")
OLD_SHA="ff24b7f78e67af8563caf09a143d0af3d72647f03a042f8665d049cbf017fb52"
NEW_SHA="c804072d2c41c04ca72e13e6556701f81e58ab4c8d8a7c5f62f76510d5c50684"
PREVIOUS=Path("/tmp/HeptaTorch-current3146-sgd-saved-source-payload-v1.json.gz")
PREVIOUS_SHA="585fff507212111d77a08d0bba10633d6b8c56ba06dfacc4885afdaec83973b2"
def need(x,m):
 if not x:raise ValueError(m)
def identity(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"entire ordinary source "+str(p))
 with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
 b=p.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole source")
 return dict(bytes=b.st_size,sha256=h,mode=stat.S_IMODE(b.st_mode),device=b.st_dev,inode=b.st_ino,mtime_ns=b.st_mtime_ns,ctime_ns=b.st_ctime_ns)
def save(p,x):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("x") as f:json.dump(x,f,sort_keys=True,indent=2,allow_nan=False);f.write(chr(10))
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated complete source bootstrap")
 need(not GROUP.exists() and ROOT.is_dir(),"new source task beside unchanged actual reference repository")
 old_pin=identity(OLD);new_pin=identity(NEW);previous_pin=identity(PREVIOUS)
 need(old_pin["sha256"]==OLD_SHA and new_pin["sha256"]==NEW_SHA and previous_pin["sha256"]==PREVIOUS_SHA,"both whole frozen source payloads")
 old=json.loads(gzip.decompress(OLD.read_bytes()));new=json.loads(gzip.decompress(NEW.read_bytes()));previous=json.loads(gzip.decompress(PREVIOUS.read_bytes()))
 need(len(old["files"])==133 and new["schema"]=="heptatorch.current3147.sgd-saved.additive-source-payload.v1" and len(new["files"])==31 and len(previous["files"])==29 and previous["schema"]=="heptatorch.current3146.sgd-saved.additive-source-payload.v1","all original and all additive source files")
 GROUP.mkdir();started=time.monotonic()
 original={}
 for name,text in sorted(old["files"].items()):
  p=ROOT/name;value=identity(p)
  need(value["bytes"]==len(text.encode()) and value["sha256"]==hashlib.sha256(text.encode()).hexdigest() and value["mode"]==0o644,"complete original133 bytes and modes")
  original[str(p)]=value
 need(not any((ROOT/name).exists() for name in new["files"]),"additive namespace is create-only; no existing producer overwritten")
 save(GROUP/"original133-before.json",original)
 previous_before={}
 for name,text in sorted(previous["files"].items()):
  p=ROOT/name;value=identity(p)
  need(value["bytes"]==len(text.encode()) and value["sha256"]==hashlib.sha256(text.encode()).hexdigest() and value["mode"]==0o644,"complete previous3146 source bytes and modes")
  previous_before[str(p)]=value
 save(GROUP/"previous29-before.json",previous_before)
 resource=load(ROOT/"tools/ci/common2699_original_groups_v1/resource.py","current3147_source_original_resource")
 need(identity(ROOT/"tools/ci/common2699_original_groups_v1/resource.py")["sha256"]=="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3","entire original source supervisor")
 source_bytes=sum(len(text.encode()) for text in new["files"].values())
 need(source_bytes<16<<20,"fixed bounded new source bytes")
 limits=dict(schema="heptatorch.current3147.sgd-saved.source-only-resource.v1",startup_disk_bytes=1<<30,startup_memory_bytes=1<<30,disk_reserve_bytes=512<<20,memory_reserve_bytes=512<<20,group_output_cap_bytes=(64<<20)-source_bytes,stop_before_group_bytes=(60<<20)-source_bytes,sample_interval_seconds=2,source_bytes_accounted_outside_group=source_bytes,native_and_reference_profiles_modified=False)
 initial=resource.observation(GROUP,GROUP);save(GROUP/"resource-start.json",dict(profile=limits,actual=initial))
 need(resource.violation(initial,limits,startup=True) is None,"explicit source-only startup")
 current={}
 for name,text in sorted(new["files"].items()):
  relative=Path(name);need(not relative.is_absolute() and ".." not in relative.parts,"literal source path")
  p=ROOT/relative;p.parent.mkdir(parents=True,exist_ok=True)
  with p.open("xb") as f:f.write(text.encode())
  p.chmod(0o644);actual=identity(p)
  need(actual["bytes"]==len(text.encode()) and actual["sha256"]==hashlib.sha256(text.encode()).hexdigest(),"complete new source restoration")
  current[str(p)]=actual
 save(GROUP/"new31-before.json",current)
 suite=ROOT/"tests/current_f64_sgd3147_saved_v1"
 plan=[("complete-source",[sys.executable,"-I","-S","-B",str(suite/"check.py"),"--output",str(GROUP/"complete-source-check")],300)]
 plan.extend((name+"-help",[sys.executable,"-I","-S","-B",str(suite/(name+".py")),"--help"],60) for name in ("run","gate_stage","observe_build"))
 save(GROUP/"plan.json",[dict(name=n,argv=a,timeout=t) for n,a,t in plan]);processes={}
 result=dict(schema="heptatorch.current3147.sgd-saved.H-source-only.v1",status="RUNNING",native_executed=False,Torch_executed=False,cold_readback_executed=False)
 try:
  for name,argv,timeout in plan:
   need(resource.violation(resource.observation(GROUP,GROUP),limits,startup=True) is None,"each original source-stage reserve")
   receipt=resource.execute(argv,GROUP/"processes"/name,timeout,GROUP,GROUP,limits);processes[name]=receipt
   need(receipt.get("exit_code")==0 and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True and not receipt.get("timed_out") and not receipt.get("resource_violation") and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup") and not receipt.get("execution_error"),"entire real source/CLI terminal "+name)
   need((GROUP/"processes"/name/"runner.stderr").read_bytes()==b"","whole strict source stderr")
  proof=json.loads((GROUP/"complete-source-check/report.json").read_bytes())
  need(proof["status"]=="PASS_ENTIRE_INVERSES_AND_ACTUAL_SOURCE_IMPORTS_ONLY" and proof["full_source_count"]==147 and proof["full_production_count"]==19,"complete actual source proof")
  result.update(status="PASS_COMPLETE_SOURCE_AND_CLI_ONLY",complete_source_report=identity(GROUP/"complete-source-check/report.json"),source_commit=new["source_commit"],original_reference_source_unchanged=True)
 except BaseException:
  result.update(status="FAIL_SOURCE_BOOTSTRAP_RETAINED",traceback=traceback.format_exc());raise
 finally:
  after_old={p:identity(p) for p in original};after_new={p:identity(p) for p in current};after_previous={p:identity(p) for p in previous_before}
  save(GROUP/"previous29-after.json",after_previous)
  save(GROUP/"original133-after.json",after_old);save(GROUP/"new31-after.json",after_new)
  unchanged=after_old==original and after_new==current and identity(OLD)==old_pin and identity(NEW)==new_pin and after_previous==previous_before and identity(PREVIOUS)==previous_pin
  result.update(original133_and_new31_inputs_unchanged=unchanged,processes=processes,elapsed_seconds=time.monotonic()-started)
  if not unchanged:result["status"]="FAIL_SOURCE_DRIFT_RETAINED"
  save(GROUP/"report.json",result)
 print(json.dumps({k:result[k] for k in ("status","elapsed_seconds","original133_and_new31_inputs_unchanged")}),flush=True)
if __name__=="__main__":main()

