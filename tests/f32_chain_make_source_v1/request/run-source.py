"""Execute the published source-only Make graph in a fresh complete checkout."""
import hashlib,importlib.util,json,os,shutil,stat,sys,traceback
from pathlib import Path
C=json.load(sys.stdin);R=Path(C["output"]);os.umask(0o022);R.mkdir(exist_ok=False)
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary complete source")
 b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete source");return b
def save(p,x):
 with Path(p).open("x") as f:f.write(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n")
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644)
result=dict(schema="heptatorch.f32-chain.published-make-source-execution.v1",status="FAIL_COMPLETE_SOURCE_MAKE",native_executed=False,Torch_executed=False,numerically_qualified=False,full_pytorch_rewrite_complete=False)
try:
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated source coordinator")
 save(R/"request-config.json",C);need(shutil.disk_usage(R).free>=8*1024**3,"8 GiB source output reserve")
 repo=R/"repository";repo.mkdir()
 original=Path(C["base_repository"]);lock_raw=read(original/C["base_lock_path"])
 need(pin(lock_raw)==C["base_lock_pin"] and lock_raw.decode()==C["base_lock"],"whole fixed 869-input source lock")
 lock=json.loads(lock_raw);need(len(lock["files"])==869,"complete original checkout source population")
 old_inputs={};new_inputs={}
 for name,want in lock["files"].items():
  rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts,"relative fixed source path")
  raw=read(original/rel);need(pin(raw)==want,"entire original source "+name)
  write(repo/rel,raw);old_inputs[str(original/rel)]=want;new_inputs[str(repo/rel)]=want
 need(C["base_lock_path"] not in lock["files"],"source manifest is separate")
 write(repo/C["base_lock_path"],lock_raw);old_inputs[str(original/C["base_lock_path"])]=pin(lock_raw);new_inputs[str(repo/C["base_lock_path"])]=pin(lock_raw)
 need(set(C["files"])==set(C["file_pins"]) and len(C["files"])==17,"published Make and whole triple/AMSGrad packages")
 for name,content in C["files"].items():
  rel=Path(name);need(not rel.is_absolute() and ".." not in rel.parts and name not in lock["files"],"separate published source path")
  raw=content.encode();need(pin(raw)==C["file_pins"][name],"entire published source "+name)
  write(repo/rel,raw);new_inputs[str(repo/rel)]=pin(raw)
 sup=repo/"tools/current_runtime/unified_profiles_r126_v1/process.py"
 need(pin(read(sup))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original process helper")
 spec=importlib.util.spec_from_file_location("published_make_original_process",sup);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
 make=Path("/usr/bin/make");make_raw=read(make)
 argv=[str(make),"--no-print-directory","-j8","unified3395-fma-source","unified3395-double-source","unified3410-triple-source","unified3424-amsgrad-source"]
 logs=R/"process";logs.mkdir();save(logs/"request.json",dict(argv=argv,cwd=str(repo),timeout_seconds=6300,make=pin(make_raw)))
 t=P.execute(argv,logs,6300,cwd=repo,mirror_stderr=True);save(logs/"terminal.json",t);result["process"]=t
 for ch in ("stdout","stderr"):need(pin(read(logs/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"]),"whole actual Make stream")
 need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete actual source Make process")
 stages={}
 for name,want in C["expected"].items():
  stage=repo/"build"/name;source=read(stage/"aggregate.hepta");proof_raw=read(stage/"source-admission.json");proof=json.loads(proof_raw)
  need(pin(source)==want["source"] and proof["source"]==want["source"] and proof["functions"]==want["functions"] and proof["status"]==want["status"],"entire produced source and complete gate "+name)
  stages[name]=dict(source=pin(source),functions=proof["functions"],status=proof["status"],proof=pin(proof_raw));write(R/(name+"-source-admission.json"),proof_raw)
 need(all(pin(read(p))==want for p,want in old_inputs.items()) and all(pin(read(p))==want for p,want in new_inputs.items()),"all complete original and copied inputs unchanged")
 need(read(make)==make_raw,"actual Make executable unchanged")
 save(R/"complete-source-inputs.json",dict(original=old_inputs,copied=new_inputs))
 result.update(status="PASS_COMPLETE_MAKE_FMA_DOUBLE_TRIPLE_AMSGRAD_SOURCES",source_ref=C["source_ref"],stages=stages,original_files=len(old_inputs),copied_files=len(new_inputs),all_inputs_unchanged=True,source_only_make_targets=True,parallel_make_jobs=8,actual_make=pin(make_raw),complete_source_inputs=pin(read(R/"complete-source-inputs.json")))
except BaseException:result["error"]=traceback.format_exc()
save(R/"report.json",result);print(json.dumps({k:result.get(k) for k in ("status","original_files","copied_files","stages","error")}),flush=True)
raise SystemExit(int(result["status"]!="PASS_COMPLETE_MAKE_FMA_DOUBLE_TRIPLE_AMSGRAD_SOURCES"))
