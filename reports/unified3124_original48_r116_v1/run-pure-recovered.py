#!/usr/bin/env python3
from pathlib import Path
import hashlib,importlib.util,json,sys
R=Path("/dev/shm/heptatorch-root-unified3124-regressions-r116-v1");O=R/"observer48";P=R/"project48";N=R/"original48/native";OUT=R/"original48/pure-after-recovery-v2"
A=Path("/workspace/scratch/26f138161a0c/unified3124-r116-results");LOG=R/"original48/process-pure-after-recovery-v2";LOG.mkdir(exist_ok=False)
pin=lambda b:dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
proc=P/"tests/current_runtime_process.py";assert pin(proc.read_bytes())==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
s=importlib.util.spec_from_file_location("root_original48_recovery_pure_original_process",proc);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
argv=[sys.executable,"-I","-S","-B",str(O/"pure.py"),"--project",str(P),"--native",str(N),"--reference",str(P/"reference/observations.jsonl.gz"),"--reference-report",str(P/"reference/report.json"),"--output",str(OUT)]
dump(LOG/"request.json",dict(argv=argv,timeout_seconds=1200,new_validation_scope="independent pure validation of completely restored original native5212",original_interrupted_pure_terminal="UNKNOWN",native_reexecuted=False))
r=m.execute(argv,LOG,1200,cwd=R,mirror_stderr=True);dump(LOG/"terminal.json",r)
assert r["started"] and r["stdout_EOF"] and r["stderr_EOF"] and not r["forced_cleanup"] and not r["cleanup_errors"]
capture=R/"original48/process-capture-pure-after-recovery-v2";capture.mkdir(exist_ok=False)
archive=A/"HeptaTorch_Unified3124_Original48_PureRecovered_r116_v2.zip"
cmd=[sys.executable,"-I","-S","-B",str(O/"archive.py"),"--root",str(OUT),"--include",str(LOG),"--include",str(O),"--include",str(P/"tests"),"--include",str(P/"tools"),"--include",str(P/"reference"),"--include",str(Path(__file__)),"--output",str(archive)]
dump(capture/"request.json",dict(argv=cmd,timeout_seconds=900));c=m.execute(cmd,capture,900,cwd=R,mirror_stderr=True);dump(capture/"terminal.json",c)
assert c["exit_code"]==0 and c["stdout_EOF"] and c["stderr_EOF"] and not c["forced_cleanup"]
actual=json.loads((OUT/"report.json").read_bytes())
summary=dict(schema="heptatorch.original48.recovered-independent-pure.r116.v2",status=actual["status"],actual_original_process=r,capture_original_process=c,report=pin((OUT/"report.json").read_bytes()),summary={k:actual[k] for k in ["cases","frames","complete_Owner_observations","cumulative_raw_Owner_bytes","process_events","Torch_import_events","native_children_started","original_native_failures_preserved","original_observed_gaps","original_native_numerical_PASS"]},original_interrupted_pure_terminal="UNKNOWN",old_native_originals_reexecuted=False,all_native_originals_restored_from_complete_Library_archive=True,full_pytorch_rewrite_complete=False)
dump(A/"original48-pure-recovered-summary.json",summary);print(json.dumps(summary,sort_keys=True),flush=True)
assert r["exit_code"]==0 and actual["original_native_numerical_PASS"] and actual["original_observed_gaps"]==0 and actual["cases"]==48
