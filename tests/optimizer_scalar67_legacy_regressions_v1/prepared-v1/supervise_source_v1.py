from pathlib import Path
import importlib.util,json,sys,hashlib
R=Path("/run/heptatorch-scalar67-legacy-regressions-v1");P=R/"package";O=R/"source-admission-v1";O.mkdir(exist_ok=False);C=O/"control";C.mkdir()
raw=(P/"basis-process.py").read_bytes();assert len(raw)==9586 and hashlib.sha256(raw).hexdigest()=="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
s=importlib.util.spec_from_file_location("scalar67legacy_original_source_supervisor",P/"basis-process.py");m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
argv=[sys.executable,"-I","-S","-B",str(P/"check_source.py"),"--root","/run/heptatorch-optimizer-step64-workbench-v1","--build-basis","/run/heptatorch-scalar66-powcompat3811-portable-recovery-v2/actual-v1/restored-base","--parent","/run/heptatorch-scalar66-powcompat3811-v1/source-v2/aggregate.hepta","--output",str(O/"report.json")]
(C/"request-intent.json").write_text(json.dumps(dict(argv=argv,timeout_seconds=1200,cwd=str(R)),sort_keys=True,indent=2)+"\n")
t=m.execute(argv,C,1200,cwd=R);(C/"terminal.json").write_text(json.dumps(t,sort_keys=True,indent=2)+"\n")
print(json.dumps(t,sort_keys=True),flush=True)
assert t["started"]and t["exit_code"]==0 and t["stdout_EOF"]and t["stderr_EOF"]and t["stderr_bytes"]==0
assert not any(t.get(k)for k in("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
