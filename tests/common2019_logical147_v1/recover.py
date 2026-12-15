#!/usr/bin/env python3
"""Requalify the preserved successful logical147 native run after a reader import repair."""
import argparse,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"tests"))
from current_runtime_process import execute
from common2019_original35_v1.binding import Inputs,SOURCE,IMAGE,dump,require,sha
from common2019_logical147_v1.original_qualifier import verify_original_qualifier

def phase(receipt,directory,inputs,expected_exit):
    require(receipt["started"] is True and receipt["exit_code"]==expected_exit
            and receipt["stdout_EOF"] is True and receipt["stderr_EOF"] is True
            and not receipt.get("timed_out") and not receipt.get("forced_cleanup")
            and not receipt.get("cleanup_errors") and not receipt.get("running_descendants_after_cleanup"),
            "complete original terminal process without forced cleanup")
    require(json.loads(inputs.bind(directory/"runner.json"))==receipt,"complete exact persisted receipt")
    for channel in ("stdout","stderr"):
        raw=inputs.bind(directory/("runner."+channel),receipt[channel+"_sha256"])
        require(len(raw)==receipt[channel+"_bytes"],"every original actual process byte")
    require(receipt["stderr_bytes"]==0,"empty complete original stderr")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ("original-run","native-authority","build-directory","output"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--expected-build-sha256",required=True)
    p.add_argument("--expected-native-job-id",required=True)
    a=p.parse_args();require(not sys.flags.optimize,"original assertions enabled")
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    run=a.original_run.resolve(strict=True);inputs=Inputs()
    report=dict(schema="heptatorch.logical147.retained-native-recovery.v1",status="RUNNING",
        original_run=str(run),native_executed_again=False,old_failed_receipts_modified=False,
        full_pytorch_rewrite_complete=False)
    try:
        for path in sorted(HERE.iterdir()):
            if path.suffix in (".py",".json"):inputs.bind(path)
        report["original_qualifier"]=verify_original_qualifier()
        authority=json.loads(inputs.bind(a.native_authority.resolve(strict=True)))
        require(authority["job_id"]==a.expected_native_job_id and authority["state"]=="failed"
                and authority["exit_code"]==1 and authority["output_complete"] is True
                and authority["output_durable"] is True and authority["terminal_publication_confirmed"] is True
                and authority["timed_out"] is False,"actual failed original outer job with full terminal authority")
        report["original_native_authority"]=authority
        driver=json.loads(inputs.bind(run/"driver-report.json"))
        require(driver["status"]=="FAIL" and not driver["source_changes_before"]
                and not driver["source_changes_after"],"original failed driver and immutable inputs")
        phase(driver["execution"],run/"execution",inputs,1)
        base=run/"qualification";suite=json.loads(inputs.bind(base/"report.json"))
        require(suite["status"]=="FAIL" and suite["changed_inputs"]==[]
                and suite["source_sha256"]==SOURCE and suite["native_sha256"]==IMAGE
                and suite["actual_build_sha256"]==a.expected_build_sha256
                and set(suite["executions"])=={"native","strict"},"complete original native and failed reader phases")
        phase(suite["executions"]["native"],base/"native-execution",inputs,0)
        phase(suite["executions"]["strict"],base/"strict-execution",inputs,1)
        first=json.loads(inputs.bind(base/"strict/report.json"))
        require(first["status"]=="FAIL" and first["error_type"]=="NameError"
                and first["error"]=="name 'json' is not defined" and first["changed_inputs"]==[],
                "the exact preserved missing-import failure, without changing an original predicate")
        original_source=Path(driver["source_root"])/"tests/common2019_logical147_v1/original_qualifier.py"
        previous=inputs.bind(original_source,"46e9f96fc9e410f503684c727d49a25dc06fa9bec1d674bee0d2549e5235474b")
        current=inputs.bind(HERE/"original_qualifier.py")
        import ast
        extract=lambda data:next(ast.get_source_segment(data.decode(),f) for f in ast.parse(data).body
            if isinstance(f,ast.FunctionDef) and f.name=="qualify_logical")
        require(extract(previous)==extract(current),"entire original aggregate qualifier body unchanged across import repair")
        report["retained_native_execution"]=suite["executions"]["native"]
        report["prior_strict_failure"]=first
        directory=out/"strict-execution";directory.mkdir()
        command=[sys.executable,"-I","-S","-B",str(HERE/"qualify.py"),
            "--directory",str(base/"native"),"--build-directory",str(a.build_directory.resolve()),
            "--expected-build-sha256",a.expected_build_sha256,"--output",str(out/"strict")]
        try:receipt=execute(command,directory,5400,cwd=ROOT,mirror_stderr=False)
        finally:
            if (directory/"runner.json").is_file():report["strict_execution"]=json.loads(inputs.bind(directory/"runner.json"))
        require(report["strict_execution"]==receipt,"actual recovery process receipt")
        phase(receipt,directory,inputs,0)
        strict=json.loads(inputs.bind(out/"strict/report.json"))
        require(strict["status"]=="PASS_COMPLETE_ORIGINAL_LOGICAL147_AND_RAW_CUSTODY"
                and strict["changed_inputs"]==[] and strict["counts"]["cases"]==147
                and strict["counts"]["native_sessions"]==150 and strict["counts"]["packet_controls"]==18
                and strict["counts"]["allocation_controls"]==2,"full original native corpus and retained raw qualification")
        report.update(status="PASS_RECOVERED_FULL_LOGICAL147_RAW_QUALIFICATION",counts=strict["counts"],
            native_source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=a.expected_build_sha256,
            old_native_phase_passed=True,complete_original_qualifier_body_unchanged=True)
    except BaseException as error:
        report.update(status="FAIL",error=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    finally:
        changed=inputs.recheck();report.update(changed_inputs=changed,inputs=inputs.records)
        if changed:report["status"]="FAIL"
        dump(out/"report.json",report)
    print(json.dumps({k:v for k,v in report.items() if k in ("status","counts","error","changed_inputs")},sort_keys=True))
    return 0 if report["status"]=="PASS_RECOVERED_FULL_LOGICAL147_RAW_QUALIFICATION" else 1
if __name__=="__main__":raise SystemExit(main())
