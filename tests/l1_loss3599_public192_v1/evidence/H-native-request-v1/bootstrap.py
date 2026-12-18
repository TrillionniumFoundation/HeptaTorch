from pathlib import Path
import hashlib,importlib.util,json,sys,traceback
root=Path("/tmp/HeptaTorch-l1-loss3599-public192-native-H-v1")
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(path,obj):
 with path.open("x") as f:f.write(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n")
payload=json.load(sys.stdin);need(len(payload["files"])==13,"complete frozen native observer package")
root.mkdir(parents=True,exist_ok=False);package=root/"package";package.mkdir()
for row in payload["files"]:
 rel=Path(row["path"]);need(len(rel.parts)==1 and not rel.is_absolute(),"ordinary source filename")
 raw=row["content"].encode();need(pin(raw)==dict(bytes=row["bytes"],sha256=row["sha256"]),"entire frozen source payload")
 path=package/rel
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o644);need(path.read_bytes()==raw and path.stat().st_nlink==1,"complete ordinary staged source")
base=Path("/tmp/HeptaTorch-l1-loss3599-native-H-v1/native-sampled-v1")
supervisor=base/"sampler-repository/tests/current_runtime_process.py"
need(pin(supervisor.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"complete original supervisor")
sp=importlib.util.spec_from_file_location("l1_native_original_process",supervisor);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
result=dict(schema="heptatorch.l1-loss3599.public192.H-native.v1",status="FAIL_RETAINED",phases=[],numerical_reference_join=False,whole_PyTorch_rewrite_complete=False)
def phase(name,argv,timeout):
 out=root/name;out.mkdir();save(out/"request.json",dict(argv=argv,cwd=str(root),timeout_seconds=timeout))
 terminal=P.execute(argv,out,timeout,cwd=root,mirror_stderr=True);save(out/"terminal.json",terminal);result["phases"].append(dict(name=name,terminal=terminal))
 need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete original "+name+" terminal")
 return terminal
try:
 phase("source-control",[sys.executable,"-I","-S","-B",str(package/"source_check.py")],1200)
 argv=[sys.executable,"-I","-S","-B",str(package/"run_native.py"),"--build-output",str(base),"--supervisor",str(supervisor),"--repository",str(root),"--output",str(root/"observed"),"--manifest-sha256",pin((package/"native-source-manifest.json").read_bytes())["sha256"]]
 phase("native-control",argv,1900)
 actual=json.loads((root/"observed/report.json").read_bytes())
 need(actual["status"]=="PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY" and actual["cases"]==192 and actual["cycles"]==288 and actual["snapshots"]==1680 and actual["frames"]==6624,"all complete public L1 observations")
 result.update(status="PASS_ALL_L1_PUBLIC192_NATIVE_OBSERVATIONS",source=actual["source"],native=actual["native"],cases=192,cycles=288,snapshots=1680,frames=6624,resource_report=pin((root/"observed/report.json").read_bytes()))
except BaseException:result["error"]=traceback.format_exc()
save(root/"report.json",result)
print(json.dumps({k:result.get(k) for k in ("status","cases","cycles","snapshots","frames","error")}),flush=True)
raise SystemExit(result["status"]!="PASS_ALL_L1_PUBLIC192_NATIVE_OBSERVATIONS")
