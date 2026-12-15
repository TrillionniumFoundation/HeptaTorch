#!/usr/bin/env python3
"""Require logical finite evidence and original complete options320 on one image."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(ok,message):
    if not ok:
        raise AssertionError(message)


def module(path,name):
    spec = importlib.util.spec_from_file_location(name,path)
    result = importlib.util.module_from_spec(spec)
    sys.modules[name] = result
    spec.loader.exec_module(result)
    return result


def pin(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("build","reference","native","replay","options-reference","options-native","options-replay","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    driver = module(HERE/"native.py","logical230_final_binding")
    build = driver.bind_build(args.build.resolve(),args.build.resolve()/"native/heptatorch")
    need(build["functions"]==2322,"integration gate requires the options2317-based complete2322 successor")
    _,reference = driver.bind_reference(args.reference.resolve())
    native = json.loads((args.native/"report.json").read_text())
    replay = json.loads((args.replay/"report.json").read_text())
    need(native["status"]=="PASS_FINITE_NATIVE_DIFFERENTIAL" and native["cases_completed"]==489
         and native["grad_input_cases"]==5 and native["grad_input_reduction_calls"]==30
         and native["native"]==replay["native"]==build["native"]
         and native["source_sha256"]==replay["source_sha256"]==build["source_sha256"],
         "one complete logical runtime/image with all selected grad and detached inputs")
    need(replay["status"]=="PASS_RETAINED_FINITE_EVIDENCE" and replay["cases"]==489
         and replay["reduction_results"]==1467 and replay["grad_input_reduction_results"]==30
         and replay["native_report_sha256"]==pin(args.native/"report.json")["sha256"],
         "complete logical retained-evidence readback")
    options_root = ROOT/"tests/typed_owned_sgd_options_v1"
    original = module(options_root/"run.py","logical230_original_options_reader")
    fixtures = module(options_root/"cases.py","logical230_original_options_cases")
    samples,options_reference = original.read_reference(args.options_reference.resolve(),fixtures)
    options = json.loads((args.options_native/"report.json").read_text())
    owners = json.loads(args.options_replay.read_text())
    need(options["status"]=="PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_SGD_OPTIONS"
         and options["cases_executed"]==320 and options["complete320"]
         and options["reference_mismatches"]==0 and options["all_selected_cases_executed"]
         and options["all_inputs_unchanged"] and options["all_selected_cases_reclaimed"]
         and not options["unexecuted_case_ids"]
         and options["selected_case_ids"]==[sample["id"] for sample in samples],
         "unchanged original320 complete numerical, metadata and ownership predicates")
    need({key:options["binary"][key] for key in ("bytes","sha256")}==build["native"]
         and Path(options["binary"]["path"]).resolve()==args.build.resolve()/"native/heptatorch"
         and options["actual_reference"]==options_reference,"original320 ran this new2322 image against the fresh actual reference")
    for name,expected in options["producer_files"].items():
        need(pin(Path(name))=={key:expected[key] for key in ("bytes","sha256")},"unchanged original options producer/input")
    need(owners["status"]=="PASS_COMPLETE_RECORDED_OWNER_READBACK" and owners["cases"]==320
         and owners["all_selected_case_snapshots_read"] and owners["exact_manifest_and_block_census"]
         and owners["native_report"]==pin(args.options_native/"report.json")
         and owners["owner_observations"]==options["owner_storage"]["actual_observations"],
         "every recorded original320 Owner snapshot reconstructed for the new image")
    collection = json.loads((args.options_reference/"collection.json").read_text())
    need(collection["status"]=="PASS_SUPERVISED_ACTUAL_REFERENCE" and collection["cases"]==320
         and collection["actual_torch_completion_verified"],"fresh supervised original320 actual-Torch producer")
    paths = [args.native/"report.json",args.replay/"report.json",args.reference/"report.json",
             args.options_native/"report.json",args.options_replay,args.options_reference/"report.json",
             args.options_reference/"collection.json"]
    report = dict(schema="heptatorch.rankn-logical230.integration.v1",
        status="PASS_LOGICAL230_AND_UNCHANGED_OPTIONS320",functions=2322,
        source_sha256=build["source_sha256"],native=build["native"],logical_cases=489,
        grad_input_cases=5,logical_native_reduction_results=1497,original_options_cases=320,
        original_options_mismatches=0,original_options_owner_observations=owners["owner_observations"],
        complete_original_options_owner_replay=True,reference=reference,options_reference=options_reference,
        reports={str(path.resolve()):pin(path) for path in paths},
        inherited_gate_predicates_changed=False,old_image_results_transferred=False,
        runtime_qualified=False,full_pytorch_rewrite_complete=False,closed_schema_count=0,
        qualification_scope="finite logical230 differential and unchanged original options320 on this one new image")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(report,stream,indent=2,sort_keys=True)
        stream.write("\n")
    print(json.dumps(report,sort_keys=True),flush=True)


if __name__ == "__main__":
    main()
