#!/usr/bin/env python3
"""Bind finite231, complete230 and complete original options320 to one2332 image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def need(ok,message):
    if not ok:
        raise AssertionError(message)


def pin(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build","reference","native","replay","legacy-gate","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("axis231_final_native_binding",HERE/"native.py")
    driver = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(driver)
    build = driver.bind_build(args.build.resolve(),args.build.resolve()/"native/heptatorch")
    _,reference = driver.bind_reference(args.reference.resolve())
    need(build["functions"]==2332,"exact combined2332 source profile")
    native = json.loads((args.native/"report.json").read_bytes())
    replay = json.loads((args.replay/"report.json").read_bytes())
    legacy = json.loads(args.legacy_gate.read_bytes())
    need(native["status"]=="PASS_FINITE_NATIVE_DIFFERENTIAL" and native["cases_completed"]==285
         and native["cases_planned"]==285 and native["grad_input_cases"]==5
         and native["reduction_calls"]==reference["reduction_calls"]
         and native["grad_input_reduction_calls"]==reference["grad_reduction_calls"]
         and native["normalized_axis_refusals"]==reference["refused_cases"]
         and native["alias_lifetimes"]==6 and native["alias_reduction_calls"]==30,
         "complete finite axis-call, grad, alias and refusal population")
    need(replay["status"]=="PASS_RETAINED_FINITE_EVIDENCE" and replay["cases"]==285
         and replay["structural_numerical_cases"]==285
         and replay["reduction_results"]==reference["reduction_calls"]
         and replay["grad_input_reduction_results"]==reference["grad_reduction_calls"]
         and replay["normalized_axis_refusals"]==reference["refused_cases"]
         and replay["alias_lifetimes"]==6 and replay["alias_reduction_results"]==30
         and replay["native_report_sha256"]==pin(args.native/"report.json")["sha256"],
         "every retained axis transport/Owner/numerical witness replayed")
    need(legacy["status"]=="PASS_LOGICAL230_AND_UNCHANGED_OPTIONS320" and legacy["functions"]==2332
         and legacy["logical_cases"]==489 and legacy["grad_input_cases"]==5
         and legacy["logical_native_reduction_results"]==1497
         and legacy["original_options_cases"]==320 and legacy["original_options_mismatches"]==0
         and legacy["complete_original_options_owner_replay"]
         and legacy["inherited_gate_predicates_changed"] is False
         and legacy["old_image_results_transferred"] is False,
         "complete original230 predicates and original320 on this successor")
    need(native["native"]==replay["native"]==legacy["native"]==build["native"]
         and native["source_sha256"]==replay["source_sha256"]==legacy["source_sha256"]==build["source_sha256"],
         "one exact complete2332 source/image across all gates")
    for path,expected in legacy["reports"].items():
        need(pin(Path(path))==expected,"every retained original230/options320 receipt unchanged")
    binding = json.loads((args.native/"inputs.json").read_bytes())
    need(pin(args.native/"inputs.json")==native["inputs"] and binding["build"]==build
         and binding["reference"]==reference,"complete execution binding unchanged")
    for path,expected in binding["sources"].items():
        need(pin(Path(path))==expected,"all bound candidate/borrowed source files unchanged")
    reports = [args.reference/"report.json",args.native/"report.json",args.replay/"report.json",args.legacy_gate]
    report = dict(schema="heptatorch.rankn-logical231.integration.v1",
        status="PASS_FINITE231_COMPLETE230_AND_ORIGINAL_OPTIONS320",functions=2332,
        source_sha256=build["source_sha256"],native=build["native"],axis_cases=285,
        axis_reduction_results=reference["reduction_calls"],axis_grad_input_cases=5,
        axis_grad_reduction_results=reference["grad_reduction_calls"],axis_alias_results=30,
        normalized_axis_refusals=reference["refused_cases"],complete_logical230_cases=489,
        complete_logical230_reduction_results=1497,original_options_cases=320,
        original_options_mismatches=0,complete_original_options_owner_replay=True,
        inherited_numerical_ownership_refusal_populations_changed=False,old_image_evidence_transferred=False,
        reports={str(path.resolve()):pin(path) for path in reports},reference=reference,
        runtime_qualified=False,full_pytorch_rewrite_complete=False,closed_schema_count=0,
        qualification_scope="finite six-dtype rank64 axis/all-axis logical reductions plus unchanged original options320")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(report,stream,indent=2,sort_keys=True)
        stream.write("\n")
    print(json.dumps(report,sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
