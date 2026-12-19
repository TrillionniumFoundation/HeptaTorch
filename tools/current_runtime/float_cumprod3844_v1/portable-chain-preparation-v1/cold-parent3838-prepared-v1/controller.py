from pathlib import Path
import hashlib,importlib.util,json,os,stat,sys,traceback
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(s):return[s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def save(p,b):
 if not isinstance(b,bytes):b=encoded(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(0o644);need(p.read_bytes()==b,"complete new output readback")
def read(p,want):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==want["mode"],"ordinary exact-mode source "+str(p))
 b=p.read_bytes();need(ident(s)==ident(p.lstat())and pin(b)=={k:want[k]for k in("bytes","sha256")},"complete stable source "+str(p))
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+bytes([0])+b).hexdigest()==want["git_blob"],"complete Git source "+str(p));return b,ident(s)
raw=sys.stdin.buffer.read()
need(pin(raw)==dict(bytes=89334,sha256="321d8d010bcb55a8bac3e67c1ede989aec0033c489e2f29f20a2ecb237b304bf"),"frozen complete333 source list")
c=json.loads(raw);need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and sys.version_info[:2]==(3,12),"isolated original Python3.12")
need(len(c["repository_inputs"])==333 and len({r["path"]for r in c["repository_inputs"]})==333,"complete333 source population")
os.umask(0o022);R=Path(c["output_root"]);R.mkdir(exist_ok=False);save(R/"source-inputs.json",raw);repo=R/"repository";repo.mkdir();old=Path(c["source_repository"]);copied=[];before={}
try:
 for row in c["repository_inputs"]:
  rel=Path(row["path"]);need(not rel.is_absolute()and".."not in rel.parts and"\\"not in row["path"],"closed source-relative path")
  for ancestor in [old,*list((old/rel).parents)[:len(rel.parts)-1]]:need(ancestor.is_dir()and not ancestor.is_symlink(),"ordinary source parent")
  b,old_id=read(old/rel,row);save(repo/rel,b);new_b,new_id=read(repo/rel,row);need(new_b==b and old_id[:2]!=new_id[:2],"fresh source file rather than linked source")
  copied.append(dict(**row,original_physical=old_id,fresh_physical=new_id));before[row["path"]]=old_id
 need({p.relative_to(repo).as_posix()for p in repo.rglob("*")if p.is_file()}==set(before)and not any(p.is_symlink()for p in repo.rglob("*")),"entire closed333 repository")
 save(R/"source-copy.json",dict(status="PASS_COMPLETE333_FRESH_SOURCE_FILES",files=copied,runtime_objects_copied=False))
 supervisor=repo/"tools/current_runtime/combined_scalar67_ad3836_v1/source-package/basis-process.py"
 need(pin(supervisor.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original process supervisor")
 spec=importlib.util.spec_from_file_location("public3844_original_supervisor",supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 control=R/"parent3838-control";control.mkdir();argv=[sys.executable,"-I","-S","-B",str(repo/"tools/current_runtime/f32_saved_fill_incoming3838_v1/portable-retain800/build.py"),"--repository",str(repo),"--output",str(R/"parent3838")]
 need(c["original_entry_timeout_seconds"]==14400,"unchanged published original public entry budget")
 save(control/"request-intent.json",dict(argv=argv,cwd=str(R),timeout_seconds=14400,original_inner_budgets_unchanged=True))
 terminal=P.execute(argv,control,14400,cwd=R,mirror_stderr=False);save(control/"terminal.json",terminal)
 need(terminal["exit_code"]==0 and terminal["stdout_EOF"]and terminal["stderr_EOF"]and terminal["stderr_bytes"]==0 and not any(terminal.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete unchanged public3838 cold entry")
 report_raw=(R/"parent3838/report.json").read_bytes();report=json.loads(report_raw)
 need(report["status"]=="PASS_COMPLETE_FRESH_PORTABLE_SOURCE_NATIVE_AND_PHYSICAL_ADMISSION"and report["functions"]==3838 and report["units"]==31 and report["paired_products"]==66 and report["compiler_linker_processes"]==64 and report["all_inputs_unchanged"],"actual full original3838 paired physical admission")
 for row in c["repository_inputs"]:
  read(repo/row["path"],row);_,old_id=read(old/row["path"],row);need(old_id==before[row["path"]],"original complete repository unchanged")
 result=dict(status="PASS_COMPLETE_FRESH_PUBLIC3838_COLD_BASE_FOR3844",source=report["source"],native=report["native"],source_files=333,original_entry_timeout_seconds=14400,source_copy=pin((R/"source-copy.json").read_bytes()),parent_report=pin(report_raw),parent_root=str(R/"parent3838"),fresh_repository=str(repo),original_inputs_unchanged=True,runtime_objects_reused=False,full_PyTorch_rewrite_complete=False)
 save(R/"parent3838-result.json",result);print(json.dumps(result,sort_keys=True),flush=True)
except BaseException:
 save(R/"parent3838-failure.json",dict(status="FAIL_FRESH_PUBLIC3838_COLD_BASE",error=traceback.format_exc()));raise
