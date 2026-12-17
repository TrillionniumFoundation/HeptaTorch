#!/usr/bin/env python3
"""Build the lookup-hoisted HIA linker and run the exact request in a fresh job."""
import argparse
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import signal
import subprocess
import sys
import time
import traceback
import zlib

HERE=Path(__file__).resolve().parent
LOCK=(4095,"5a5d46326c022a56af331f23c8966a20e8f92550c952a9f719f00274bc6b3724")
CANDIDATE="02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33"
REQUEST=(13600076,"ecf7e1237dae2fa127c9d32a18b2188f496637f4dac1511be256108fa8b5a100")
COMPRESSED=(2212676,"0e4e83890288e5e856f884cf221fc8b7e8f1b28a2052cbf18525351fc016a2b8")
CI="tools/ci/linker_lookup_hoist_v1/"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")


def need(ok,why):
    if not ok:raise ValueError("lookup hosted CI: "+why)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")
def module(name,path,raw):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__)
    return result
def exact(raw,pin,label):
    need((len(raw),ident(raw)["sha256"])==pin,"whole fixed "+label)
    return raw


def request_bytes(repo,records):
    base=repo/CI/"inputs/exact-request"
    original=json.loads(records[CI+"inputs/exact-request/manifest.json"])
    need(original["schema"]=="heptatorch.linker-lookup-hoist.fixed-exact-request.v1"
         and len(original["parts"])==4 and original["original_deadline_seconds"]==30,
         "exact original request manifest")
    blocks=[]
    for i,row in enumerate(original["parts"]):
        need(row["name"]=="reversed54.bin.gz.part%02d"%i,"ordered full gzip parts")
        b=records[CI+"inputs/exact-request/"+row["name"]]
        need(ident(b)=={k:row[k] for k in ("bytes","sha256")},"complete exact request part")
        blocks.append(b)
    packed=exact(b"".join(blocks),COMPRESSED,"concatenated original gzip")
    reader=zlib.decompressobj(16+zlib.MAX_WBITS)
    raw=reader.decompress(packed,REQUEST[0]+1)
    need(reader.eof and not reader.unused_data and not reader.unconsumed_tail,
         "one full gzip stream with original CRC and EOF")
    raw+=reader.flush()
    exact(raw,REQUEST,"complete original reversed54 request")
    need(original["original"]==ident(raw) and original["compressed"]==ident(packed),
         "whole manifest input identities")
    return raw


def source_plan(repo):
    lock_raw=exact((repo/CI/"ci-inputs.json").read_bytes(),LOCK,"complete CI input manifest")
    lock=json.loads(lock_raw);need(len(lock["files"])==21,"entire fixed producer/input census")
    records={CI+"ci-inputs.json":lock_raw}
    for name,pin in lock["files"].items():
        rel=PurePosixPath(name)
        need(str(rel)==name and not rel.is_absolute() and ".." not in rel.parts and "\\" not in name,
             "canonical repository source path")
        raw=(repo/name).read_bytes();need(ident(raw)==pin,"complete fixed input "+name);records[name]=raw
    derive=module("hoist_hosted_builder_derivation",repo/CI/"derive_bootstrap_builder.py",records[CI+"derive_bootstrap_builder.py"])
    produced,proof=derive.derive(records[CI+"build.py"])
    need(produced==records[CI+"build_bootstrap.py"],"entire new builder source rederived")
    bootstrap=module("hoist_hosted_bootstrap",repo/CI/"bootstrap.py",records[CI+"bootstrap.py"])
    files,manifest=bootstrap.admit(records[CI+"inputs/bootstrap/bootstrap.tar.xz"])
    need(files["manifest.json"]==records[CI+"inputs/bootstrap/manifest.json"],"whole external/internal bootstrap manifest")
    request=request_bytes(repo,records)
    plan=dict(schema="heptatorch.linker-lookup-hoist.hosted-source-plan.v1",
        status="PASS_FIXED_SOURCE_PLAN_NO_NATIVE_EXECUTION",fixed_files=21,
        complete_builder_inverse=proof,bootstrap_members=len(files),
        bootstrap_compiler_rebuilt=False,bootstrap_bridge_rebuilt=False,
        new_native_build_processes=4,new_benchmark_processes=6,
        expected_candidate_sha256=CANDIDATE,exact_request=ident(request),
        candidate_case_deadline_seconds=30,network_required_during_build=False,
        original_entry96_restarted=False,full_pytorch_rewrite_complete=False)
    return plan,records,request


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--plan",action="store_true")
    args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated assertion-enabled Python")
    repo=args.repo.resolve(strict=True)
    plan,records,request=source_plan(repo)
    if args.plan:
        print(json.dumps(plan,indent=2,sort_keys=True));return 0
    need(shutil.disk_usage(args.output.parent.resolve(strict=True)).free>=2*(1<<30),
         "bounded complete linker-only output reserve")
    raw=(repo/CI/"audit.py").read_bytes()
    audit_module=module("hoist_hosted_actual_audit",repo/CI/"audit.py",raw)
    audit=audit_module.Audit(args.output)
    out=audit.output
    report=dict(schema="heptatorch.linker-lookup-hoist.new-hosted-execution.v1",
        status="FAIL_NEW_BUILD_OR_EXACT_REQUEST",stages=[],inputs=audit.inputs,
        bootstrap_compiler_rebuilt=False,bootstrap_bridge_rebuilt=False,
        full_pytorch_rewrite_complete=False,old_physical_execution_transferred=False)
    failure=None
    python=Path(sys.executable).resolve(strict=True)
    python_bytes=audit.bind(python)
    def stage(name,argv,deadline):
        folder=out/"stages"/name;folder.mkdir(parents=True,exist_ok=False)
        row=dict(argv=argv,cwd=str(repo),environment={"PATH":"/usr/bin:/bin"},deadline_seconds=deadline,
                 started=False,exit_code=None,stdout_EOF=False,stderr_EOF=False,timed_out=False)
        report["stages"].append(row);save(folder/"request.json",row)
        child=None;started=time.monotonic()
        try:
            with (folder/"stdout.bin").open("xb") as stdout,(folder/"stderr.bin").open("xb") as stderr:
                child=subprocess.Popen(argv,cwd=repo,env={"PATH":"/usr/bin:/bin"},
                    stdin=subprocess.DEVNULL,stdout=stdout,stderr=stderr,start_new_session=True)
                row.update(started=True,pid=child.pid)
                birth=Path("/proc/%d/stat"%child.pid).read_bytes()
                fields=birth[birth.rfind(b")")+2:].split()
                need(int(birth.split(b" ",1)[0])==child.pid and int(fields[1])==os.getpid(),
                     "actual independent Python child birth")
                (folder/"birth.proc-stat.bin").write_bytes(birth)
                row.update(start_ticks=int(fields[19]),parent_pid=os.getpid(),birth=ident(birth))
                actual=Path("/proc/%d/exe"%child.pid).read_bytes()
                need(actual==python_bytes,"whole actual Python executable")
                (folder/"actual-python.bin").write_bytes(actual);row["actual_python"]=ident(actual)
                try:child.wait(timeout=deadline)
                except subprocess.TimeoutExpired:
                    row["timed_out"]=True;os.killpg(child.pid,signal.SIGKILL);child.wait()
            row.update(exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True)
            need(child.returncode==0 and not row["timed_out"] and not (folder/"stderr.bin").read_bytes(),
                 "complete successful stage "+name)
        except BaseException:
            row["error"]=traceback.format_exc()
            if child is not None and child.poll() is None:
                os.killpg(child.pid,signal.SIGKILL);child.wait();row["forced_cleanup"]=True
            raise
        finally:
            row.update(elapsed_seconds=time.monotonic()-started,
                       stdout=ident((folder/"stdout.bin").read_bytes()),
                       stderr=ident((folder/"stderr.bin").read_bytes()))
            save(folder/"terminal.json",row);save(out/"report.json",report)
    try:
        audit.bind(Path(__file__))
        for name,value in records.items():
            need(audit.bind(repo/name)==value,"whole source retained unchanged")
            audit.retain("original-inputs/"+name,value,0o400)
        audit.retain("original-inputs/actual-runner.py",Path(__file__).read_bytes(),0o400)
        save(out/"source-plan.json",plan)
        requested=audit.retain("exact-original-request.bin",request,0o400)
        prefix=[str(python),"-I","-S","-B"]
        stage("01-fresh-native-build",prefix+[str(repo/CI/"build_bootstrap.py"),
            "--repo",str(repo),"--bootstrap-capsule",str(repo/CI/"inputs/bootstrap/bootstrap.tar.xz"),
            "--expected-native",CANDIDATE,"--output",str(out/"new-build")],600)
        build=json.loads((out/"new-build/build.json").read_bytes())
        need(build["status"]=="PASS_NEW_NATIVE_LOOKUP_HOIST_BUILD"
             and build["actual_native_processes"]==4 and build["candidate_identity_locked"]
             and build["explicit_retained_bootstrap"] is True and build["compiler_rebuilt"] is False
             and build["bridge_rebuilt"] is False,"complete new four-process build")
        stage("02-exact-request-comparison",prefix+[str(repo/CI/"benchmark.py"),
            "--build",str(out/"new-build"),"--request",str(requested),
            "--output",str(out/"benchmark")],300)
        benchmark=json.loads((out/"benchmark/benchmark.json").read_bytes())
        need(benchmark["status"]=="PASS_EXACT_REVERSED54_OUTPUT_WITHIN_ORIGINAL_30_SECONDS"
             and benchmark["actual_native_processes"]==6 and benchmark["candidate_all_three_exact_outputs"]
             and benchmark["original_deadline_seconds"]==30,"all six actual exact-request results")
        report.update(status="PASS_NEW_HIA_BUILD_AND_SIX_EXACT_REQUEST_RUNS",
            new_native_processes=10,build=ident((out/"new-build/build.json").read_bytes()),
            benchmark=ident((out/"benchmark/benchmark.json").read_bytes()),
            candidate_median_seconds=benchmark["candidate_median_seconds"],
            parent_completed_median_seconds=benchmark["parent_completed_median_seconds"],
            completed_median_speedup=benchmark["completed_median_speedup"],host_specific_measurement=True,
            candidate_all_three_exact_outputs=True,original_30_second_deadline_unchanged=True)
    except BaseException:
        failure=traceback.format_exc();report["error"]=failure
    finally:
        try:report["all_complete_inputs_unchanged"]=audit.stable()
        except BaseException:
            failure=failure or traceback.format_exc();report["input_error"]=traceback.format_exc()
            report["status"]="FAIL_NEW_BUILD_OR_EXACT_REQUEST"
        save(out/"report.json",report);custody=audit.custody()
    print(json.dumps({k:report.get(k) for k in ("status","new_native_processes","candidate_median_seconds",
        "parent_completed_median_seconds","completed_median_speedup","all_complete_inputs_unchanged","error")},sort_keys=True))
    return 1 if failure else 0


if __name__=="__main__":raise SystemExit(main())

