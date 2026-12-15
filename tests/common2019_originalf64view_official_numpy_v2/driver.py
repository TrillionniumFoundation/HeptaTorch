"""Run the unchanged original F64 numerical/Owner gate with full current2019 admission.

The original gate may report a real historical-contract failure. This driver
retains that result and still rebinds the complete build and private installation.
"""
import argparse
import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import threading
import time
import traceback
import types

MANIFEST_SHA = "1bc42a8aace60150295862f442593fea47e5d136f2f1023e8a4a96efcf372166"
SUPERVISOR_SHA = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
RUNNER_SHA = "8abb8cf8666c859d68038031efa24b426b2cc34a186d13a9905bac263fc868c5"

def require(ok, message):
    if not ok:
        raise ValueError(message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def dump(path, value):
    path.write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")

def stable(path):
    path=Path(path)
    before=path.lstat()
    require(stat.S_ISREG(before.st_mode), "ordinary complete input: "+str(path))
    digest=hashlib.sha256()
    with path.open("rb") as stream:
        while True:
            chunk=stream.read(1048576)
            if not chunk:
                break
            digest.update(chunk)
    after=path.lstat()
    fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_nlink)
    require(fields(before)==fields(after), "input stable during complete read: "+str(path))
    return dict(bytes=before.st_size,sha256=digest.hexdigest(),mode=stat.S_IMODE(before.st_mode),
                device=before.st_dev,inode=before.st_ino,mtime_ns=before.st_mtime_ns,
                ctime_ns=before.st_ctime_ns,nlink=before.st_nlink)

def module(path,name):
    value=types.ModuleType(name)
    value.__file__=str(path)
    sys.modules[name]=value
    exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),value.__dict__)
    return value

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--repository",required=True,type=Path)
    parser.add_argument("--build-directory",required=True,type=Path)
    parser.add_argument("--expected-build-sha256",required=True)
    parser.add_argument("--private-prefix",required=True,type=Path)
    parser.add_argument("--copy-manifest",required=True,type=Path)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    source=args.repository.resolve(strict=True)
    build=args.build_directory.resolve(strict=True)
    prefix=args.private_prefix.resolve(strict=True)
    out=args.output.resolve()
    out.mkdir(parents=True,exist_ok=False)
    process_dir=out/"processes"
    process_dir.mkdir()
    original_out=out/"original"
    report=dict(schema="heptatorch.common2019.original-f64-noad.driver.v1",
                status="FAIL",native_executed=False,Torch_executed=False,
                original1124_cases=1124,original1175_sessions=1175,
                original19_protocol_expectations_unchanged=True,
                rank_capacity=4,no_AD_only=True,old_PASS_transferred=False,
                full_pytorch_rewrite_complete=False)
    manifest_raw=args.copy_manifest.read_bytes()
    require(sha(manifest_raw)==MANIFEST_SHA, "complete exact original private manifest")
    manifest=json.loads(manifest_raw)
    require(len(manifest)==17481, "whole original private member population")
    def private_inventory():
        paths={str(p.relative_to(prefix)):p for p in prefix.rglob("*") if p.is_file() or p.is_symlink()}
        require(set(paths)==set(manifest)|{"strict-oracle.lock"}, "complete private census including original lock")
        rows={}
        for name,path in sorted(paths.items()):
            row=stable(path)
            if name=="strict-oracle.lock":
                require((row["bytes"],row["sha256"],row["mode"])==(0,sha(b""),420),"original empty lock")
            else:
                require({k:row[k] for k in ("bytes","sha256","mode")}==
                        {k:manifest[name][k] for k in ("bytes","sha256","mode")},"whole private input: "+name)
            rows[name]=row
        return rows
    def producers():
        result={}
        for root in ("tools","tests","compatibility","original800"):
            for path in sorted((source/root).rglob("*")):
                if path.is_file():
                    require("__pycache__" not in path.parts and path.suffix!=".pyc","no mutable cached producer")
                    result[str(path.relative_to(source))]=stable(path)
        return result
    stopped=threading.Event()
    released=threading.Event()
    monitor_errors=[]
    lock=(prefix/"strict-oracle.lock").open("r+b")
    locked=False
    before=None
    monitor=None
    started=time.monotonic()
    try:
        require(shutil.disk_usage("/data").free>=12*1024**3,"12GiB execution-output budget available")
        source_before=producers()
        require(source_before["tests/f64_view/run.py"]["sha256"]==RUNNER_SHA,"exact complete derived original runner")
        require(source_before["tests/current_runtime_process.py"]["sha256"]==SUPERVISOR_SHA,"unchanged original process-tree supervisor")
        dump(out/"producer-before.json",source_before)
        fcntl.flock(lock,fcntl.LOCK_EX)
        locked=True
        before=private_inventory()
        dump(out/"private-before.json",before)
        dump(out/"initial.json",dict(native_executed=False,Torch_executed=False,
             complete_private_files=len(before),producer_files=len(source_before),
             private_copy_manifest_sha256=MANIFEST_SHA,free_bytes=shutil.disk_usage("/data").free))
        def monitor_reference():
            try:
                path=original_out/"reference-execution/process.json"
                while not stopped.wait(0.5):
                    if not path.is_file():
                        continue
                    try:
                        receipt=json.loads(path.read_bytes())
                    except json.JSONDecodeError:
                        continue
                    require(receipt.get("started") is True and receipt.get("stdout_EOF") is True
                            and receipt.get("stderr_EOF") is True,"reference process has complete real EOF")
                    after=private_inventory()
                    dump(out/"private-after-reference.json",after)
                    require(after==before,"all17482 private entities unchanged through actual reference process")
                    dump(out/"reference-lock-release.json",dict(reference_process_sha256=sha(path.read_bytes()),
                        reference_exit_code=receipt.get("exit_code"),complete_private_files=len(after),
                        complete_private_before_after_equal=True))
                    fcntl.flock(lock,fcntl.LOCK_UN)
                    released.set()
                    return
            except BaseException as error:
                monitor_errors.append(dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
        monitor=threading.Thread(target=monitor_reference,name="original-f64-reference-custody",daemon=True)
        monitor.start()
        supervisor=module(source/"tests/current_runtime_process.py","f64_original_complete_supervisor")
        argv=[sys.executable,"-I","-S","-B",str(source/"tests/f64_view/run.py"),
              "--build-directory",str(build),"--expected-build-sha256",args.expected_build_sha256,
              "--torch-python",str(prefix/"bin/python3.12"),"--output",str(original_out)]
        dump(process_dir/"original.request.json",dict(argv=argv,cwd=str(source),timeout_seconds=10800,
             environment=dict(PATH=os.defpath,LANG="C.UTF-8",LC_ALL="C.UTF-8")))
        with (process_dir/"outer-console.stdout").open("x") as console,(process_dir/"outer-console.stderr").open("x") as errors:
            with contextlib.redirect_stdout(console),contextlib.redirect_stderr(errors):
                receipt=supervisor.execute(argv,process_dir,10800,cwd=source,mirror_stderr=False)
        dump(process_dir/"original.process.json",receipt)
        require(receipt["started"] is True and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
                and receipt["forced_cleanup"] is False and not receipt.get("timed_out")
                and not receipt.get("execution_error") and not receipt.get("error")
                and receipt["cleanup_errors"]==[] and receipt["running_descendants_after_cleanup"]==[]
                and receipt["terminated_process_groups"]==[], "complete real original process and exact process-tree cleanup")
        saved=json.loads((original_out/"report.json").read_bytes())
        report.update(native_executed=saved.get("native_executed") is True,Torch_executed=saved.get("Torch_executed") is True,
                      original_status=saved.get("status"),original_failures=saved.get("failures"),
                      original_result_count=len(saved.get("results",[])),original_frames=saved.get("frames"),
                      original_checks=saved.get("checks"),original_report=stable(original_out/"report.json"),
                      original_process_exit_code=receipt["exit_code"])
        # Always re-run the complete original2019 binder after actual execution,
        # even if an original historical protocol expectation failed.
        runner=module(source/"tests/f64_view/run.py","complete_original_f64_after_observer")
        inputs=runner.Inputs()
        current,proof=runner.profile(source,build,args.expected_build_sha256,inputs)
        dump(out/"complete-current2019-after.json",current)
        dump(out/"source-proof-after.json",proof)
        require(saved.get("source_proof")==proof,"entire current117-artifact/ancestry and source proof identical before/after")
        inputs.recheck()
        report["complete_current117_artifacts_and_ancestry_before_after_equal"]=True
        report["complete_original_source_proof_before_after_equal"]=True
        if saved.get("status")=="PASS_NATIVE_F64_VIEW":
            physical=runner.qualify(saved,source,build,args.expected_build_sha256,original_out,inputs)
            dump(out/"original-physical-replay.json",physical)
            require(physical["status"]=="PASS_PHYSICAL_F64_VIEW","full original1175-session raw physical replay")
            report["complete_original_physical_replay"]=True
        stopped.set()
        monitor.join(timeout=180)
        require(not monitor.is_alive() and not monitor_errors,"complete private-reference observer")
        if released.is_set():
            locked=False
            fcntl.flock(lock,fcntl.LOCK_EX)
            locked=True
        after=private_inventory()
        dump(out/"private-after.json",after)
        require(before==after and args.copy_manifest.read_bytes()==manifest_raw,"all17482 private entities unchanged after native execution")
        source_after=producers()
        dump(out/"producer-after.json",source_after)
        require(source_before==source_after,"all complete current producer entities unchanged")
        report.update(complete_private_files=17482,complete_private_before_after_equal=True,
                      complete_producers_before_after_equal=True,producer_files=len(source_after),
                      original_numeric_Owner_and_transport_predicates_unchanged=True,
                      cases_completed=len(saved.get("results",[])),
                      original_gate_qualified=saved.get("status")=="PASS_NATIVE_F64_VIEW")
        if saved.get("status")=="PASS_NATIVE_F64_VIEW":
            require(receipt["exit_code"]==0 and report.get("complete_original_physical_replay") is True,"full actual original gate")
            report["status"]="PASS_COMPLETE_CURRENT2019_ORIGINAL_F64_NOAD"
        else:
            report["status"]="ORIGINAL_GATE_FAILED_RETAINED_WITH_COMPLETE_CURRENT_BINDING"
    except BaseException as error:
        report["error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
    finally:
        stopped.set()
        if monitor is not None and monitor.is_alive():
            monitor.join(timeout=180)
        if monitor_errors:
            report["private_monitor_errors"]=monitor_errors
        if locked:
            fcntl.flock(lock,fcntl.LOCK_UN)
        lock.close()
        report["elapsed_seconds"]=time.monotonic()-started
        dump(out/"report.json",report)
    print(json.dumps(report,sort_keys=True))
    return 0 if report["status"]=="PASS_COMPLETE_CURRENT2019_ORIGINAL_F64_NOAD" else 1

if __name__=="__main__":
    raise SystemExit(main())
