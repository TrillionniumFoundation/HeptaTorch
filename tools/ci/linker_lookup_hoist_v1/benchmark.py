#!/usr/bin/env python3
"""Alternate the fixed parent and hoisted linker on the exact failed request."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import statistics
import sys
import traceback

HERE=Path(__file__).resolve().parent
_spec=importlib.util.spec_from_file_location("hoist_benchmark_audit",HERE/"audit.py")
_audit=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_audit)
Audit,need,sha,identity,save=(_audit.Audit,_audit.need,_audit.sha,_audit.identity,_audit.save)
REQUEST=(13600076,"ecf7e1237dae2fa127c9d32a18b2188f496637f4dac1511be256108fa8b5a100")
RESULT=(10674176,"b9c2471ff3c76d62940010a8f9d07a621299062ccb203b4adbc79a1478564893")
PARENT=(450560,"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68")
CANDIDATE=(450560,"02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33")
ORDER=("parent","candidate","candidate","parent","parent","candidate")


def fixed(raw,pin,label):
    need((len(raw),sha(raw))==pin,"whole fixed "+label)
    return raw


def machine():
    result=dict(uname=list(os.uname()),python=sys.version,python_executable=sys.executable)
    for name in ("cpuinfo","meminfo","loadavg"):
        result[name]=Path("/proc/"+name).read_text()
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--build",type=Path,required=True)
    p.add_argument("--request",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated assertion-enabled Python")
    audit=Audit(a.output)
    report=dict(schema="heptatorch.linker-lookup-hoist.exact-reversed54-benchmark.v1",
        status="FAIL_EXACT_REQUEST_30_SECOND_COMPARISON",original_deadline_seconds=30,
        exact_order=list(ORDER),processes=audit.processes,inputs=audit.inputs,
        original_entry96_failed_attempt_restarted=False,original_816_restarted=False,
        new_explicit_experiment=True,application_executed=False,
        original59_or37_qualified=False,full_pytorch_rewrite_complete=False)
    failure=None
    try:
        audit.bind(Path(__file__))
        audit.bind(HERE/"audit.py")
        build=a.build.resolve(strict=True)
        build_raw=audit.bind(build/"build.json")
        native_build=json.loads(build_raw)
        need(native_build["status"]=="PASS_NEW_NATIVE_LOOKUP_HOIST_BUILD"
             and native_build["actual_native_processes"]==4
             and native_build["parent_native_reproduced_exactly"] is True
             and native_build["all_complete_inputs_unchanged"] is True,
             "a complete newly observed four-process build")
        need(len(native_build["processes"])==4
             and all(x["started"] and x["actual_executable_observed"]
                     and x["exit_code"]==0 and not x["timed_out"]
                     and x["stdout_EOF"] and x["stderr_EOF"]
                     for x in native_build["processes"]),"all four actual build terminals")
        audit.retain("inputs/original-build.json",build_raw,0o400)
        audit.retain("inputs/original-build-custody.json",audit.bind(build/"custody.json"),0o400)
        tools={}
        for name,pin in (("parent",PARENT),("candidate",CANDIDATE)):
            product=native_build["products"][name]
            need(product["path"]==str(build/(name+"-linker"))
                 and (product["bytes"],product["sha256"])==pin,"same complete built product")
            raw=fixed(audit.bind(build/(name+"-linker")),pin,name+" native image")
            tools[name]=audit.retain("inputs/"+name+"-linker",raw,0o700)
        raw=fixed(audit.bind(a.request.resolve(strict=True)),REQUEST,"original reversed54 request")
        audit.retain("inputs/reversed54.bin",raw,0o400)
        save(audit.output/"machine-before.json",machine())
        results=[]
        for i,name in enumerate(ORDER):
            stdout,stderr,row=audit.native("%02d-%s"%(i+1,name),tools[name],raw,30)
            complete=(len(stdout),sha(stdout))==RESULT
            row.update(variant=name,exact_original_output=complete,
                       elapsed_within_original_30_seconds=row["elapsed_seconds"]<=30)
            save(audit.output/"processes"/row["label"]/"comparison.json",dict(
                variant=name,expected_output=dict(bytes=RESULT[0],sha256=RESULT[1]),
                exact_original_output=complete,original_deadline_seconds=30))
            need(row["actual_executable_observed"] and row["stdout_EOF"] and row["stderr_EOF"],
                 "complete independent actual terminal and both stream EOFs")
            if row["timed_out"]:
                need(name=="parent" and row["exit_code"]==-9,
                     "candidate must complete within unchanged original timeout")
            else:
                need(row["exit_code"]==0 and not stderr and complete,
                     "every completed link is the exact old application ELF")
            if name=="candidate":
                need(row["elapsed_within_original_30_seconds"],
                     "candidate total elapsed including actual-executable observation is at most 30 seconds")
            results.append(dict(variant=name,elapsed_seconds=row["elapsed_seconds"],
                timed_out=row["timed_out"],exit_code=row["exit_code"],exact_output=complete,
                actual_pid=row["pid"],start_ticks=row["start_ticks"]))
            save(audit.output/"progress.json",dict(completed=len(results),results=results))
        save(audit.output/"machine-after.json",machine())
        candidates=[x["elapsed_seconds"] for x in results if x["variant"]=="candidate"]
        parents=[x["elapsed_seconds"] for x in results if x["variant"]=="parent" and not x["timed_out"]]
        need(len(candidates)==3 and len(audit.births)==6,"all six separately observed native processes")
        report.update(status="PASS_EXACT_REVERSED54_OUTPUT_WITHIN_ORIGINAL_30_SECONDS",
            actual_native_processes=6,candidate_runs=3,parent_runs=3,results=results,
            candidate_all_three_exact_outputs=True,candidate_median_seconds=statistics.median(candidates),
            parent_completed_runs=len(parents),parent_timeout_runs=3-len(parents),
            parent_completed_median_seconds=statistics.median(parents) if parents else None,
            completed_median_speedup=(statistics.median(parents)/statistics.median(candidates))
                if len(parents)==3 else None,
            exact_input=dict(bytes=REQUEST[0],sha256=REQUEST[1]),
            exact_output=dict(bytes=RESULT[0],sha256=RESULT[1]),
            all_complete_inputs_unchanged=audit.stable(),
            host_specific_measurement=True,performance_transferred_to_desktop=False)
    except BaseException:
        failure=traceback.format_exc()
        report["error"]=failure
    finally:
        try:report["all_complete_inputs_unchanged"]=audit.stable()
        except BaseException:
            report["input_stability_error"]=traceback.format_exc()
            failure=failure or report["input_stability_error"]
            report["status"]="FAIL_EXACT_REQUEST_30_SECOND_COMPARISON"
        save(audit.output/"benchmark.json",report)
        custody=audit.custody()
    print(json.dumps({k:v for k,v in report.items() if k not in
        ("processes","inputs","results","error","input_stability_error")},sort_keys=True))
    if failure:raise SystemExit(1)


if __name__=="__main__":
    main()
