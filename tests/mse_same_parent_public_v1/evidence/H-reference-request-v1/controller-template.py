from pathlib import Path
import base64,gzip,hashlib,importlib.util,json,stat,sys,traceback
ROOT=Path("/tmp/HeptaTorch-mse-same-parent63-reference-H-v1")
ENV=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/environment.json")
ENV_PIN={"bytes":1744,"sha256":"0bcabca9503c2122877412a2fc07b60d0c0c575e700dd0a715a8b702e4318cc0"}
SUPERVISOR=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2/basis-process.py")
SUPERVISOR_PIN={"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
INDEX={"bytes":4133,"sha256":"35ecac0e9f1dc62dea1ac60ee10bdd2f786fbc0f3b97e4b13608063723d6f566"}
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary full source")
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")) and len(b)==a.st_size,"stable full source");return b
def save(p,value):
 with p.open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(pin(read(ENV))==ENV_PIN and pin(read(SUPERVISOR))==SUPERVISOR_PIN,"entire unchanged fixed environment and original supervisor")
payload=json.loads(gzip.decompress(base64.b64decode("__PAYLOAD__",validate=True)))
need(len(payload)==29,"all complete reference source files")
ROOT.mkdir(exist_ok=False);package=ROOT/"package";package.mkdir();pins={}
for name,row in sorted(payload.items()):
 need(Path(name).name==name and name not in (".",".."),"flat complete package")
 raw=base64.b64decode(row["base64"],validate=True);need(pin(raw)==row["pin"],"whole packaged source")
 p=package/name
 with p.open("xb") as f:f.write(raw)
 p.chmod(0o644);need(read(p)==raw,"entire source readback");pins[name]=row["pin"]
need(pins["source-index.json"]==INDEX,"whole new reference index")
save(ROOT/"stage.json",dict(schema="heptatorch.mse-same-parent.fixed-reference-complete-stage.v1",files=pins))
sp=importlib.util.spec_from_file_location("mse_original_process",SUPERVISOR);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
result=dict(status="FAIL_RETAINED",native_executed=False,numerical_qualification=False,full_PyTorch_rewrite_complete=False)
receipts={}
def phase(name,argv,timeout):
 logs=ROOT/name;logs.mkdir()
 save(logs/"request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=timeout))
 t=P.execute(argv,logs,timeout,cwd=ROOT,mirror_stderr=True);save(logs/"terminal.json",t);receipts[name]=t
 for kind in ("stdout","stderr"):need(pin(read(logs/("runner."+kind)))==dict(bytes=t[kind+"_bytes"],sha256=t[kind+"_sha256"]),"entire original child stream")
 need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in BAD),"complete original terminal "+name)
 print(json.dumps(dict(phase=name,status="PASS",elapsed_seconds=t["elapsed_seconds"])),flush=True)
try:
 phase("source-check",[sys.executable,"-I","-S","-B",str(package/"check_reference.py"),"--output",str(ROOT/"source-admission.json")],1200)
 argv=[sys.executable,"-I","-S","-B",str(package/"run.py"),"--environment",str(ENV),"--environment-sha256",ENV_PIN["sha256"],"--source-manifest-sha256",INDEX["sha256"],"--output",str(ROOT/"actual")]
 phase("process",argv,1500)
 raw=read(ROOT/"actual/report.json");r=json.loads(raw)
 need(r["status"]=="PASS_FIXED_TORCH_MSE_LOSS_PUBLIC_AND_FULL_CUSTODY" and r["cases"]==63 and r["cycles"]==126 and r["snapshots"]==756 and r["entire_before_after_custody_equal"] and r["lock_released_before_native_join"] and r["private_files"]==17467 and r["official_members"]==12567 and r["all_inputs_unchanged"],"complete fixed MSE reference and unchanged original custody")
 for name,want in pins.items():need(pin(read(package/name))==want,"all complete sources unchanged")
 need(pin(read(ENV))==ENV_PIN and pin(read(SUPERVISOR))==SUPERVISOR_PIN,"unchanged original runtime inputs")
 result.update(status="PASS_FIXED_MSE_SAME_PARENT63_REFERENCE",cases=63,cycles=126,snapshots=756,actual_report=pin(raw),source_index=INDEX,all_inputs_unchanged=True)
except BaseException:result["error"]=traceback.format_exc()
result["processes"]=receipts;save(ROOT/"report.json",result)
print(json.dumps({k:v for k,v in result.items() if k!="processes"},sort_keys=True),flush=True)
raise SystemExit(result["status"]!="PASS_FIXED_MSE_SAME_PARENT63_REFERENCE")
