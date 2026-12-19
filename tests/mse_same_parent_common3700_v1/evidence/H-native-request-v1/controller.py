from pathlib import Path
import base64,gzip,hashlib,importlib.util,json,stat,sys,traceback
ROOT=Path("/tmp/HeptaTorch-mse-same-parent63-common3700-native-H-v1")
BUILD=Path("/tmp/HeptaTorch-combined-core3700-native-H-v1/native-sampled-v1")
SUPERVISOR=Path("/data/heptatorch-fixed215-r33-gh-transport-v4/fixed_torch_ci_v2/basis-process.py")
SUPERVISOR_PIN={"bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}
MANIFEST={"bytes":27277,"sha256":"a16568d921c4321e54fc6f79a03933668091102e32ec1a8d65b60c0b859f7e01"}
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def read(p):
 a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary whole file")
 b=p.read_bytes();z=p.lstat();need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")) and len(b)==a.st_size,"stable whole file");return b
def save(p,d):
 with p.open("x") as f:f.write(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n")
need(pin(read(SUPERVISOR))==SUPERVISOR_PIN,"complete unchanged original process")
ROOT.mkdir(exist_ok=False);package=Path("/tmp/HeptaTorch-mse-same-parent63-common3700-preparation-H-v1/prepared/source/native");pins={}
manifest_raw=read(package/"native-source-manifest.json")
need(pin(manifest_raw)==MANIFEST,"entire frozen observer manifest")
manifest=json.loads(manifest_raw);need(len(manifest["files"])==158 and manifest["candidate_ready"] and manifest["cases"]==63 and manifest["cycles"]==126 and manifest["snapshots"]==756 and manifest["frames"]==2646,"entire frozen public observer")
for name,want in sorted(manifest["files"].items()):
 relative=Path(name);need(not relative.is_absolute() and ".." not in relative.parts and name not in (".",".."),"relative whole input")
 need(pin(read(package/name))==want,"whole original generated input");pins[name]=want
pins["native-source-manifest.json"]=MANIFEST
save(ROOT/"stage.json",dict(schema="heptatorch.mse-same-parent63.common3700-native.complete-existing-stage.v1",source_root=str(package),files=pins))
sp=importlib.util.spec_from_file_location("mse_public_original_supervisor",SUPERVISOR);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
results={}
def phase(name,argv,timeout):
 logs=ROOT/name;logs.mkdir();save(logs/"request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=timeout))
 t=P.execute(argv,logs,timeout,cwd=ROOT,mirror_stderr=True);save(logs/"terminal.json",t);results[name]=t
 for ch in ("stdout","stderr"):need(pin(read(logs/("runner."+ch)))==dict(bytes=t[ch+"_bytes"],sha256=t[ch+"_sha256"]),"complete original phase stream")
 need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in BAD),"original whole phase terminal "+name)
 print(json.dumps(dict(phase=name,status="PASS",elapsed_seconds=t["elapsed_seconds"])),flush=True)
report=dict(status="FAIL_RETAINED",independent_reference_join=False,numerical_qualification=False,full_PyTorch_rewrite_complete=False)
try:
 phase("source-check",[sys.executable,"-I","-S","-B",str(package/"source_check.py"),"--manifest-sha256",MANIFEST["sha256"],"--pure-source","/tmp/HeptaTorch-mse-same-parent63-common3700-preparation-H-v1/prepared/source/pure","--output",str(ROOT/"source-admission")],1200)
 argv=[sys.executable,"-I","-S","-B",str(package/"run_native.py"),"--build-output",str(BUILD),"--supervisor",str(SUPERVISOR),"--repository",str(ROOT),"--output",str(ROOT/"sampled"),"--manifest-sha256",MANIFEST["sha256"]]
 phase("process",argv,2100)
 raw=read(ROOT/"sampled/report.json");r=json.loads(raw)
 need(r["status"]=="PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY" and r["cases"]==63 and r["cycles"]==126 and r["snapshots"]==756 and r["frames"]==2646 and r["original_resource_limits_unchanged"] and r["whole_original_supervisor_preserved"] and r["only_public_protocol_used"] and not r["process_memory_accessed"],"entire public observation resource gate")
 for name,want in pins.items():need(pin(read(package/name))==want,"all full observer sources unchanged")
 report.update(status="PASS_MSE_SAME_PARENT63_NATIVE_OBSERVATIONS_ONLY",cases=63,cycles=126,snapshots=756,frames=2646,actual_report=pin(raw),native=r["native"],source=r["source"],all_inputs_unchanged=True)
except BaseException:report["error"]=traceback.format_exc()
report["processes"]=results;save(ROOT/"report.json",report);print(json.dumps({k:v for k,v in report.items() if k!="processes"},sort_keys=True),flush=True)
raise SystemExit(report["status"]!="PASS_MSE_SAME_PARENT63_NATIVE_OBSERVATIONS_ONLY")
