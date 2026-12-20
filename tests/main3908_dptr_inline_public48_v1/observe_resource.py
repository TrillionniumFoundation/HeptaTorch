#!/usr/bin/env python3
"""Apply the unchanged original resource and process gate to public observations."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import stat
import sys
import traceback

HERE=Path(__file__).resolve().parent
RESOURCE={'bytes':7709,'sha256':'20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3'}
SUPERVISOR={'bytes':9586,'sha256':'36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523'}
LIMITS={'schema':'heptatorch.f32-triple3410.paired-resource.v1','startup_disk_bytes':8589934592,
 'disk_reserve_bytes':2147483648,'startup_memory_bytes':3221225472,'memory_reserve_bytes':2147483648,
 'group_output_cap_bytes':4294967296,'stop_before_group_bytes':3758096384,'sample_interval_seconds':2,'timeout_seconds':3600}
BAD=('timed_out','error','execution_error','resource_violation','forced_cleanup','cleanup_errors',
     'terminated_process_groups','running_descendants_after_cleanup')
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def read(path):
    path=Path(path);a=path.lstat();need(stat.S_ISREG(a.st_mode) and not path.is_symlink() and a.st_nlink==1,'ordinary whole input')
    raw=path.read_bytes();z=path.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')),'stable whole input')
    return raw
def save(path,value):
    with path.open('x') as stream:stream.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("binding","repository","output"):p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--profile",choices=("f32step16","f64step16"),required=True)
    p.add_argument("--side",choices=("a","b"),required=True)
    p.add_argument("--binding-sha256",required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated original supervision")
    a.output=a.output.absolute();a.output.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.step3884.float-step32-native-resource.v1",
        status="FAIL_RETAINED",side=a.side,profile=a.profile,process=None,
        independent_reference_join=False,whole_PyTorch_rewrite_complete=False)
    inputs={}
    try:
        def admit(path,want=None):
            raw=read(path);actual=pin(raw)
            if want is not None:need(actual==want,"whole admitted input "+str(path))
            inputs[str(Path(path).resolve())]=actual;return raw
        helpers=admit(HERE/"common.py",dict(bytes=3799,sha256="5d615c689a49fd8418bb6bfee7e88426abf864a0b29e87882e3ff519c6851988"))
        spec=importlib.util.spec_from_file_location("step3884_resource_complete_helpers",HERE/"common.py")
        G=importlib.util.module_from_spec(spec)
        exec(compile(helpers,str(HERE/"common.py"),"exec",dont_inherit=True,optimize=0),G.__dict__)
        G.environment()
        contract_raw=admit(HERE/"contract.json");contract=G.decode(contract_raw)
        need(contract["source"]==G.SOURCE and contract["execution_enabled"] is True,"current activated application")
        for name,want in contract["local_inputs"].items():admit(G.relative(HERE,name),want)
        binding_raw=admit(a.binding)
        need(pin(binding_raw)["sha256"]==a.binding_sha256,"complete explicit current image binding")
        binding=G.decode(binding_raw)
        need(binding["source"]==G.SOURCE and binding["native_producer_contract"]==contract["native_producer"]["contract"],
             "same independent current3908 producer")
        resource=admit(HERE/"basis-resource.py",RESOURCE)
        supervisor=admit(HERE/"basis-supervisor.py",SUPERVISOR)
        sampler=a.output/"sampler-repository"
        rpath=sampler/"tools/ci/common2699_original_groups_v1/resource.py"
        spath=sampler/"tests/current_runtime_process.py"
        for path,raw in ((rpath,resource),(spath,supervisor)):
            path.parent.mkdir(parents=True,exist_ok=True)
            with path.open("xb") as f:f.write(raw)
            path.chmod(0o644);admit(path,pin(raw))
        spec=importlib.util.spec_from_file_location("step3884_original_sampled_resources",rpath)
        P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
        need(P.ROOT==sampler and P.ORIGINAL==spath,"entire original resource source relocation")
        startup=P.observation(a.repository,a.output)
        need(P.violation(startup,LIMITS,startup=True) is None,"all original startup budgets")
        save(a.output/"resource-start.json",dict(profile=LIMITS,actual=startup))
        observed=a.output/"native"
        argv=[sys.executable,"-I","-S","-B",str(HERE/"run_native.py"),
              "--profile",a.profile,"--side",a.side,"--binding",str(a.binding.absolute()),
              "--binding-sha256",a.binding_sha256,"--output",str(observed)]
        save(a.output/"request.json",dict(argv=argv,timeout_seconds=1200,cwd=str(sampler)))
        terminal=P.execute(argv,a.output/"control",1200,root=a.repository,group_output=a.output,limits=LIMITS)
        save(a.output/"control/terminal.json",terminal);report["process"]=terminal
        for stream in ("stdout","stderr"):
            need(pin(read(a.output/"control"/("runner."+stream)))==
                 dict(bytes=terminal[stream+"_bytes"],sha256=terminal[stream+"_sha256"]),
                 "complete original observer process streams")
        raw=None;actual=None
        if (observed/"report.json").is_file():
            raw=admit(observed/"report.json");actual=G.decode(raw)
            report["native_report"]=pin(raw)
            report["actual_observer_status"]=actual["status"]
            report["actual_failed_cases"]=actual.get("failed_cases")
            report["actual_native_case_processes"]=actual.get("native_case_processes_actual")
        resource_raw=admit(a.output/"control/resource-report.json");resources=G.decode(resource_raw)
        report["resource_report"]=pin(resource_raw)
        final=P.observation(a.repository,a.output)
        need(terminal["started"] and terminal["exit_code"]==0 and terminal["stdout_EOF"] and terminal["stderr_EOF"]
             and terminal["stderr_bytes"]==0 and terminal["timeout_seconds"]==1200
             and not any(terminal.get(k) for k in BAD),
             "complete unchanged original native observation terminal predicates")
        declared=contract["profiles"][a.profile]
        need(actual is not None and actual["status"]==declared["native_success_status"]
             and (actual["cases"],actual["cycles"],actual["snapshots"],actual["frames"])==
                 (declared["case_count"],declared["cycle_count"],declared["snapshot_count"],declared["frame_count"])
             and actual["native_case_processes_actual"]==declared["case_count"]
             and not actual["failed_cases"] and actual["only_public_protocol_used"]
             and not actual["process_memory_accessed"],"every original complete public observation")
        need(resources["profile"]==LIMITS and resources["sample_count"]>0
             and resources["final_resource_violation"] is None
             and resources["actual_process_resource_violation"] is None
             and P.violation(final,LIMITS) is None,"all unchanged original sampled resource limits")
        inverse=resources["complete_original_process_inverse"]
        need(inverse["complete_original_file_inverse"] and
             inverse["original_PID_incarnation_pidfd_cleanup_and_two_stream_EOF_logic_unchanged"],
             "entire original process implementation inverse")
        for path,want in inputs.items():need(pin(read(path))==want,"all full public observer inputs unchanged")
        report.update(status="PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY",source=actual["source"],native=actual["native"],
            cases=actual["cases"],cycles=actual["cycles"],snapshots=actual["snapshots"],frames=actual["frames"],
            native_case_processes_actual=actual["native_case_processes_actual"],native_report=pin(raw),
            resource_report=pin(resource_raw),contract=pin(contract_raw),inputs=inputs,all_inputs_unchanged=True,
            original_resource_limits_unchanged=True,whole_original_supervisor_preserved=True,
            only_public_protocol_used=True,process_memory_accessed=False,HIA_native_executed=True,
            Torch_executed=False,sample_count=resources["sample_count"])
    except BaseException:report["error"]=traceback.format_exc()
    save(a.output/"report.json",report)
    print(json.dumps({k:report.get(k) for k in ("status","profile","side","cases","cycles","snapshots","frames","error")}),flush=True)
    return int(report["status"]!="PASS_RESOURCE_OBSERVED_PUBLIC_NATIVE_ONLY")

if __name__=="__main__":raise SystemExit(main())
