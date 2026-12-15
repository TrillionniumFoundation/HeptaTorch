#!/usr/bin/env python3
"""Supervise all four original native suites and full retained raw readback."""
import argparse,json,sys,traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/"tests"))
from current_runtime_process import execute
from common2019_original35_v1.binding import Inputs,SOURCE,IMAGE,dump,require,sha
from common2019_original76_gradfn_v1.verify_migration import verify
from common2019_original76_gradfn_v1.original_qualifier import verify_original_qualifier
def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--build-directory",type=Path,required=True)
    p.add_argument("--expected-build-sha256",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args(argv);require(not sys.flags.optimize,"all original assertions remain enabled")
    output=a.output.resolve();output.mkdir(parents=True,exist_ok=False)
    inputs=Inputs();executions={};failures=[]
    report=dict(schema="heptatorch.common2019.original76.supervised.v1",status="RUNNING",
                source_sha256=SOURCE,native_sha256=IMAGE,actual_build_sha256=a.expected_build_sha256,
                executions=executions,failures=failures,cases=0,
                original_historical_references=True,live_reference_executed_here=False,
                full_original35_group_corpus_qualified=False,full_pytorch_rewrite_complete=False)
    def phase(name,command,budget):
        directory=output/(name+"-execution");directory.mkdir()
        try:receipt=execute(command,directory,budget,cwd=ROOT,mirror_stderr=False)
        finally:
            path=directory/"runner.json"
            if path.is_file():executions[name]=json.loads(inputs.bind(path))
        require(executions.get(name)==receipt,"complete persisted original76 process receipt")
        require(receipt["started"] is True and receipt["exit_code"]==0 and receipt["stdout_EOF"] is True
                and receipt["stderr_EOF"] is True and receipt["stderr_bytes"]==0 and not receipt.get("timed_out")
                and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors"),"complete actual "+name+" terminal streams")
        for channel in ("stdout","stderr"):
            raw=inputs.bind(directory/("runner."+channel))
            require(len(raw)==receipt[channel+"_bytes"] and sha(raw)==receipt[channel+"_sha256"],
                    "entire actual "+name+" "+channel+" stream")
    try:
        report["source_inverse"]=verify();report["original_qualifier"]=verify_original_qualifier()
        for path in sorted(HERE.iterdir()):
            if path.suffix in (".py",".json"):inputs.bind(path)
        inputs.bind(ROOT/"tests/current_runtime_process.py","36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523")
        build=a.build_directory.resolve()
        inputs.bind(build/"build.json",a.expected_build_sha256)
        inputs.bind(build/"runtime.hepta",SOURCE);inputs.bind(build/"heptatorch",IMAGE)
        common=["--build-directory",str(build),"--expected-build-sha256",a.expected_build_sha256]
        phase("native",[sys.executable,"-I","-S","-B",str(HERE/"run.py"),*common,
                        "--output",str(output/"native")],10800)
        phase("strict",[sys.executable,"-I","-S","-B",str(HERE/"qualify.py"),*common,
                        "--directory",str(output/"native"),"--output",str(output/"strict")],5400)
        strict=json.loads(inputs.bind(output/"strict/report.json"))
        require(strict["status"]=="PASS_COMPLETE_ORIGINAL76_EXPLICIT_GRADFN_RESULT_AND_RAW_CUSTODY"
                and strict["changed_inputs"]==[] and strict["counts"]["cases"]==76
                and strict["counts"]["native_sessions"]==76,"all original76 cases and complete retained raw custody")
        report.update(status="PASS_SUPERVISED_ORIGINAL76_EXPLICIT_GRADFN_AND_FULL_RETAINED_RAW_CUSTODY",**strict["counts"])
    except BaseException as error:
        failures.append(dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc()))
    finally:
        changed=inputs.recheck();report.update(changed_inputs=changed,inputs=inputs.records)
        if failures or changed:report["status"]="FAIL"
        dump(output/"report.json",report)
    print(json.dumps({k:v for k,v in report.items() if k in ("status","cases","frames","assertions","failures")},sort_keys=True))
    return 0 if report["status"]=="PASS_SUPERVISED_ORIGINAL76_EXPLICIT_GRADFN_AND_FULL_RETAINED_RAW_CUSTODY" else 1
if __name__=="__main__":raise SystemExit(main())
