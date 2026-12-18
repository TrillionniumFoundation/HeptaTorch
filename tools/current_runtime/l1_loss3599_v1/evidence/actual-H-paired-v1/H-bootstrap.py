from pathlib import Path
import hashlib,importlib.util,json,os,sys
root=Path("/tmp/HeptaTorch-l1-loss3599-native-H-v1")
payload=json.load(sys.stdin)
def need(ok,msg):
 if not ok:raise ValueError(msg)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
need(len(payload["files"])==23,"complete frozen L1 source and native controller population")
root.mkdir(parents=True,exist_ok=False); package=root/"package";package.mkdir()
for row in payload["files"]:
 rel=Path(row["path"]);need(not rel.is_absolute() and ".." not in rel.parts,"ordinary relative source")
 raw=row["content"].encode();need(pin(raw)==dict(bytes=row["bytes"],sha256=row["sha256"]),"complete payload pin")
 path=package/rel;path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
 path.chmod(0o644);need(path.read_bytes()==raw and path.stat().st_nlink==1,"whole staged source")
base=Path("/tmp/HeptaTorch-weighted-rmsprop3595-saved-native-H-v2/native-sampled-v1")
supervisor=base/"sampler-repository/tests/current_runtime_process.py"
need(pin(supervisor.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original supervisor")
sp=importlib.util.spec_from_file_location("l1_original_supervisor",supervisor);P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P)
def save(path,d):path.write_text(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n")
def phase(name,argv,timeout):
 out=root/name;out.mkdir();save(out/"request.json",dict(argv=argv,cwd=str(root),timeout_seconds=timeout))
 terminal=P.execute(argv,out,timeout,cwd=root,mirror_stderr=True);save(out/"terminal.json",terminal)
 need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")),"complete original phase terminal")
 return terminal
validation=phase("controller-verification",[sys.executable,"-I","-S","-B",str(package/"verify_build.py")],1200)
argv=[sys.executable,"-I","-S","-B",str(package/"resource_build.py"),"--parent",str(base/"build/source/aggregate.hepta"),"--builder",str(base/"build/builder"),"--compiler",str(base/"build/native-first/toolchain/stack-module-compiler"),"--linker",str(base/"build/native-first/toolchain/stack-linker-session"),"--supervisor",str(supervisor),"--repository",str(root),"--output",str(root/"native-sampled-v1")]
terminal=phase("paired-control",argv,4000)
report=json.loads((root/"native-sampled-v1/report.json").read_bytes());need(report["status"]=="PASS_RESOURCE_OBSERVED_PAIRED_PUBLIC_RUNTIME_BUILD_ONLY","complete sampled paired build")
summary=dict(schema="heptatorch.l1-loss3599.H-stage-and-pair.v1",status="PASS_COMPLETE_L1_SOURCE_AND_PAIRED_BUILD_ONLY",files=23,source=report["source"],native=report["native"],functions=3599,units=report["units"],sample_count=report["sample_count"],controller_verification=validation,process=terminal,numerical_qualification=False,full_PyTorch_rewrite_complete=False)
save(root/"report.json",summary)
print(json.dumps({k:summary[k] for k in ("status","source","native","functions","units","sample_count")}),flush=True)
