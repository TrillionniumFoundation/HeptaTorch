from pathlib import Path
import base64,gzip,hashlib,importlib.util,json,stat,sys,traceback
ROOT=Path("/workspace/HeptaTorch-mse-loss3619-native-Primary-v1")
SOURCE={"bytes":11677336,"sha256":"6800cedbdb5d93d144b9348ee6f5aac45eb13916bdbd440997206bbd6fcb8a34"}
PARENT=Path("/tmp/HeptaTorch-root-recovery-v1/l1-v3-source-admission/aggregate.hepta")
BUILDER=Path("/tmp/HeptaTorch-root-recovery-v1/core3670-checkout-v1/tools/current_runtime/combined_core3670_v3/frozen-builder")
TOOLCHAIN=Path("/run/heptatorch-core3670-recovered-toolchain-for-root-v1")
SUPERVISOR=Path("/workspace/HeptaTorch-root-completed-artifacts-v1/l1-success-archive-v1/primary-replay/success/native/observed/sampler-repository/tests/current_runtime_process.py")
BAD=("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def save(p,d):
 with p.open("x") as f:f.write(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n")
def read(p):
 b=p.lstat();need(stat.S_ISREG(b.st_mode) and b.st_nlink==1 and not p.is_symlink(),"regular complete input")
 raw=p.read_bytes();a=p.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")) and len(raw)==b.st_size,"stable full input");return raw
package=json.loads(gzip.decompress(base64.b64decode("__PAYLOAD__",validate=True)))
need(len(package["files"])==130,"entire frozen source population")
need(pin(read(PARENT))==dict(bytes=11625678,sha256="7bc2aca2e99936694dbf799e3eca58065b7b6b34c5f784cb668d3e4b4f8f2f00"),"complete original parent")
need(pin(read(SUPERVISOR))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"unchanged original process")
ROOT.mkdir(exist_ok=False);source=ROOT/"package";source.mkdir();rows={}
for name,row in sorted(package["files"].items()):
 p=Path(name);need(not p.is_absolute() and ".." not in p.parts,"relative source")
 b=base64.b64decode(row["data"],validate=True);need(pin(b)==row["pin"],"whole packed source")
 dest=source/p;dest.parent.mkdir(parents=True,exist_ok=True)
 with dest.open("xb") as f:f.write(b)
 dest.chmod(0o644);need(read(dest)==b,"full source readback");rows[name]=row["pin"]
save(ROOT/"stage.json",dict(schema="heptatorch.mse-loss3619.complete-stage.v3",files=rows,source=SOURCE))
sp=importlib.util.spec_from_file_location("original_process",SUPERVISOR);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
results={}
def phase(name,argv,timeout):
 logs=ROOT/name;logs.mkdir()
 save(logs/"request.json",dict(argv=argv,cwd=str(ROOT),timeout_seconds=timeout))
 t=P.execute(argv,logs,timeout,cwd=ROOT,mirror_stderr=True);save(logs/"terminal.json",t);results[name]=t
 for kind in ("stdout","stderr"):need(pin(read(logs/("runner."+kind)))==dict(bytes=t[kind+"_bytes"],sha256=t[kind+"_sha256"]),"complete phase stream")
 need(t["started"] and t["exit_code"]==0 and t["stdout_EOF"] and t["stderr_EOF"] and t["stderr_bytes"]==0 and not any(t.get(k) for k in BAD),"whole original terminal "+name)
 print(json.dumps(dict(phase=name,status="PASS",elapsed_seconds=t["elapsed_seconds"])),flush=True)
report=dict(schema="heptatorch.mse-loss3619.actual-source-and-pair.v3",status="FAIL_RETAINED",source=SOURCE,functions=3619,files=130,numerical_qualification=False,full_PyTorch_rewrite_complete=False)
try:
 phase("controller-verification",[sys.executable,"-I","-S","-B",str(source/"verify_build.py")],1200)
 argv=[sys.executable,"-I","-S","-B",str(source/"resource_build.py"),"--parent",str(PARENT),"--builder",str(BUILDER),"--compiler",str(TOOLCHAIN/"stack-module-compiler"),"--linker",str(TOOLCHAIN/"stack-linker-session"),"--supervisor",str(SUPERVISOR),"--repository",str(ROOT),"--output",str(ROOT/"native-sampled-v1")]
 phase("resource-process",argv,4000)
 result=json.loads(read(ROOT/"native-sampled-v1/report.json"))
 need(result["status"]=="PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY" and result["source"]==SOURCE and result["functions"]==3619 and result["all_original_resource_limits_preserved"] and result["whole_original_resource_implementation_unchanged"] and result["whole_original_supervisor_unchanged"] and result["all_inputs_unchanged"] and result["sample_count"]>0,"complete original paired resource gate")
 for name,want in rows.items():need(pin(read(source/name))==want,"all staged source unchanged")
 report.update(status="PASS_COMPLETE_MSE_SOURCE_AND_PAIRED_BUILD_ONLY",native=result["native"],units=result["units"],sample_count=result["sample_count"],all_staged_files_unchanged=True)
except BaseException:report["error"]=traceback.format_exc()
report["processes"]=results;save(ROOT/"report.json",report);print(json.dumps({k:v for k,v in report.items() if k!="processes"},sort_keys=True),flush=True)
raise SystemExit(report["status"]!="PASS_COMPLETE_MSE_SOURCE_AND_PAIRED_BUILD_ONLY")
