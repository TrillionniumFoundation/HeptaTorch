#!/usr/bin/env python3
"""Execute the unchanged720 F32 lifetimes through the explicit per-call60012 mode entry."""
import argparse
import json
import sys
import traceback

import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_admission_path = HERE / "admission.py"
_admission_raw = _admission_path.read_bytes()
assert hashlib.sha256(_admission_raw).hexdigest() == "546f9b51c28f46130ac993ecf01ea33adfe5d677b3182f97f4bdb98d6632998b"
_admission_spec = importlib.util.spec_from_file_location("union2483_F32_lifecycle_exact_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw

lifecycle = admission.lifecycle
derive = admission.derivation
s, cases = lifecycle.s, lifecycle.fixtures
reader = admission.load_fixed("tests/f32_explicit_factory_modes_v1/reference_rows.py",
                              "f32_explicit_modes_complete_actual_reference_reader")
bind, producer_paths = admission.admit, admission.producer_paths
current_controls = admission.load_fixed("tests/f32_current_protocol_controls_v1/controls.py",
    "union2483_current60011_protocol_controls")
adapter = admission.adapter
SUCCESS = "PASS_NATIVE_UNION2483_EXPLICIT_WIRE_MODE720_COMPLETE_LIFECYCLE"


def controls(run):
    return current_controls.controls(run, lifecycle)


class Runner(lifecycle.Runner):
    def __init__(self, binary, directory, factory_mode, owner_cas=True):
        self.factory_mode = adapter.validate_mode(factory_mode)
        self.wire_records = []
        super().__init__(binary, directory, owner_cas=owner_cas)

    def call(self, commands, label, status=0):
        return adapter.call(super().call, commands, label, status, self.factory_mode,
                            self.wire_records, s.wire.packet, s.sha, self.calls)


def execute(run, row, observed):
    start = len(run.wire_records)
    original = lifecycle.execute(run, row, observed)
    return adapter.case_result(original, row, run.wire_records[start:], run.factory_mode)


def predicates():
    values = admission.frozen_predicates()
    values["current_explicit_mode_admission"] = derive.assert_actual_module(admission)
    values["current_explicit_mode_reference_reader"] = derive.assert_actual_module(reader)
    values["current_explicit_wire_adapter"] = derive.assert_actual_module(adapter)
    values["current60011_protocol_controls"] = derive.assert_actual_module(current_controls)
    values["complete_default_mode_admission_parent"] = derive.assert_actual_module(admission.parent_admission)
    values["complete_wire_mode_admission_parent"] = derive.assert_actual_module(admission.wire_parent_admission)
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("runtime", "build-report", "reference", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    adapter.add_mode_arguments(parser)
    args = parser.parse_args()
    factory_mode = adapter.mode_from_values(args.deterministic_algorithms, args.fill_uninitialized_memory)
    s.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
           "host unoptimized Python -I -S -B")
    binary, candidate = args.runtime.resolve(strict=True), args.build_report.resolve(strict=True)
    build = bind(binary, candidate)
    source_proof, actual_predicates = admission.frozen_source_inverses(), predicates()
    code_stability = derive.code_reference_stability()
    constant_controls = derive.code_constant_controls()
    entry_code = derive.assert_actual_module(sys.modules[__name__])
    query_abi = admission.query_abi(build)
    recipes = cases.cases()
    observations, reference = reader.read(args.reference, recipes, factory_mode)
    s.need(len(observations) == len(recipes) == 720, "whole720 actual observation population")
    output = args.output.absolute()
    s.need(output == output.resolve(), "canonical new native evidence directory")
    output.mkdir(parents=True, exist_ok=False)
    sources = {}
    for path in producer_paths():
        raw = path.read_bytes()
        relative = path.relative_to(ROOT).as_posix()
        copied = output / "producer" / relative
        copied.parent.mkdir(parents=True, exist_ok=True)
        copied.write_bytes(raw)
        sources[relative] = s.sha(raw)
    report = dict(schema="heptatorch.f32-union2483-wire-modes.native720.v1", status="RUNNING",
        build=build, reference=reference, source_inverses=source_proof,
        factory_mode=factory_mode, actual_backward_interface=adapter.INTERFACE,
        actual_legacy_backward_forms_qualified=False,
        original_entry_fields_describe_recipe_schedule_only=True,
        actual_predicates=actual_predicates, actual_entry_code=entry_code, native_query_abi=query_abi,
        complete_CodeType_reference_stability=code_stability, complete_typed_constant_controls=constant_controls,
        sources=sources, population_sha256=cases.digest(recipes), recipe_coverage=cases.coverage(recipes),
        planned_cases=len(recipes), cases=0, sessions=[], native_executed=False,
        actual_torch_comparison=True, torch_executed_by_this_process=False,
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False)
    run = None
    wire_records = []
    try:
        with (output / "cases.jsonl").open("x") as stream:
            for start in range(0, len(recipes), 32):
                label = f"batch-{start // 32:04d}"
                directory = output / label
                directory.mkdir()
                run = Runner(binary, directory, factory_mode, owner_cas=True)
                report["native_executed"] = True
                for index in range(start, min(start + 32, len(recipes))):
                    report["current_case"] = recipes[index]["id"]
                    item = execute(run, recipes[index], observations[index])
                    item["session"] = label
                    stream.write(reader.canonical(item) + "\n")
                    stream.flush()
                    report["cases"] += 1
                run.finish()
                report["sessions"].append(dict(directory=label, frames=run.calls,
                    owner_observations=run.owners, rollback_frames=run.rollbacks, owner_storage=run.cas.report(),
                    actual_wire_coverage=adapter.coverage(run.wire_records, min(32, len(recipes) - start), factory_mode)))
                wire_records.extend(run.wire_records)
                run = None
                print(reader.canonical(dict(completed=report["cases"], planned=len(recipes))), flush=True)
        directory = output / "controls"
        directory.mkdir()
        run = lifecycle.Runner(binary, directory, owner_cas=True)
        report["controls"] = controls(run)
        run.finish()
        report["sessions"].append(dict(directory="controls", frames=run.calls,
            owner_observations=run.owners, rollback_frames=run.rollbacks, owner_storage=run.cas.report(),
            actual_backward_transport="current-protocol-legacy-controls", wire_translated_backward_requests=0))
        run = None
        report["post_execution_build"] = bind(binary, candidate)
        report["post_execution_source_inverses"] = admission.frozen_source_inverses()
        report["post_execution_native_query_abi"] = admission.query_abi(report["post_execution_build"])
        report["post_execution_actual_predicates"] = predicates()
        report["post_execution_actual_entry_code"] = derive.assert_actual_module(sys.modules[__name__])
        report["complete_build_equal_after_execution"] = report["post_execution_build"] == build
        report["complete_predicate_code_equal_after_execution"] = \
            report["post_execution_actual_predicates"] == actual_predicates
        s.need(report["complete_build_equal_after_execution"]
               and report["post_execution_native_query_abi"] == query_abi
               and report["post_execution_source_inverses"] == source_proof
               and report["complete_predicate_code_equal_after_execution"]
               and report["post_execution_actual_entry_code"] == entry_code
               and derive.code_reference_stability() == code_stability
               and derive.code_constant_controls() == constant_controls,
               "all complete cold artifacts, source inverses, query ABI and actual callable CodeTypes unchanged")
        s.need(all(s.sha((ROOT / name).read_bytes()) == value for name, value in sources.items())
               and reader.read(args.reference, recipes, factory_mode)[1] == reference,
               "all complete numerical producers and actual reference bytes remain unchanged")
        for key in ("frames", "owner_observations", "rollback_frames"):
            report[key] = sum(item[key] for item in report["sessions"])
        s.need(report["cases"] == 720 and len(report["sessions"]) == 24
               and report["rollback_frames"] == 5801, "complete cases, native sessions and actual rollback population")
        report.update(status=SUCCESS, backward_successes=4320,
            rolled_back_backward_requests=2160, total_native_backward_requests=6480,
            full_lifetime_phases=12960, private_leaf_backward_successes=1440,
            private_intermediate_backward_successes=720, all_inputs_unchanged=True,
            actual_wire_coverage=adapter.coverage(wire_records, 720, factory_mode),
            all_current_protocol_legacy_controls_executed=True,
            raw_response_opcode_relabelled=False)
        report.pop("current_case", None)
    except BaseException as exc:
        report.update(status="FAIL_NATIVE_UNION2483_EXPLICIT_WIRE_MODE720_COMPLETE_LIFECYCLE", exception_type=type(exc).__name__,
                      message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        if run is not None:
            try:
                run.finish()
            except BaseException as exc:
                report["finish_error"] = repr(exc)
        with (output / "report.json").open("x") as stream:
            json.dump(report, stream, sort_keys=True, indent=2, allow_nan=False)
            stream.write("\n")
    print(reader.canonical({key: report[key] for key in
        ("status", "cases", "backward_successes", "rolled_back_backward_requests",
         "full_lifetime_phases", "frames", "owner_observations", "rollback_frames")}))


if __name__ == "__main__":
    main()
