import importlib.util,json,pathlib,sys
r=pathlib.Path("/run/heptatorch-scalar66-powcompat3811-portable-recovery-v2");pkg=pathlib.Path("/run/heptatorch-scalar66-powcompat3811-portable-recovery-v2/repository/tools/current_runtime/optimizer_scalar66_powcompat3811_v1");repo=pathlib.Path("/run/heptatorch-scalar66-powcompat3811-portable-recovery-v2/repository")
spec=importlib.util.spec_from_file_location("portable3811_original_outer_supervisor",pkg/"basis-process.py");p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p;spec.loader.exec_module(p)
control=r/"actual-v1-control";control.mkdir(exist_ok=False)
argv=["/usr/bin/make","-f",str(pkg/"Makefile.inc"),"native3811-reproduce","HT3811_OUTPUT="+str(r/"actual-v1"),"HT3811_BETA27=1","HT3811_PYTHON="+sys.executable]
(control/"request-intent.json").write_text(json.dumps(dict(argv=argv,cwd=str(repo),timeout_seconds=1200,source_commit="d5942d464f5d3f931894789869e5c6cf62c07bdd",all_inputs_default_repository_archives=True),sort_keys=True,indent=2)+"\n")
terminal=p.execute(argv,control,1200,cwd=repo)
(control/"terminal.json").write_text(json.dumps(terminal,sort_keys=True,indent=2,allow_nan=False)+"\n")
print(json.dumps(terminal,sort_keys=True),flush=True)
assert terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"] and terminal["stderr_bytes"]==0
assert not any(terminal.get(k) for k in ("timed_out","execution_error","forced_cleanup","cleanup_errors","terminated_process_groups","running_descendants_after_cleanup"))
