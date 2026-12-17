#!/usr/bin/env python3
"""One fresh desktop link, source preparation and original96 hardware run."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import stat
import subprocess
import sys
import time
import traceback

ROOT=Path(__file__).resolve().parents[1]
CODE=ROOT/"repo/tools/current_runtime/generator131_image16_lookup_v1"
PREVIOUS=Path("/tmp/heptatorch-generator131-image16-c10d-v1")
COLD=Path("/data/heptatorch-view2831-c10d/cold-desktop-v1")
RESULT=ROOT/"results-v1"


def need(ok,why):
    if not ok:raise ValueError(why)
def ident(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):
    path.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")
def stable_read(path):
    before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"regular immutable input")
    raw=path.read_bytes();after=path.lstat()
    need(all(getattr(before,k)==getattr(after,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"whole input stable")
    return raw,dict(**ident(raw),mode=stat.S_IMODE(after.st_mode),
        physical={k:getattr(after,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")})


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"isolated Python")
    RESULT.mkdir(exist_ok=False)
    expected=sys.argv[1];manifest_raw,_=stable_read(ROOT/"transport-manifest.json")
    need(ident(manifest_raw)["sha256"]==expected,"explicit complete transport manifest pin")
    manifest=json.loads(manifest_raw);inputs={}
    for name,row in manifest["files"].items():
        raw,fact=stable_read(ROOT/name)
        need({k:fact[k] for k in ("bytes","sha256","mode")}==row,"complete transferred source/native input")
        inputs[name]=fact
    python=Path(sys.executable).resolve(strict=True);python_raw,_=stable_read(python)
    need(shutil.disk_usage(ROOT).free>=22*(1<<30),"20 GiB floor plus complete new-run reserve")
    report=dict(schema="heptatorch.generator131-image16.hoisted-desktop-original96.v1",
        status="FAIL_NEW_ORIGINAL96_HARDWARE_RUN",inputs=inputs,stages=[],
        original_entry96_attempt1_restarted=False,old_failed_originals_unchanged=True,
        original_case_deadline_seconds=30,original_observer_deadline_seconds=900,
        full_pytorch_rewrite_complete=False)
    def stage(name,command,deadline):
        dest=RESULT/"stages"/name;dest.mkdir(parents=True,exist_ok=False)
        row=dict(argv=command,cwd=str(ROOT),environment={"PATH":"/usr/bin:/bin"},
            deadline_seconds=deadline,started=False,exit_code=None,stdout_EOF=False,stderr_EOF=False)
        report["stages"].append(row);save(dest/"request.json",row)
        child=None;started=time.monotonic()
        try:
            with (dest/"stdout.bin").open("xb") as out,(dest/"stderr.bin").open("xb") as err:
                child=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=out,stderr=err,
                    cwd=ROOT,env={"PATH":"/usr/bin:/bin"},start_new_session=True)
                row.update(started=True,pid=child.pid)
                birth=Path("/proc/%d/stat"%child.pid).read_bytes();fields=birth[birth.rfind(b")")+2:].split()
                need(int(birth.split(b" ",1)[0])==child.pid and int(fields[1])==os.getpid(),"actual independent Python process birth")
                row.update(start_ticks=int(fields[19]),parent_pid=os.getpid(),birth=ident(birth))
                (dest/"birth.proc-stat.bin").write_bytes(birth)
                actual=Path("/proc/%d/exe"%child.pid).read_bytes()
                need(actual==python_raw,"complete actual Python executable")
                (dest/"actual-python.bin").write_bytes(actual);row["actual_python"]=ident(actual)
                try:child.wait(timeout=deadline)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid,signal.SIGKILL);child.wait();row["timed_out"]=True
            row.update(exit_code=child.returncode,stdout_EOF=True,stderr_EOF=True)
            need(child.returncode==0 and not row.get("timed_out") and (dest/"stderr.bin").read_bytes()==b"",
                 "complete successful stage: "+name)
        except BaseException:
            row["error"]=traceback.format_exc()
            if child is not None and child.poll() is None:
                os.killpg(child.pid,signal.SIGKILL);child.wait();row["forced_cleanup"]=True
            raise
        finally:
            row.update(stdout=ident((dest/"stdout.bin").read_bytes()),stderr=ident((dest/"stderr.bin").read_bytes()),
                       elapsed_seconds=time.monotonic()-started)
            save(dest/"terminal.json",row);save(RESULT/"pipeline.json",report)
    code=1
    try:
        prefix=[str(python),"-I","-S","-B"]
        production=RESULT/"production"
        stage("01-new-production-link",prefix+[str(CODE/"link_production.py"),
            "--cold",str(COLD),"--linker",str(ROOT/"fixed-tool/lookup-linker"),
            "--abi-reader",str(CODE/"entry_abi_audit.py"),"--output",str(production)],180)
        prepared=RESULT/"prepared"
        stage("02-source-preparation",prefix+[str(CODE/"prepare_entry96.py"),
            "--original-source",str(PREVIOUS/"inputs-v1/original-source"),
            "--cold",str(COLD),"--production-cold",str(production),
            "--stack-build",str(PREVIOUS/"tool-stack"),
            "--runtime-linker",str(PREVIOUS/"inputs-v1/tools/stack-linker-runtime-image16"),
            "--legacy-linker",str(PREVIOUS/"inputs-v1/tools/stack-linker-legacy-session-image16"),
            "--abi-reader",str(CODE/"entry_abi_audit.py"),
            "--profiles",str(ROOT/"profiles.json"),"--output",str(prepared)],900)
        preparation=(prepared/"source-admission.json").read_bytes()
        need(json.loads(preparation)["status"]=="PASS_COMPLETE_SOURCE_INVERSES_PREPARED_NOT_RUN","complete new preparation")
        runner=CODE/"run_entry96.py";runner_pin=inputs[str(runner.relative_to(ROOT))]["sha256"]
        observed=RESULT/"original96-hardware"
        observer=ROOT/"repo/tools/current_runtime/family_word_watchpoint_v5_v1"
        stage("03-original96-hardware",prefix+[str(CODE/"run_supervised_v5.py"),
            "--prepared",str(prepared),"--expected-preparation-sha256",ident(preparation)["sha256"],
            "--runner",str(runner),"--expected-runner-sha256",runner_pin,
            "--observer",str(observer/"watchpoint.py"),"--consumer",str(observer/"family_observation.py"),
            "--profiles",str(ROOT/"profiles.json"),"--output",str(observed)],1200)
        terminal=json.loads((observed/"terminal.json").read_bytes())
        need(terminal["status"]=="PASS_ACTUAL_ORIGINAL_ENTRY59_DISPATCH37_AND_COMPLETE_FAMILY_OBSERVATION"
             and terminal["cases"]==96 and terminal["original_native_processes"]==110,
             "all original cases, process identity and independent raw kernel/hardware replay")
        report.update(status="PASS_NEW_ORIGINAL_ENTRY96_AND_HARDWARE_OBSERVATION",
            cases=96,original_native_processes=110,production_link_processes=1,
            preparation=ident(preparation),complete_original_supervision=ident((observed/"terminal.json").read_bytes()))
        code=0
    except BaseException:report["error"]=traceback.format_exc()
    finally:
        try:
            for name,row in inputs.items():
                _,fact=stable_read(ROOT/name);need(fact==row,"complete original transferred inputs unchanged")
            report["all_transferred_inputs_unchanged"]=True
        except BaseException:
            report["input_error"]=traceback.format_exc();report["status"]="FAIL_NEW_ORIGINAL96_HARDWARE_RUN";code=1
        save(RESULT/"pipeline.json",report)
        print(json.dumps({k:report.get(k) for k in ("status","cases","original_native_processes","error")},sort_keys=True))
    return code


if __name__=="__main__":raise SystemExit(main())
