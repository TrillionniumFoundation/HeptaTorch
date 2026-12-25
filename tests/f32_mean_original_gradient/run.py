#!/usr/bin/env python3
"""Run the bound original gradient method in three stages; never build an image."""
import argparse
import json
from pathlib import Path
import sys
from common import *
SUITE=Path(__file__).resolve().parent
ROOT=SUITE.parents[1]
sys.path.insert(0,str(ROOT/"tests"))
import current_runtime_process as supervisor
import pinned_reference_custody as custody

def bind(path, expected=None):
    raw = Path(path).read_bytes()
    if expected is not None:
        require(sha(raw) == expected, "complete fixed framework/readback input")
    return raw

def observed_reference(q, out, phase, capture_report=None, native_report=None):
    target = out / ("reference-" + phase)
    execution = out / ("execution-reference-" + phase)
    execution.mkdir()
    binding = {"phase": phase, "request": q}
    if phase == "compare":
        binding.update(capture_report=capture_report, native_report=native_report)
    put(target.with_name(target.name + ".binding.json"), binding)
    argv = [q["reference_python"]["path"], "-B", str(SUITE / "reference.py"), "--output", str(target)]
    result = custody.supervise(supervisor, argv, execution, 300, ROOT, bind)
    put(execution / "process.json", result)
    process_complete(execution, result)
    report_path = target / "report.json"
    report_raw = report_path.read_bytes()
    report = json.loads(report_raw)
    custody_result = custody.read(ROOT, target, execution, report, bind,
                                  "tests/f32_mean_original_gradient/reference.py", allow=False)
    put(execution / "READBACK.json", custody_result)
    require(report["phase"] == phase and report["production_oracle_qualified"] is True,
            "same strict actual original-method reference phase")
    return report, {"path": str(report_path), **pin(report_raw)}, result


def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--request",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    raw=a.request.read_bytes();q=json.loads(raw);check_ready(q)
    require(Path.cwd().resolve()==ROOT and sys.flags.dont_write_bytecode and not sys.flags.optimize,"exact runner -B/cwd")
    fixed,files,S,K=check_inputs(q,ROOT,SUITE);out=a.output.resolve()
    require(not out.exists() and not out.is_symlink() and not out.is_relative_to(ROOT),"fresh outside output")
    out.mkdir(parents=True);(out/"REQUEST.json").write_bytes(raw)
    result={"schema":SCHEMA,"status":"RUNNING","source":q["source"],"cold":q["cold"],"native":q["native"],
        "client_root":q["client_root"],"upstream_commit":fixed["upstream_commit"],"original_test_method":METHOD,
        "original_test_cases":1,"original_sample_specifications":20,"custom_expected_values_or_tolerances":False,
        "compiler_source_or_cold_admission_executed":False,"prior_qualification_transferred":False,
        "graph_identity_or_next_functions_qualified":False,"stages":{}}
    try:
        capture,cp,process=observed_reference(q,out,"capture")
        result["stages"]["reference_capture"]={"report":cp,"process":process}
        require(capture["status"]=="OBSERVED_ORIGINAL_MEAN_GRADIENT_REFERENCE"
            and capture["original"]["status"]=="PASS_ORIGINAL_TORCH_METHOD","complete original capture")
        target=out/"native";execution=out/"execution-native";execution.mkdir()
        bp=put(out/"NATIVE_BINDING.json",{"request":q,"capture_report":cp})
        argv=[q["reference_python"]["path"],"-B",str(SUITE/"native.py"),"--binding",bp["path"],"--output",str(target)]
        process=supervisor.execute(argv,execution,300,cwd=ROOT);put(execution/"process.json",process)
        process_complete(execution,process,require_success=False)
        nr=(target/"report.json").read_bytes();native=json.loads(nr);np={"path":str(target/"report.json"),**pin(nr)}
        result["stages"]["native"]={"report":np,"process":process}
        require(native["capture_report"]==cp and native["source"]==q["source"] and native["cold"]==q["cold"]
            and native["native"]==q["native"] and native["native_imported_oracle_modules"]==[],
            "complete actual native/reference separation")
        require(process["exit_code"]==0 and native["status"]=="OBSERVED_NATIVE_MEAN_GRADIENT_METHOD",
            "actual original native method completed")
        require(native["owner"]["only_descriptor_pages_remain"] is True
            and native["owner"]["all_eight_tables_checked"] is True
            and native["replay"]["all_wire_bytes_equal"] is True,"original Owner and complete wire replay")
        comparison,mp,process=observed_reference(q,out,"compare",capture_report=cp,native_report=np)
        result["stages"]["original_comparison"]={"report":mp,"process":process}
        require(comparison["status"]=="OBSERVED_ORIGINAL_MEAN_GRADIENT_COMPARISON","complete strict original comparer")
        passed=comparison["comparison"]["status"]=="PASS"
        result.update(status="PASS_ORIGINAL_MEAN_CPU_VARIANT_GRADIENT" if passed else "FAIL_ORIGINAL_MEAN_CPU_VARIANT_GRADIENT",
            numerical_success=passed,native_mean_calls=60,native_backward_calls=40,original_native_assertions=40,
            owner_and_replay_complete=True)
        check_inputs(q,ROOT,SUITE);require(a.request.read_bytes()==raw,"bound request unchanged")
    except BaseException as e:result.update(status="FAILED_EXECUTION_OR_CUSTODY",error=error_record(e))
    put(out/"REPORT.json",result)
    print(json.dumps({k:result.get(k) for k in ("status","original_test_cases","original_sample_specifications",
        "native_mean_calls","native_backward_calls","error")},sort_keys=True),flush=True)
    return 0 if result["status"]=="PASS_ORIGINAL_MEAN_CPU_VARIANT_GRADIENT" else 1

if __name__=="__main__":raise SystemExit(main())
