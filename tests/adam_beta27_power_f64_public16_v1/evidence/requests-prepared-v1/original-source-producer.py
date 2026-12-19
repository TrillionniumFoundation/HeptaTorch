import hashlib,importlib.util,json,os,stat,sys,traceback
from pathlib import Path
os.umask(0o022)
ROOT=Path("/tmp/HeptaTorch-adam-binary64-options-f64-reference8-source-H-v1")
BUNDLE=Path("/tmp/HeptaTorch-adam-binary64-options-f64-reference8-source-v1.bundle.json")
WANT={"bytes":431076,"sha256":"72e9d776896d0a352c8b0b927a4aab24331cd0154b61e6e198f710a43d6e34af"}
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def identity(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode) and not path.is_symlink() and s.st_nlink==1,"ordinary single-link input")
 raw=path.read_bytes();t=path.lstat()
 need(all(getattr(s,k)==getattr(t,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")) and len(raw)==s.st_size,"complete stable input")
 return raw,dict(pin(raw),dev=s.st_dev,ino=s.st_ino,mode=stat.S_IMODE(s.st_mode),nlink=s.st_nlink,mtime_ns=s.st_mtime_ns,ctime_ns=s.st_ctime_ns)
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated original source execution")
raw,before=identity(BUNDLE);need(pin(raw)==WANT and before["mode"]==0o600,"exact create-only transport")
data=json.loads(raw);need(data["schema"]=="heptatorch.adam-wide-f64-reference8-complete-source-bundle.v1","bundle schema")
files=data["source_files"];need(len(files)==46 and all(type(x) is str for x in files.values()),"all46 complete UTF8 source files")
index=json.loads(files["source-index.json"]);need(set(files)==set(index["files"])|{"source-index.json"},"closed bundle")
ROOT.mkdir(parents=False,exist_ok=False);package=ROOT/"reference";package.mkdir()
for name,text in files.items():
 relative=Path(name);need(not relative.is_absolute() and ".." not in relative.parts and "\\" not in name,"safe exact relative input")
 path=package/relative;path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(text.encode())
 os.chmod(path,0o644)
 current,info=identity(path);need(current==text.encode() and info["mode"]==0o644,"whole installed source")
 if name!="source-index.json":need(pin(current)==index["files"][name],"every indexed source pin")
need(identity(BUNDLE)==(raw,before),"complete original bundle unchanged")
controller=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2/basis-process.py")
controller_raw,controller_before=identity(controller)
need(pin(controller_raw)==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original supervised process controller")
spec=importlib.util.spec_from_file_location("wide64_reference8_original_source_process",controller);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
control=ROOT/"source-control";control.mkdir();output=ROOT/"source-gate";output.mkdir()
argv=[sys.executable,"-I","-S","-B",str(package/"check_source.py"),"--output",str(output/"report.json")]
intent=dict(argv=argv,cwd=str(ROOT),timeout_seconds=1200)
(control/"request-intent.json").write_text(json.dumps(intent,sort_keys=True,indent=2)+"\n")
result=dict(schema="heptatorch.adam-wide-f64-reference8.actual-source-only.v1",status="FAIL",Torch_executed=False,native_executed=False,original_reference_resampled=False,source_files=46,transport=before,request_intent=intent)
try:
 receipt=P.execute(argv,control,1200,cwd=ROOT,mirror_stderr=False);result["process"]=receipt
 need(receipt["exit_code"]==0 and receipt["started"] and receipt["stdout_EOF"] and receipt["stderr_EOF"] and not receipt["forced_cleanup"] and not receipt.get("timed_out") and not receipt.get("execution_error") and not receipt["cleanup_errors"] and not receipt["terminated_process_groups"] and not receipt["running_descendants_after_cleanup"] and receipt["argv"]==argv and receipt["timeout_seconds"]==1200,"actual complete original source gate terminal")
 need(json.loads((control/"runner.json").read_bytes())==receipt and json.loads((control/"request-intent.json").read_bytes())==intent,"entire original process receipt and intent")
 for channel in ("stdout","stderr"):
  stream,stream_info=identity(control/("runner."+channel));need(pin(stream)==dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]),"complete original stream")
 gate_raw,gate_info=identity(output/"report.json");gate=json.loads(gate_raw)
 need(gate["status"]=="PASS_ADAM_BINARY64_OPTIONS_F64_REFERENCE_SOURCE_ONLY" and gate["files"]==46 and gate["cases"]==8 and gate["cycles"]==64 and gate["planned_snapshots"]==1552,"complete actual new source gate")
 result["source_gate"]=gate_info
 result["installed_sources"]={}
 for name,text in files.items():
  check,info=identity(package/name);need(check==text.encode() and info["mode"]==0o644,"complete source remains unchanged");result["installed_sources"][name]=info
 need(identity(BUNDLE)==(raw,before) and identity(controller)==(controller_raw,controller_before),"all full producer inputs unchanged")
 result["status"]="PASS_COMPLETE_WIDE_OPTIONS_F64_REFERENCE8_SOURCE_ONLY"
except BaseException:result["error"]=traceback.format_exc()
(ROOT/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
print(json.dumps({k:result.get(k) for k in ("status","source_files","error")}),flush=True)
raise SystemExit(int(result["status"]!="PASS_COMPLETE_WIDE_OPTIONS_F64_REFERENCE8_SOURCE_ONLY"))
