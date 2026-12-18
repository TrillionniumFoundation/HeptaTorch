from pathlib import Path
import hashlib,importlib.util,json,sys,traceback
root=Path("/tmp/HeptaTorch-root-l1-public192-pure-H-v3")
compare=Path("/tmp/HeptaTorch-root-l1-public192-pure-v3-compare.py")
supervisor=Path("/tmp/HeptaTorch-l1-loss3599-publication-native-H-v2/native-sampled-v1/sampler-repository/tests/current_runtime_process.py")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
need(pin(compare.read_bytes())==dict(bytes=14817,sha256="e58a107717398efe2ae63f98403c728e1f061f874433b063b26f61b84e69120d"),"whole frozen comparer")
need(pin(supervisor.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original supervisor")
root.mkdir(exist_ok=False);logs=root/"process";logs.mkdir()
def save(p,d):
 with p.open("x") as f:f.write(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+"\n")
spec=importlib.util.spec_from_file_location("l1_original_process",supervisor);P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
ref=Path("/tmp/HeptaTorch-l1-loss3599-public192-reference-H-v1")
native=Path("/tmp/HeptaTorch-l1-loss3602-public192-native-H-v4")
argv=[sys.executable,"-I","-S","-B",str(compare),"--reference-root",str(ref/"actual"),"--native-root",str(native/"observed"),"--native-source",str(native/"package"),"--reference-source",str(ref/"package"),"--output",str(root/"observed"),"--expected-reference-sha256","67f84c76d46cc46415dfff7da4179bf25b9d2bcc42e2ce42ccfa60b7ec04157c","--expected-native-report-sha256","39942efc72bd08d4549e3be4ec9641fd56d9fa5e1cc553255edb91347da93af6","--expected-self-sha256","e58a107717398efe2ae63f98403c728e1f061f874433b063b26f61b84e69120d"]
save(root/"exact-request.json",dict(argv=argv,cwd=str(root),timeout_seconds=1800))
terminal=P.execute(argv,logs,1800,cwd=root,mirror_stderr=True);save(logs/"terminal.json",terminal)
result=dict(status="FAIL_RETAINED",process=terminal,Torch_executed=False,HIA_native_executed=False)
if (root/"observed/report.json").exists():
 raw=(root/"observed/report.json").read_bytes();d=json.loads(raw);result.update(comparison_report=pin(raw),comparison_status=d["status"],difference_count=d["difference_count"],counts=d["counts"])
 if terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0 and not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup")) and d["status"]=="PASS_L1_PUBLIC192_COMPLETE_REPLAY_AND_NUMERICS":result["status"]="PASS_COMPLETE_L1_PUBLIC192_SAVED_COMPARISON"
save(root/"report.json",result);print(json.dumps({k:v for k,v in result.items() if k!="process"},sort_keys=True),flush=True)
raise SystemExit(result["status"]!="PASS_COMPLETE_L1_PUBLIC192_SAVED_COMPARISON")
