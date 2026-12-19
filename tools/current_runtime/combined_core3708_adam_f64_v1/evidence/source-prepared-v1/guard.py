import hashlib,importlib.util,json,os,pathlib,stat,sys,traceback
ROOT=pathlib.Path("/tmp/HeptaTorch-combined-core3708-adam-f64-source-H-v1")
SUPERVISOR=pathlib.Path("/tmp/HeptaTorch-combined-core3700-adam-order-native-H-v1/package/native-basis-process.py")
SUPERVISOR_PIN={"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return (json.dumps(o,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise ValueError(m)
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete file")
 b=p.read_bytes();c=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(c,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete bytes");return b
def save(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 p.chmod(0o644);need(read(p)==b,"whole output readback")
os.umask(0o022);payload=sys.stdin.buffer.read();spec=json.loads(payload)
need(set(spec)=={"files","argv"} and len(spec["files"])==73,"complete five own and68 focused files")
ROOT.mkdir(parents=True,exist_ok=False)
save(ROOT/"materialization-input.json",payload)
report={"schema":"heptatorch.core3708-source-outer.v1","status":"FAIL_RETAINED","native_compilation_executed":False,"numerical_qualification_transferred":False}
try:
 captured={}
 for name,row in spec["files"].items():
  p=pathlib.Path(name);need(not p.is_absolute() and ".." not in p.parts and p.as_posix()==name and p.parts[0] in ("source-package","focused-package"),"closed relative member")
  b=row["content"].encode();need(pin(b)==row["identity"],"complete frozen source materialization")
  save(ROOT/p,b);captured[name]=b
 need(len([n for n in captured if n.startswith("source-package/")])==5 and len([n for n in captured if n.startswith("focused-package/")])==68,"separate exact closed populations")
 supervisor=read(SUPERVISOR);need(pin(supervisor)==SUPERVISOR_PIN,"whole original process supervisor")
 sp=importlib.util.spec_from_file_location("original_source_supervisor",SUPERVISOR);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
 logs=ROOT/"process";logs.mkdir();argv=spec["argv"]
 need(argv[:4]==[sys.executable,"-I","-S","-B"] and argv[4]==str(ROOT/"source-package/compose.py"),"exact own producer argv")
 save(ROOT/"request.json",enc({"argv":argv,"cwd":str(ROOT),"timeout_seconds":1200}))
 terminal=P.execute(argv,logs,1200,cwd=ROOT,mirror_stderr=True);save(ROOT/"terminal.json",enc(terminal))
 for stream in ("stdout","stderr"):
  need(pin(read(logs/("runner."+stream)))=={"bytes":terminal[stream+"_bytes"],"sha256":terminal[stream+"_sha256"]},"complete original phase stream")
 need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in BAD),"actual source phase exit0/EOF")
 need(read(SUPERVISOR)==supervisor,"whole original supervisor unchanged")
 for name,b in captured.items():need(read(ROOT/name)==b and stat.S_IMODE((ROOT/name).stat().st_mode)==0o644,"whole frozen source/mode unchanged")
 raw=read(ROOT/"source/aggregate.hepta");proof_raw=read(ROOT/"source/source-admission.json");proof=json.loads(proof_raw)
 need(proof["status"]=="PASS_COMPLETE_CORE3708_ADAM_F64_SOURCE_ONLY" and proof["source"]==pin(raw) and proof["functions"]==3708,"actual complete source result")
 report.update(status="PASS_COMPLETE_CORE3708_SOURCE_ONLY",source=pin(raw),source_proof=pin(proof_raw),source_count=73,terminal=terminal,partition_capacity=proof["complete_original_partition_report"]["partition_capacity"],all_inputs_unchanged=True,supervisor=SUPERVISOR_PIN)
except BaseException:report["error"]=traceback.format_exc()
save(ROOT/"report.json",enc(report));print(json.dumps({k:report.get(k) for k in ("status","source","source_proof","error")}),flush=True)
raise SystemExit(int(report["status"]!="PASS_COMPLETE_CORE3708_SOURCE_ONLY"))
