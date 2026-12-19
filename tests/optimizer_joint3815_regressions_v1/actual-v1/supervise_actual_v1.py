import importlib.util,json,pathlib,sys
R=pathlib.Path("/run/heptatorch-scalar66-joint3815-regression-v1");PACKAGE=R/"package"
spec=importlib.util.spec_from_file_location("joint3815_outer_original_supervisor",PACKAGE/"basis-process.py");P=importlib.util.module_from_spec(spec);sys.modules[spec.name]=P;spec.loader.exec_module(P)
control=R/"actual-v1-control";control.mkdir(exist_ok=False)
shared=pathlib.Path("/run/heptatorch-f64-leafview-joint3815-recovery-v2")
fixed=pathlib.Path("/run/heptatorch-scalar66-powcompat3811-portable-recovery-v2/actual-v1/work/inputs")
argv=[sys.executable,"-I","-S","-B",str(PACKAGE/"run_all.py"),"--root",str(shared),"--build-basis","/run/heptatorch-root-reset-recovery-v2/base","--parent","/run/heptatorch-scalar66-powcompat3811-v1/source-v2/aggregate.hepta","--basis-source",str(shared/"fixed-inputs/source3786.hepta"),"--reference48",str(fixed/"fixed48-reference.json"),"--reference8",str(fixed/"fixed65-wide8-reference.json"),"--reference-beta27",str(fixed/"fixed-beta27-reference.json"),"--output",str(R/"actual-v1")]
(control/"request-intent.json").write_text(json.dumps(dict(argv=argv,cwd=str(R),timeout_seconds=1200,source_commit="78d9b386ffe261ce0f1e98d5b4351a22eedf03ce",existing_build_recompiled=False),sort_keys=True,indent=2)+"\n")
terminal=P.execute(argv,control,1200,cwd=R)
(control/"terminal.json").write_text(json.dumps(terminal,sort_keys=True,indent=2,allow_nan=False)+"\n")
print(json.dumps(terminal,sort_keys=True),flush=True)
assert terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0
assert not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
