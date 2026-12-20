#!/usr/bin/env python3
"""Execute original logical147/18/2 with one exactly admitted cold-linker identity."""
import argparse,ast,fcntl,hashlib,json,sys,time,traceback,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
REPOSITORY=Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v3/candidate")
BUILD=Path("/tmp/HeptaTorch-original35-retain800-ai395-fresh-pair-v1/actual-v1/native/build/native-first")
BASELINE=Path("/tmp/HeptaTorch-original35-retain800-ai395-original35-execution-v1/actual-v1/native")
BUILD_SHA="54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e"
BASELINE_SHA="9ecf6470e9255f8077adafe8978a1ef14109d769ab0a51ec28afca25c4510436"
SOURCE="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2"
IMAGE="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057"
ORACLE_LOCK=Path("/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/strict-oracle.lock")
def need(ok,message):
    if not ok:raise ValueError("complete original logical147: "+message)
def dump(path,value):
    with path.open("x")as stream:stream.write(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")
def load(path,name,bind):
    raw=bind(path);module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__);return module
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True)
    ap.add_argument("--source-only",action="store_true");a=ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and
         sys.version_info[:3]==(3,12,16),"exact isolated interpreter and all original assertions")
    out=a.output.absolute();need(not out.exists(),"fresh original147 output");out.mkdir(parents=True)
    binding_path=REPOSITORY/"tests/current_runtime_original35/binding.py"
    raw=binding_path.read_bytes()
    need(raw==(HERE/"basis/binding.py").read_bytes(),"complete unchanged generic input binder")
    binder=types.ModuleType("logical147_original_input_binder");binder.__file__=str(binding_path)
    exec(compile(raw,str(binding_path),"exec",dont_inherit=True,optimize=0),binder.__dict__)
    inputs=binder.Inputs()
    report=dict(schema="heptatorch.original-logical147.exact-cold-linker-successor.v1",status="RUNNING",
        original_cases=147,original_packet_controls=18,original_allocation_controls=2,original_native_children=150,
        original_group_seconds=1200,original_inner_seconds=900,native_sha256=IMAGE,source_sha256=SOURCE,
        native_executed=False,Torch_executed=False,full_pytorch_rewrite_complete=False,whole35_status="OPEN")
    try:
        inputs.bind(Path(sys.executable).resolve())
        inputs.bind(Path(__file__).resolve())
        checker=load(HERE/"check_source.py","logical147_complete_source_guard",inputs.bind)
        source=checker.verify(REPOSITORY,BUILD);dump(out/"source-check.json",source)
        need(source["status"]=="PASS_COMPLETE_PHYSICAL_SOURCE_AND_REFERENCE_GATE","real same-image complete source and original references")
        inputs.bind(out/"source-check.json")
        original=json.loads(inputs.bind(BASELINE/"qualification.json",BASELINE_SHA))
        need(original["status"]=="FAIL"and original["all_suites_executed"]is False,"unchanged entire original35 failed qualification")
        selected=next(row for row in original["suites"]if row["name"]=="logical147")
        need(selected["status"]=="FAIL"and selected["qualified"]is False,"unchanged original logical147 failure")
        pin=selected["original_report"];old=inputs.bind(BASELINE/pin["path"],pin["sha256"])
        need(len(old)==pin["bytes"]and json.loads(old)["status"]=="FAIL","entire originally failed group report")
        original_native=json.loads(inputs.bind(BASELINE/"logical147/native/report.json"))
        need(original_native["status"]=="FAIL"and original_native["native_executed"]is False and
             original_native["rows"]==[]and original_native["expected_cases"]==147 and
             original_native["error"]["message"]=="{'rule': 'exact-complete-cold-build'}",
             "complete original pre-native cold-identity refusal; no guessed numerical failure")
        report["original_failure"]=pin
        inputs.bind(BASELINE/"logical147/runner.json")
        inputs.bind(BASELINE/"logical147/runner.stdout")
        inputs.bind(BASELINE/"logical147/runner.stderr")
        raw=inputs.bind(HERE/"basis/process.py","36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
        need(inputs.bind(REPOSITORY/"tests/current_runtime_process.py")==raw,"entire original group supervisor")
        process=types.ModuleType("logical147_original_group_supervisor");process.__file__=str(HERE/"basis/process.py")
        exec(compile(raw,process.__file__,"exec",dont_inherit=True,optimize=0),process.__dict__)
        argv=[sys.executable,"-I","-S","-B",str(HERE/"selected/qualify.py"),
              "--build-directory",str(BUILD),"--output",str(out/"native")]
        report["argv"]=argv
        if a.source_only:
            report["status"]="PASS_COMPLETE_ORIGINAL147_PHYSICAL_SOURCE_AND_BASELINE_ONLY"
        else:
            need(ORACLE_LOCK.is_file(),"same original35 serialization lock")
            execution=out/"execution";execution.mkdir()
            with ORACLE_LOCK.open("a+b")as lock:
                started=time.monotonic();fcntl.flock(lock.fileno(),fcntl.LOCK_EX)
                report["original_lock_wait_seconds"]=time.monotonic()-started
                receipt=process.execute(argv,execution,1200,cwd=REPOSITORY,mirror_stderr=False)
            report["receipt"]=receipt
            if(out/"native/report.json").is_file():
                actual=json.loads(inputs.bind(out/"native/report.json"))
                report["native_executed"]=actual["native_executed"]
                report["actual_counts"]={k:actual.get(k)for k in("status","cases","packet_controls","allocation_controls","native_children","frames","total_checks","error")}
            need(receipt["started"]is True and receipt["exit_code"]==0 and receipt["stdout_EOF"]is True and
                 receipt["stderr_EOF"]is True and receipt["stderr_bytes"]==0 and not any(receipt.get(k)for k in
                 ("timed_out","execution_error","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","terminated_process_groups")),
                 "all original1200 process, stream and cleanup predicates")
            source_raw=inputs.bind(HERE/"basis/original35-qualifier.py")
            definitions=checker.definitions(source_raw)
            function=inputs.bind(HERE/"basis/qualify_logical.py")
            need(function==definitions["qualify_logical"],"entire unchanged original35 logical reader body")
            scope=dict(__name__="exact_original35_logical_reader",__file__=str(HERE/"basis/original35-qualifier.py"),
                       json=json,SOURCE=SOURCE,IMAGE=IMAGE)
            exec(compile(definitions["require"],scope["__file__"],"exec",dont_inherit=True,optimize=0),scope)
            exec(compile(function,scope["__file__"],"exec",dont_inherit=True,optimize=0),scope)
            counts=scope["qualify_logical"](actual,BUILD_SHA,out/"native",inputs)
            dump(out/"physical-qualification.json",counts)
            report["physical_qualification"]=counts
            need(counts["cases"]==147 and counts["native_sessions"]==150 and counts["packet_controls"]==18 and
                 counts["allocation_controls"]==2,"all original finite group denominators")
            report["status"]="PASS_ALL_ORIGINAL147_18_2_AND_ORIGINAL35_READER"
        changed=inputs.recheck();report["changed_inputs"]=changed
        need(changed==[],"all original and selected physical inputs remain unchanged")
        report["all_inputs_unchanged"]=True
    except BaseException:
        report.update(status="FAIL",error=traceback.format_exc())
    finally:
        report["inputs"]=inputs.records;dump(out/"report.json",report)
        print(json.dumps({k:report.get(k)for k in("status","actual_counts","native_executed","error")}),flush=True)
    return 0 if report["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
