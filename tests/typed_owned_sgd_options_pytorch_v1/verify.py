#!/usr/bin/env python3
"""Bind all2560 actual public calls to the unchanged original320 numerical gate."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def need(ok, message):
    if not ok:
        raise ValueError(message)

def identity(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "use Python -I -S -B")
    need(not args.output.exists(), "fresh complete public qualification")
    evidence = args.evidence.resolve(strict=True)
    integration_path = evidence / "integration.json"
    integration_pin = identity(integration_path)
    integration = json.loads(integration_path.read_bytes())
    need(integration["status"] == "PASS_OPTIONS2317_PRIVATE_REFERENCE_AND_NATIVE_GATES"
         and integration["complete_mode1_native320"]
         and integration["complete_successful_mode0_native280"]
         and integration["original_captured96"] and integration["original_momentum_view12"]
         and integration["all_required_gates_used_one_native_image"]
         and integration["all_reported_records_unchanged"]
         and not integration["full_pytorch_rewrite_complete"],
         "the unchanged full same-image numerical, Owner, build and private reference gate passed")
    old_verifier = ROOT / "tests/typed_owned_options_training_v1/verify.py"
    need(identity(old_verifier)["sha256"] ==
         "4c853d11fa879d67a125b9ba2ff3df464d2d06da7f539c6e320682eeead852e3",
         "complete unchanged original numerical integration gate")
    bound = {}
    def record(path, require_original=True):
        path = path.absolute()
        need(path.is_file() and not path.is_symlink(), "ordinary whole actual evidence")
        pin = identity(path)
        if require_original:
            need(integration["bound_records"].get(str(path)) == pin,
                 "entire actual record matches the complete original integration census")
        bound[str(path)] = pin
        return json.loads(path.read_bytes())
    report = record(evidence / "options-native320/report.json")
    need(report["status"] == "PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_SGD_OPTIONS"
         and report["actual_public_step_invoked"] is True
         and report["complete320"] and report["cases_executed"] == 320
         and report["public_step_calls"] == 2560
         and report["public_runtime_errors"] == report["caught_exceptions"] == 164
         and report["public_returned_none"] == 2396
         and report["reference_mismatches"] == 0 and report["all_inputs_unchanged"],
         "complete actual320 public call outcomes")
    admission = load_module(HERE / "admission.py", "qualified_public_options_source")
    source = admission.verify(ROOT)
    need(source == report["public_source_derivation"], "complete actual source inverses re-admitted")
    controls = record(evidence / "public-source-controls.json", require_original=False)
    need(controls["status"] == "PASS_PUBLIC_OPTIONS_SOURCE_AND_PROTOCOL_CONTROLS"
         and controls["controls_executed"] == 36 and controls["negative_controls"] == 25
         and controls["source"] == source and controls["synthetic_transport_only"]
         and not controls["native_executed"] and not controls["torch_executed"],
         "bounded synthetic controls remain distinct from actual native execution")
    runner = load_module(ROOT / "tests/typed_owned_sgd_options_v1/run.py", "public_options_original_reader")
    fixtures = load_module(ROOT / "tests/typed_owned_sgd_options_v1/cases.py", "public_options_original_fixtures")
    samples, reference_binding = runner.read_reference(evidence / "options-reference320", fixtures)
    references = list(runner.observation_rows(evidence / "options-reference320"))
    need(reference_binding == report["actual_reference"]
         and [sample["id"] for sample in samples] == report["selected_case_ids"]
         and not report["unexecuted_case_ids"], "entire original320 independently observed population")
    cases = []
    for sample, actual, result in zip(samples, references, report["cases"]):
        need(sample["id"] == actual["input"]["id"] == result["id"], "complete ordered original case")
        directory = evidence / "options-native320" / sample["id"]
        public = record(directory / "public-step-calls.json")
        native = record(directory / "calls.json")
        steps = record(directory / "steps.json")
        need(len(public) == len(steps) == len(actual["steps"]) == 8
             and [row["label"] for row in public] == [row["label"] for row in actual["steps"]],
             "all eight original optimizer calls retained in order")
        failures = 0
        for call, effect, reference in zip(public, steps, actual["steps"]):
            rows = [row for row in native if row["frame"] == call["frame"]]
            need(len(rows) == 1, "one complete original wire receipt per actual public call")
            wire = rows[0]
            need(wire["label"] == call["label"] == reference["label"] == effect["label"]
                 and wire["request_sha256"] == call["request_sha256"]
                 and wire["response_sha256"] == call["response_sha256"]
                 and wire["commands"] == call["real_native_exchanges"] == 1
                 and wire["expected_status"] == wire["actual_status"] == 0
                 and call["request_mode"] == 1 and call["original_command_unchanged"]
                 and call["public_method_invoked"], "real public call binds the unchanged actual native exchange")
            error = None if reference["error"] is None else {key: reference["error"][key] for key in ("type","message")}
            need(call["raised"] == error == effect["error"]
                 and call["returned_none"] == (error is None)
                 and effect["status"] == reference["status"], "actual public Python outcome equals independently observed Torch")
            expected = runner.expected_wire(sample, reference)
            words = expected["words"]
            wanted = dict(success=bool(expected["value"]), error_code=words[3],
                group_index=words[4], occurrence_index=words[5], dtype=words[6], coefficient_bits=words[7])
            need(call["decoded_outcome"] == wanted, "whole independently projected original exception metadata")
            failures += int(error is not None)
        need(result["public_step_calls"] == 8 and result["public_runtime_errors"] == failures
             and result["public_returned_none"] == 8-failures
             and result["reference_mismatches"] == 0 and result["complete_reclamation"]
             and result["all_eight_tables_accounted"], "every complete public trajectory remains qualified")
        cases.append(dict(id=sample["id"], public_calls=8, actual_runtime_errors=failures,
                          returned_none=8-failures, all_actual_wire_receipts_bound=True))
    need(len(cases) == 320 and sum(row["actual_runtime_errors"] for row in cases) == 164,
         "complete original public exception census")
    need(identity(integration_path) == integration_pin and admission.verify(ROOT) == source
         and all(identity(Path(path)) == pin for path,pin in bound.items()),
         "complete original integration, sources and actual public evidence unchanged")
    result = dict(schema="heptatorch.public-options320.qualification.v1",
        status="PASS_PUBLIC_OPTIONS320_AND_COMPLETE_NATIVE_TRAINING_GATES",
        original_integration=integration_pin, source=integration["source"], native=integration["native"],
        functions=2317, original_trajectories=320, public_step_calls=2560,
        returned_none=2396, actual_RuntimeErrors=164, actual_Torch_events_compared=6080,
        source_inverses=source, bound_actual_records=bound, cases=cases,
        complete_owner_readback=integration["complete_owner_observations_replayed"],
        complete_successful_mode0_280=True, complete_captured96=True, complete_momentum_view12=True,
        current_numerical_arithmetic_executed_in_HIA=True, Python_tensor_arithmetic=False,
        original_mode0_contract_changed=False, historical_results_reclassified=False,
        full_optimizer_constructor_qualified=False, full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key:result[key] for key in ("status","original_trajectories","public_step_calls",
        "returned_none","actual_RuntimeErrors","actual_Torch_events_compared")}, sort_keys=True))

if __name__ == "__main__":
    main()
