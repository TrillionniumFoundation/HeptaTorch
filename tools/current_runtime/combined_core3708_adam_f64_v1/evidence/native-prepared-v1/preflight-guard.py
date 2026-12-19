import hashlib,importlib.util,json,os,pathlib,stat,sys,traceback
ROOT=pathlib.Path("/tmp/HeptaTorch-combined-core3708-adam-f64-native-H-v1")
SOURCE=pathlib.Path("/tmp/HeptaTorch-combined-core3708-adam-f64-source-H-v1/source")
SUPERVISOR=pathlib.Path("/tmp/HeptaTorch-combined-core3700-adam-order-native-H-v1/package/native-basis-process.py")
SUPERVISOR_PIN={"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
SOURCE_PIN={"bytes":11914640,"sha256":"756947746ecafa7a5f07683e954d894c5a85fb4e498487f4e26807ae316f33bc"}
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
need(set(spec)=={"files","argv"} and len(spec["files"])==15,"complete fifteen frozen native source files")
ROOT.mkdir(parents=True,exist_ok=False);OUT=ROOT/"preflight-v1";OUT.mkdir()
save(OUT/"materialization-input.json",payload)
report={"schema":"heptatorch.core3708-native-preflight-outer.v1","status":"FAIL_RETAINED","compiler_executed":False,"numeric_executed":False}
try:
 captured={}
 for name,row in spec["files"].items():
  p=pathlib.Path(name);need(not p.is_absolute() and ".." not in p.parts and p.as_posix()==name,"closed relative member")
  b=row["content"].encode();need(pin(b)==row["identity"],"whole frozen native source")
  save(ROOT/"package"/p,b);captured[name]=b
 source=read(SOURCE/"aggregate.hepta");need(pin(source)==SOURCE_PIN,"complete actual new source")
 source_proof=read(SOURCE/"source-admission.json");d=json.loads(source_proof)
 need(d["source"]==SOURCE_PIN and d["status"]=="PASS_COMPLETE_CORE3708_ADAM_F64_SOURCE_ONLY","actual complete source producer result")
 supervisor=read(SUPERVISOR);need(pin(supervisor)==SUPERVISOR_PIN,"whole original process supervisor")
 sp=importlib.util.spec_from_file_location("original_preflight_supervisor",SUPERVISOR);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
 logs=OUT/"process";logs.mkdir();argv=spec["argv"]
 need(argv[:4]==[sys.executable,"-I","-S","-B"] and argv[4]==str(ROOT/"package/verify_build.py"),"exact frozen source verifier argv")
 save(OUT/"request.json",enc({"argv":argv,"cwd":str(OUT),"timeout_seconds":1200}))
 terminal=P.execute(argv,logs,1200,cwd=OUT,mirror_stderr=True);save(OUT/"terminal.json",enc(terminal))
 for stream in ("stdout","stderr"):
  need(pin(read(logs/("runner."+stream)))=={"bytes":terminal[stream+"_bytes"],"sha256":terminal[stream+"_sha256"]},"whole original stream")
 need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in BAD),"actual complete verifier phase exit0/EOF")
 complete=read(logs/"runner.stdout");v=json.loads(complete)
 need(v["status"]=="PASS_COMPLETE_CORE3708_ADAM_F64_BUILD_SOURCE_ONLY" and v["source_files"]==15 and v["focused_F64_source_files"]==68 and v["total_build_inverses"]==18 and
  len(v["source_proof_corruption_controls"])==12 and len(v["closed_directory_and_mode_controls"])==2 and v["all_inputs_unchanged"] and v["all_source_modes_preserved"],"whole actual new18-inverse verifier result")
 save(OUT/"complete-verifier-report.json",complete);save(OUT/"complete-physical-admission.json",enc(v["complete_physical_source_admission"]))
 need(read(SUPERVISOR)==supervisor and read(SOURCE/"aggregate.hepta")==source and read(SOURCE/"source-admission.json")==source_proof,"all original actual inputs unchanged")
 for name,b in captured.items():need(read(ROOT/"package"/name)==b and stat.S_IMODE((ROOT/"package"/name).stat().st_mode)==0o644,"all fifteen native source bytes and modes unchanged")
 report.update(status="PASS_COMPLETE_CORE3708_NATIVE_PREFLIGHT_ONLY",source=SOURCE_PIN,source_proof=pin(source_proof),complete_verifier=pin(complete),
  complete_physical_admission=pin(read(OUT/"complete-physical-admission.json")),source_count=15,terminal=terminal,total_build_inverses=18,source_corruption_controls=12,directory_mode_controls=2,all_inputs_unchanged=True)
except BaseException:report["error"]=traceback.format_exc()
save(OUT/"report.json",enc(report));print(json.dumps({k:report.get(k) for k in ("status","source","complete_verifier","complete_physical_admission","error")}),flush=True)
raise SystemExit(int(report["status"]!="PASS_COMPLETE_CORE3708_NATIVE_PREFLIGHT_ONLY"))
