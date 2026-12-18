"""Materialize weighted normal96 sources with the complete original sampled process/resource contract."""
import ast,hashlib,importlib.util,json,os,pathlib,stat,sys,traceback
P=payload
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=pathlib.Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and a.st_nlink==1 and not p.is_symlink(),"ordinary complete immutable input")
    b=p.read_bytes();z=p.lstat();need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input");return b
def write(p,b):
    p=pathlib.Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(read(p)==b,"complete create-only output")
def save(p,v):write(p,(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode())
def module(name,p):
    sp=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
def process_ok(r):
    return r["started"] and type(r["exit_code"]) is int and r["exit_code"]==0 and r["stdout_EOF"] and r["stderr_EOF"] and r["stderr_bytes"]==0 and not any(r.get(k) for k in ("timed_out","forced_cleanup","cleanup_errors","execution_error","resource_violation","terminated_process_groups","running_descendants_after_cleanup"))
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"actual isolated bootstrap")
root=pathlib.Path(P["root"]);root.mkdir(parents=True,exist_ok=False);source=root/"source";source.mkdir()
write(root/"bootstrap.py",P["bootstrap"].encode())
materialized={}
for name,row in P["files"].items():
    relative=pathlib.PurePosixPath(name)
    need(not relative.is_absolute() and ".." not in relative.parts and "." not in relative.parts and relative.as_posix()==name and len(relative.parts)>0,"contained complete relative source name")
    need(set(row) in ({"pin","content"},{"pin","source_path"}),"exact complete source transport variant")
    raw=row["content"].encode() if "content" in row else read(pathlib.Path(row["source_path"]))
    need(pin(raw)==row["pin"],"whole frozen native observer source");materialized[name]=raw
    if name.endswith(".py"):ast.parse(raw)
    write(source/name,raw)
result=dict(schema="heptatorch.class-index-weighted.saved-geometry3483.resource-native-observation.v3",status="FAIL_COMPLETE_NATIVE_OBSERVATION",
            native_application_executed=False,Torch_executed=False,numerical_qualification_granted=False,
            independent_fourteen_field_comparison_completed=False,whole_original_resource_and_process_contract_preserved=True)
try:
    supervisor=source/"current_runtime_process.py"
    need(pin(read(supervisor))==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original process supervisor")
    process=module("class_ce_original_source_process",supervisor)
    argv=[sys.executable,"-I","-S","-B","-u",str(source/"source_check.py"),"--report",str(root/"source-preflight.json")]
    save(root/"source-request.json",dict(argv=argv,cwd=str(root),timeout_seconds=300))
    directory=root/"source-process";directory.mkdir()
    receipt=process.execute(argv,directory,300,cwd=root,mirror_stderr=True);save(directory/"terminal.json",receipt)
    for ch in ("stdout","stderr"):need(pin(read(directory/("runner."+ch)))==dict(bytes=receipt[ch+"_bytes"],sha256=receipt[ch+"_sha256"]),"entire source process stream")
    need(process_ok(receipt),"complete original isolated source process gates")
    preflight=json.loads(read(root/"source-preflight.json"))
    need(preflight["status"]=="PASS_COMPLETE_WEIGHTED_NATIVE_OBSERVER_SOURCES" and preflight["cases"]==96 and preflight["cycles"]==192 and preflight["snapshots"]==1602 and preflight["rejection_cases"]==0 and len(preflight["source_corruption_controls"])==12 and all(r["status"]=="REJECTED" for r in preflight["source_corruption_controls"]),"all full weighted normal96 source gates and source corruptions")
    need(preflight["complete_driver_inverse_edits"]==8 and preflight["complete_run_inverse_edits"]==7 and preflight["complete_native_gate_inverse_edits"]==5 and preflight["complete_resource_gate_inverse_edits"]==12 and preflight["complete_current_cold_controller_inverses"]==[4,2] and preflight["complete_original_cold_controller_inverses"]==[10,8] and preflight["complete_resource_input_count_inverse_edits"]==1,"all complete weighted consumer and producer inverse gates")
    need(preflight["original203_and12_regression_driver_unchanged"] is True and preflight["original203_and12_current_image_regression_pending"] is True,"old regression retained without premature qualification")
    original_preflight=preflight["complete_original66_source_admission"]
    need(original_preflight["status"]=="PASS_COMPLETE_NATIVE_OBSERVER_SOURCES" and original_preflight["cases"]==203 and original_preflight["rejection_cases"]==12 and len(original_preflight["corruption_controls"])==13 and {r["name"] for r in original_preflight["corruption_controls"]}=={"observer.py","owner_client.py","lifetime.py","memory.py","paired_admission.py","cases.json","driver.py","current_runtime_process.py","protocol_contract.py","protocol-source-v3.json","graph-retention-bodies-v4.json","pre-backward-owner-fixture-v4.json","protocol_owner_controls.py"},"all eight original and five additional actual damaged-source controls")
    need(original_preflight["graph_retention_controls"]["status"]=="PASS_COMPLETE_PRE_BACKWARD_GRAPH_AND_TWELVE_PHYSICAL_CORRUPTIONS" and len(original_preflight["graph_retention_controls"]["negative_controls"])==12 and original_preflight["graph_retention_controls"]["expected_partial"]==[10,3,0,3],"complete original graph prediction and all twelve actual damaged Owner controls")
    need(original_preflight["deterministic_original_watched_iterations"]==3 and original_preflight["whole_original_driver_inverse"] is True,"all three deterministic original watched-set iterations with complete driver inverse")
    need(original_preflight["whole_original_paired_reader_inverse"] is True and len(original_preflight["joint_source_corruption_controls"])==6 and original_preflight["private_source_bridge_controls"]["complete_proof"]["current_closure_count"]==124 and original_preflight["private_source_bridge_controls"]["complete_proof"]["original_return_closure_count"]==109 and len(original_preflight["private_source_bridge_controls"]["negative_controls"])==6,"complete current3471 admission and entire private source return path")
    result["source_process"]=receipt;result["source_preflight"]=pin(read(root/"source-preflight.json"))
    sampler=root/"sampler-repository";rpath=sampler/"tools/ci/common2699_original_groups_v1/resource.py"
    write(rpath,read(source/"resource.py"));write(sampler/"tests/current_runtime_process.py",read(supervisor))
    need(pin(read(rpath))==dict(bytes=7709,sha256="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"),"whole original dynamic resource sampler")
    resource=module("class_ce_exact_original_resources",rpath)
    limits=dict(schema="heptatorch.class-index-ce.native-observation-resource.v1",startup_disk_bytes=8<<30,disk_reserve_bytes=2<<30,
        startup_memory_bytes=3<<30,memory_reserve_bytes=2<<30,group_output_cap_bytes=4<<30,stop_before_group_bytes=3584<<20,
        sample_interval_seconds=2,timeout_seconds=3600)
    diskroot=pathlib.Path(P["source_repository"]);initial=resource.observation(diskroot,root)
    save(root/"resource-start.json",dict(profile=limits,actual=initial))
    need(resource.violation(initial,limits,startup=True) is None,"every original resource startup predicate")
    argv=[sys.executable,"-I","-S","-B","-u",str(source/"run.py"),"--output",str(root/"native")]
    save(root/"native-request.json",dict(argv=argv,cwd=str(sampler),timeout_seconds=3600,profile=limits))
    print(json.dumps(dict(status="STARTING_COMPLETE_WEIGHTED96_NORMAL_NATIVE",source_preflight=result["source_preflight"])),flush=True)
    result["native_application_executed"]=True
    receipt=resource.execute(argv,root/"control",3600,diskroot,root,limits);save(root/"control/terminal.json",receipt)
    result["process"]=receipt
    for ch in ("stdout","stderr"):need(pin(read(root/"control"/("runner."+ch)))==dict(bytes=receipt[ch+"_bytes"],sha256=receipt[ch+"_sha256"]),"complete original native observation stream")
    sampled=json.loads(read(root/"control/resource-report.json"));derived,inverse=resource.derived_process()
    need(read(root/"control/complete-process-derived.py")==derived and json.loads(read(root/"control/complete-process-inverse.json"))==inverse==sampled["complete_original_process_inverse"],"whole original PID/EOF/cleanup process restored")
    final=resource.observation(diskroot,root)
    need(sampled["profile"]==limits and sampled["sample_count"]>0 and sampled["final_resource_violation"] is None and sampled["actual_process_resource_violation"] is None and resource.violation(final,limits) is None and sampled["minima"]["disk_free_bytes"]>=limits["disk_reserve_bytes"] and sampled["minima"]["memory_available_bytes"]>=limits["memory_reserve_bytes"] and max(sampled["peaks"]["group_logical_bytes"],sampled["peaks"]["group_allocated_bytes"])<limits["stop_before_group_bytes"],"all original resource samples and final limits")
    result["resources"]=pin(read(root/"control/resource-report.json"));result["final_resource"]=final
    report=json.loads(read(root/"native/report.json"));result["native_report"]=pin(read(root/"native/report.json"));result["native_summary"]=json.loads(read(root/"native/summary.json"))
    for name,row in P["files"].items():
        need(read(source/name)==materialized[name],"all exact executing input files unchanged")
        if "source_path" in row:need(read(pathlib.Path(row["source_path"]))==materialized[name],"entire prior immutable source transport unchanged")
    need(process_ok(receipt),"all original native process, actual PID, cleanup and full EOF gates")
    need(report["status"]=="PASS_COMPLETE_NATIVE_OBSERVATION_ONLY" and report["cases"]==96 and report["rejection_cases"]==0 and report["snapshots"]==1602 and report["backward_cycles"]==192,"all frozen normal weighted cases and complete original observation lifetimes")
    result["status"]="PASS_COMPLETE_WEIGHTED96_NORMAL_NATIVE_OBSERVATION_ONLY"
except BaseException:result["error"]=traceback.format_exc()
save(root/"report.json",result)
print(json.dumps({k:result[k] for k in ("status","native_application_executed","Torch_executed","numerical_qualification_granted")}),flush=True)
raise SystemExit(0 if result["status"]=="PASS_COMPLETE_WEIGHTED96_NORMAL_NATIVE_OBSERVATION_ONLY" else 1)
