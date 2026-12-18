#!/usr/bin/env python3
"""Run the new portable source-derived3478 double-cold profile in a fresh directory."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import platform
import resource
import shutil
import signal
import stat
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
PROFILE = "SOURCE_DERIVED_FRESH_COLD_3478"
SOURCE_PACKAGE = "tools/current_runtime/portable_training3478_source_v1"
COLD_PACKAGE = "tools/current_runtime/portable_training3478_cold_v1"
CONTROLLER_PACKAGE = "tools/ci/portable_training3478_cold_v1"
COLD_LOCK = "939f56c31888721ef3f8a2de93c5976e01adfca88b3199b78cc13e6d0a366a7f"
SOURCE_LOCK = "f977c4066b11736354742a0cc1d2c8b91f4db19f6ec45a240250f073705a4ed5"
CUSTODY = {"bytes":6107,"sha256":"901d687e8a4a3497fad72facb038eae0d049c83ff2eaf191a9811e1dde609917"}
DISK_FLOOR = 20*(1<<30)
INITIAL_FREE = 21*(1<<30)
ADDRESS_SPACE_LIMIT = 4*(1<<30)
DEADLINES = {"source-materialization":1200,"cold-a":7200,"bind-a":1200,"cold-b":7200,"bind-b":1200,"pair":1800}
IDENTITY_FIELDS = ("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")

def need(value, message):
    if not value: raise AssertionError(message)

def same(a,b):
    return json.dumps(a,sort_keys=True,separators=(",",":"),allow_nan=False)==json.dumps(b,sort_keys=True,separators=(",",":"),allow_nan=False)

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def parse(raw):
    def pairs(items):
        value={}
        for name,item in items:
            need(name not in value,"duplicate JSON key")
            value[name]=item
        return value
    def bad(value): raise AssertionError("nonfinite JSON")
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def read(path,expected=None,mode=None):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path,"canonical source or result file")
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"independent ordinary file")
    identity={name:getattr(before,name)for name in IDENTITY_FIELDS}
    with path.open("rb")as stream:
        need({name:getattr(os.fstat(stream.fileno()),name)for name in IDENTITY_FIELDS}==identity,"whole opened file")
        raw=stream.read()
        need({name:getattr(os.fstat(stream.fileno()),name)for name in IDENTITY_FIELDS}==identity,"whole stable open file")
    need({name:getattr(path.lstat(),name)for name in IDENTITY_FIELDS}==identity and len(raw)==before.st_size,"whole stable file")
    if expected is not None: need(type(expected["bytes"])is int and same(pin(raw),{name:expected[name]for name in("bytes","sha256")}),"complete pinned file")
    if mode is not None: need(type(mode)is int and stat.S_IMODE(before.st_mode)==mode,"complete fixed mode")
    return raw,{"path":str(path),**pin(raw),"mode":stat.S_IMODE(before.st_mode),"physical_identity":identity}

def save(path,value):
    path=Path(path);raw=value if type(value)is bytes else encoded(value)
    need(path.is_absolute() and path.parent.resolve(strict=True)==path.parent and not path.exists() and not path.is_symlink(),"fresh output")
    with path.open("xb")as stream: stream.write(raw)
    path.chmod(0o644)
    actual,row=read(path,pin(raw),0o644)
    need(actual==raw,"complete saved bytes")
    return row

def relative(value):
    path=PurePosixPath(value)
    need(type(value)is str and value and not path.is_absolute() and str(path)==value and ".."not in path.parts and "\\"not in value,"canonical locked relative path")
    return path

def verify_inputs(repository,expected):
    repository=Path(repository)
    need(repository.is_absolute() and repository.resolve(strict=True)==repository and repository.is_dir(),"canonical repository")
    path=repository/CONTROLLER_PACKAGE/"inputs.json"
    raw,row=read(path,mode=0o644)
    need(type(expected)is str and len(expected)==64 and pin(raw)["sha256"]==expected,"whole caller-pinned pipeline lock")
    lock=parse(raw)
    need(lock["schema"]=="heptatorch.portable3478.double-cold-controller-inputs.v1" and lock["profile"]==PROFILE,"separate portable double-cold profile")
    need(lock["source_lock_sha256"]==SOURCE_LOCK and lock["cold_lock_sha256"]==COLD_LOCK,"fixed complete source and cold locks")
    need(type(lock["file_count"])is int and len(lock["files"])==lock["file_count"],"all locked controller inputs")
    required={CONTROLLER_PACKAGE+"/"+name for name in("run.py","deployment.py")}
    required|={COLD_PACKAGE+"/"+name for name in("build.py","custody.py","builder_adapter.py","binding.py","source_binding.py","inputs.json")}
    required|={SOURCE_PACKAGE+"/"+name for name in("materialize.py","common.py","admission.py","inputs.json","capsule-manifest.json")}
    required|={SOURCE_PACKAGE+"/inputs/source-capsule.tar.xz.part-%03d"%i for i in range(10)}
    required.add("tools/ci/package_evidence_v1.py")
    need(set(lock["files"])==required,"exact complete pipeline closure")
    inputs={}
    for name,want in sorted(lock["files"].items()):
        relative(name)
        _,inputs[name]=read(repository/name,want,want["mode"])
    need(inputs[COLD_PACKAGE+"/inputs.json"]["sha256"]==COLD_LOCK and inputs[SOURCE_PACKAGE+"/inputs.json"]["sha256"]==SOURCE_LOCK,"both actual package locks")
    inputs[CONTROLLER_PACKAGE+"/inputs.json"]=row
    return lock,inputs

def copied_inputs(repository,target,inputs):
    need(not target.exists() and target.parent.resolve(strict=True)==target.parent,"fresh fixed-input directory")
    target.mkdir()
    result={}
    for name,old in sorted(inputs.items()):
        raw,current=read(repository/name,old,old["mode"])
        need(same(current,old),"all original source inputs still have their observed identity")
        path=target/name;path.parent.mkdir(parents=True,exist_ok=True)
        with path.open("xb")as stream:stream.write(raw)
        path.chmod(old["mode"])
        observed,row=read(path,old,old["mode"])
        need(observed==raw and (row["physical_identity"]["st_dev"],row["physical_identity"]["st_ino"])!=(old["physical_identity"]["st_dev"],old["physical_identity"]["st_ino"]),"independent whole source copy")
        result[name]=row
    return result

def limits():
    need(sys.platform.startswith("linux") and platform.machine()in("x86_64","AMD64"),"new x86-64 Linux execution")
    before=resource.getrlimit(resource.RLIMIT_AS)
    need(before[1]==resource.RLIM_INFINITY or before[1]>=ADDRESS_SPACE_LIMIT,"do not widen a stricter host memory limit")
    need(before[0]==resource.RLIM_INFINITY or before[0]>=ADDRESS_SPACE_LIMIT,"original host address-space floor")
    resource.setrlimit(resource.RLIMIT_AS,(ADDRESS_SPACE_LIMIT,ADDRESS_SPACE_LIMIT))
    allowed=sorted(os.sched_getaffinity(0));need(allowed,"one available CPU")
    os.sched_setaffinity(0,{allowed[0]})
    after=resource.getrlimit(resource.RLIMIT_AS)
    need(after==(ADDRESS_SPACE_LIMIT,ADDRESS_SPACE_LIMIT)and len(os.sched_getaffinity(0))==1,"actual one-CPU and four-GiB address-space limits")
    return {"prior_RLIMIT_AS":list(before),"actual_RLIMIT_AS":list(after),"actual_cpu_affinity":sorted(os.sched_getaffinity(0)),"this_is_not_a_claim_about_host_cgroup_RSS_accounting":True}

def disk(path,initial):
    need(type(initial)is bool,"explicit disk phase")
    required=INITIAL_FREE if initial else DISK_FLOOR
    free=shutil.disk_usage(path).free
    result={"path":str(path),"free_bytes":free,"original_floor_bytes":DISK_FLOOR,"initial_work_reserve_bytes":(1<<30)if initial else 0,"required_free_bytes":required,"passed":free>=required}
    need(result["passed"],"original20GiB disk floor plus initial1GiB reserve")
    return result

def stage(directory,argv,timeout,*,cwd=Path("/tmp")):
    need(type(timeout)is int and timeout>0,"finite outer deadline")
    need(type(argv)is list and all(type(x)is str for x in argv)and argv,"complete explicit argv")
    directory.mkdir(parents=True,exist_ok=False)
    save(directory/"request.json",{"argv":argv,"cwd":str(cwd),"timeout_seconds":timeout})
    started=time.monotonic();child=None;out=b"";err=b"";timed=False;complete=False
    cleanup={"requested":False,"bounded_communicate_seconds":15,"finished":None,"killpg":None}
    prefix_records=[]
    def timeout_prefixes(error,label):
        nonlocal out,err
        row={"label":label,"stdout_supplied":error.output is not None,"stderr_supplied":error.stderr is not None}
        for name,value in (("stdout",error.output),("stderr",error.stderr)):
            need(value is None or type(value)is bytes,"unaltered binary timeout output")
            raw=b"" if value is None else value
            save(directory/(label+"."+name),raw)
            row[name]=pin(raw)
            previous=out if name=="stdout" else err
            row[name+"_extends_previous_prefix"]=raw.startswith(previous) if value is not None else None
            # communicate returns its accumulated prefix; do not concatenate it twice.
            # Every earlier exception prefix remains independently preserved above.
            if value is not None:
                if name=="stdout":out=raw
                else:err=raw
        prefix_records.append(row)
    try:
        child=subprocess.Popen(argv,cwd=cwd,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
        try:
            out,err=child.communicate(timeout=timeout);complete=True
        except subprocess.TimeoutExpired as first_timeout:
            timed=True;timeout_prefixes(first_timeout,"initial-timeout")
            cleanup["requested"]=True
            try:
                os.killpg(child.pid,signal.SIGKILL)
                cleanup["killpg"]={"result":"SIGNAL_SENT","signal":int(signal.SIGKILL)}
            except ProcessLookupError:
                cleanup["killpg"]={"result":"PROCESS_GROUP_ALREADY_ABSENT","signal":int(signal.SIGKILL)}
            except OSError as kill_error:
                cleanup["killpg"]={"result":"SIGNAL_ERROR","errno":kill_error.errno,"message":str(kill_error)}
            try:
                out,err=child.communicate(timeout=15);complete=True;cleanup["finished"]=True
            except subprocess.TimeoutExpired as cleanup_timeout:
                timeout_prefixes(cleanup_timeout,"cleanup-timeout")
                cleanup["finished"]=False
                # Poll is an observation, not an invented successful wait/EOF.
                save(directory/"stdout",out);save(directory/"stderr",err)
                save(directory/"terminal.json",{
                    "argv":argv,"pid":child.pid,"exit_code":child.poll(),
                    "stdout_EOF":False,"stderr_EOF":False,"complete_terminal":False,
                    "timed_out":True,"stdout":pin(out),"stderr":pin(err),
                    "output_prefixes_only":True,"cleanup":cleanup,
                    "timeout_prefixes":prefix_records,"elapsed_seconds":time.monotonic()-started})
                raise RuntimeError("bounded post-kill communication incomplete; raw prefixes retained and EOF unknown") from cleanup_timeout
        save(directory/"stdout",out);save(directory/"stderr",err)
        receipt={"argv":argv,"pid":child.pid,"exit_code":child.returncode,"stdout_EOF":True,"stderr_EOF":True,"complete_terminal":True,"timed_out":timed,"stdout":pin(out),"stderr":pin(err),"output_prefixes_only":False,"cleanup":cleanup,"timeout_prefixes":prefix_records,"elapsed_seconds":time.monotonic()-started}
        save(directory/"terminal.json",receipt)
        need(child.returncode==0 and not timed and not err,"actual complete stage exit and dual streams")
        return receipt
    except BaseException:
        # Keep all available bytes even when no complete terminal can be observed.
        for name,raw in (("stdout",out),("stderr",err)):
            if not(directory/name).exists():save(directory/name,raw)
        if not(directory/"failure.json").exists():
            save(directory/"failure.json",{
                "status":"FAIL_EXPLICIT_STAGE","argv":argv,
                "pid":None if child is None else child.pid,
                "observed_exit_code":None if child is None else child.poll(),
                "timed_out":timed,"traceback":traceback.format_exc(),
                "terminal_record_available":(directory/"terminal.json").exists(),
                "complete_terminal_available":complete and (directory/"terminal.json").exists(),
                "stdout_EOF":complete,"stderr_EOF":complete,
                "output_prefixes_only":not complete,"cleanup":cleanup,"timeout_prefixes":prefix_records})
        raise

def load(path,name):
    raw,before=read(path)
    module=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path))
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    need(same(read(path)[1],before),"whole loaded helper unchanged")
    return module

def binding_argv(repository,prepared,source_report,build,output,second=None):
    flags=[sys.executable,"-I","-S","-B"]
    argv=[*flags,str(repository/COLD_PACKAGE/"binding.py"),"--build",str(build),"--source-package",str(repository/SOURCE_PACKAGE),"--expected-source-report-sha256",source_report,"--expected-lock-sha256",COLD_LOCK,"--output",str(output)]
    if second is not None:argv+=["--second",str(second),"--expected-second-source-report-sha256",source_report]
    return argv

def run(repository,output,expected,check_only=False):
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"Python -I -S -B")
    repository,output=Path(repository),Path(output)
    lock,original_inputs=verify_inputs(repository,expected)
    need(output.is_absolute() and output.parent.resolve(strict=True)==output.parent and not output.exists()and not output.is_symlink(),"fresh independent attempt")
    need(not output.is_relative_to(repository)and not repository.is_relative_to(output),"separate checkout and new attempt")
    output.mkdir()
    save(output/"controller-inputs-before.json",original_inputs)
    _,python_record=read(Path(sys.executable).resolve(strict=True))
    preflight={"schema":"heptatorch.portable3478.double-cold-preflight.v1","status":"PASS_COMPLETE_FIXED_INPUTS_ONLY","profile":PROFILE,"locked_files":len(original_inputs),"expected_controller_inputs_sha256":expected,"source_lock_sha256":SOURCE_LOCK,"cold_lock_sha256":COLD_LOCK,"python_argv0":sys.executable,"python_executable":python_record,"current_free_bytes":shutil.disk_usage(output).free,"required_initial_free_bytes":INITIAL_FREE,"compiler_executed":False,"native_application_executed":False,"Torch_executed":False}
    save(output/"preflight.json",preflight)
    if check_only:
        need(same(original_inputs,verify_inputs(repository,expected)[1]),"all input bytes and identities unchanged")
        print(json.dumps(preflight,sort_keys=True),flush=True);return preflight
    stages={}
    try:
        limit_report=limits();save(output/"resource-limits.json",limit_report)
        save(output/"initial-disk-admission.json",disk(output,True))
        fixed=output/"fixed-inputs"
        copies=copied_inputs(repository,fixed,original_inputs)
        save(output/"fixed-input-copies.json",copies)
        verify_inputs(fixed,expected)
        prepared=output/"prepared-source"
        stages["source-materialization"]=stage(output/"processes/source-materialization",[sys.executable,"-I","-S","-B",str(fixed/SOURCE_PACKAGE/"materialize.py"),"--output",str(prepared),"--expected-lock-sha256",SOURCE_LOCK],DEADLINES["source-materialization"])
        raw,source_record=read(prepared/"report.json");source_report=parse(raw)
        need(source_report["status"]=="PASS_COMPLETE_PORTABLE3478_SOURCE_ONLY"and source_report["profile"]=="SOURCE_ONLY"and source_report["compiler_executed"]is False,"actual new independent source admission")
        source_sha=pin(raw)["sha256"]
        (output/"bindings").mkdir()
        bindings={}
        for label in("a","b"):
            cold=output/("cold-"+label)
            name="cold-"+label
            argv=[sys.executable,"-I","-S","-B",str(fixed/COLD_PACKAGE/"build.py"),"--source-package",str(fixed/SOURCE_PACKAGE),"--prepared",str(prepared),"--expected-source-report-sha256",source_sha,"--expected-lock-sha256",COLD_LOCK,"--output",str(cold)]
            stages[name]=stage(output/"processes"/name,argv,DEADLINES[name])
            binding_path=output/"bindings"/("cold-"+label+".json")
            stages["bind-"+label]=stage(output/"processes"/("bind-"+label),binding_argv(fixed,prepared,source_sha,cold,binding_path),DEADLINES["bind-"+label])
            bindings[label]=parse(read(binding_path)[0])
            need(bindings[label]["status"]=="PASS_COMPLETE_SOURCE_DERIVED3478_COLD_BINDING" and bindings[label]["runtime_qualified"]is False,"complete new cold independently bound")
        pair_path=output/"bindings/pair.json"
        stages["pair"]=stage(output/"processes/pair",binding_argv(fixed,prepared,source_sha,output/"cold-a",pair_path,output/"cold-b"),DEADLINES["pair"])
        pair=parse(read(pair_path)[0])
        need(pair["status"]=="PASS_COMPLETE_SOURCE_DERIVED3478_DOUBLE_COLD_ONLY"and pair["complete_original_pair_result"]["compared_files"]==96 and pair["complete_original_pair_result"]["shared_artifact_inodes_rejected"]is True,"entire original96-file independent double cold comparison")
        need(pair["native_sha256"]==bindings["a"]["native_sha256"]==bindings["b"]["native_sha256"],"both independently observed native images")
        need(same(pair["first"],bindings["a"])and same(pair["second"],bindings["b"]),"entire earlier and final cold binding results")
        need(same(original_inputs,verify_inputs(repository,expected)[1])and same(copies,verify_inputs(fixed,expected)[1]),"all original and copied consumer/source inputs unchanged")
        save(output/"controller-inputs-after.json",original_inputs)
        save(output/"final-disk-admission.json",disk(output,False))
        result={"schema":"heptatorch.portable3478.double-cold-execution.v1","status":"PASS_COMPLETE_SOURCE_DERIVED3478_DOUBLE_COLD_ONLY","profile":PROFILE,"native_sha256":pair["native_sha256"],"source":pair["source"],"source_admission":source_record,"stages":stages,"original96_artifact_pair":pair["complete_original_pair_result"],"complete_pair_report":read(pair_path)[1],"actual_functions":3478,"actual_units_per_cold":30,"actual_native_compile_link_processes":62,"actual_native_application_processes":0,"all_input_files_unchanged":True,"source_lock_sha256":SOURCE_LOCK,"cold_lock_sha256":COLD_LOCK,"controller_lock_sha256":expected,"historical2962_physical_binding_executed":False,"historical_parent_receipts_transferred":False,"runtime_qualified":False,"original876_35_F64_qualified":False,"Torch_executed":False}
        save(output/"report.json",result)
        print(json.dumps({name:result[name]for name in("status","profile","native_sha256","actual_units_per_cold","actual_native_compile_link_processes","runtime_qualified")},sort_keys=True),flush=True)
        return result
    except BaseException:
        save(output/"failure.json",{"schema":"heptatorch.portable3478.double-cold-failure.v1","status":"FAIL_SOURCE_DERIVED3478_DOUBLE_COLD_ATTEMPT","profile":PROFILE,"traceback":traceback.format_exc(),"completed_stage_receipts":stages,"native_or_numerical_qualification":None,"historical_parent_binding_transferred":False,"all_original_partial_outputs_retained":True})
        raise

def main():
    parser=argparse.ArgumentParser(allow_abbrev=False,description=__doc__)
    parser.add_argument("--repository",type=Path,required=True)
    parser.add_argument("--expected-inputs-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--check-inputs",action="store_true")
    args=parser.parse_args()
    run(args.repository,args.output,args.expected_inputs_sha256,args.check_inputs)

if __name__=="__main__":main()

