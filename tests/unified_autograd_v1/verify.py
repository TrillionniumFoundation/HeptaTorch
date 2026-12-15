#!/usr/bin/env python3
"""Verify one complete native image against every required scoped integration gate."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "ordinary retained input: " + str(path))
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "evidence", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--wheel-reference-only", action="store_true",
                        help="Report observed wheel results without claiming a private dependency environment.")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B without optimization")
    application, evidence = args.application.resolve(strict=True), args.evidence.resolve(strict=True)
    records, bound = {}, {}

    def load(label, path):
        path = Path(path)
        pin = identity(path)
        value = json.loads(path.read_bytes())
        need(identity(path) == pin, "stable complete record: " + label)
        bound[str(path)] = pin
        records[label] = value
        return value

    app = load("application", application / "report.json")
    build = load("native-build", application / "native/build.json")
    native = identity(application / "native/heptatorch")
    source = identity(application / "native/runtime.hepta")
    need(app["status"] == "PASS_UNIFIED_NATIVE_BUILD_ONLY" and app["all_inputs_unchanged"]
         and app["native"] == native and app["functions"] == 2191 and app["units"] == 40,
         "complete unified application build")
    need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == 2191
         and build["units_planned"] == 40 and build["all_inputs_unchanged"] and not build["objects_reused"]
         and native["sha256"] == build["native_sha256"] and source["sha256"] == build["source_sha256"],
         "one whole freshly compiled native source and executable")
    need(len(re.findall(rb"^fn ", (application / "native/runtime.hepta").read_bytes(), re.M)) == 2191,
         "entire actual HIA function population")
    for path, pin in build["inputs"].items():
        need(identity(path) == pin, "native input changed: " + path)

    def gate(label, status, native_path):
        row = load(label, evidence / label / "report.json")
        need(row["status"] == status, "successful required gate: " + label)
        got = row
        for key in native_path:
            got = got[key]
        need(got == native["sha256"], "gate selected a different executable: " + label)
        return row

    branching = gate("branching", "PASS_TORCH_AND_NATIVE_BRANCHING_REGRESSION", ("binary", "sha256"))
    need(branching["complete12"] and branching["case_count"] == branching["final_reclaimed_cases"] == 12
         and branching["backward_calls"] == 84 and branching["transaction_rollbacks"] == 108
         and branching["actual_torch_executed"] and branching["torch_differential_passed"],
         "complete fresh Torch shared-leaf regression")
    ieee = gate("ieee", "PASS_TORCH_AND_NATIVE_IEEE_REGRESSION", ("binary", "sha256"))
    need(ieee["case_count"] == 52 and ieee["backward_calls"] == 208
         and ieee["all65536_patterns_each_opcode_dtype"] and ieee["actual_torch_executed"]
         and ieee["torch_differential_passed"], "all IEEE values and exact actual Torch comparison")
    for label, row in (("branching", branching), ("ieee", ieee)):
        need(identity(evidence / label / "reference.json")["sha256"] == row["reference"]["sha256"]
             and row["reference_process"]["exit_code"] == 0, "unchanged fresh reference: " + label)

    finite = gate("finite284", "PASS_NATIVE_ORIGINAL_FINITE_SUCCESSOR_REGRESSION", ("binary", "sha256"))
    need(finite["complete284"] and finite["cases_executed"] == finite["final_reclaimed_cases"] == 284
         and finite["counts"] == {
             "leaf": dict(cases=136, original_finite=120, retained_refusals=12, explicit_nonfinite_migrations=4),
             "chain": dict(cases=148, original_finite=132, retained_refusals=12, explicit_nonfinite_migrations=4)}
         and not finite["actual_torch_executed"] and not finite["original_results_modified"],
         "all unchanged finite inputs and explicitly separated migrations")

    isolation = gate("isolation", "PASS_NATIVE_AUTOGRAD_SESSION_ISOLATION", ("binary", "sha256"))
    need(isolation["complete8"] and isolation["cases_executed"] == 8
         and isolation["neutral_no_binding_checks"] >= 48 and isolation["actual_native_executed"],
         "every family/rank/dtype case, including all neutral None get/clear controls")
    interleaving = gate("interleaving", "PASS_NATIVE_LAYOUT_AUTOGRAD_INTERLEAVING", ("binary", "sha256"))
    need(interleaving["case_count"] == 6 and interleaving["backward_calls"] == 42
         and interleaving["layout_successes"] == interleaving["layout_complete_rollbacks"] == 42,
         "complete live backward/layout interleaving")

    recorded = gate("fresh44", "PASS_NEW_NATIVE44_AGAINST_FRESH_TORCH30",
                    ("binding", "native", "sha256"))
    need(recorded["children"] == 44 and recorded["supported_lifetimes"] == 26
         and recorded["native_domain_refusal_children"] == 4 and recorded["native_control_children"] == 14
         and recorded["actual_torch_comparison"],
         "unchanged original native children with fresh actual Torch reference")
    need(recorded["binding"]["source"]["sha256"] == source["sha256"],
         "fresh-reference gate binds the actual whole new source")
    fresh30 = load("fresh30", evidence / "fresh30/report.json")
    need(fresh30["status"] == "PASS_ACTUAL_TORCH_FROZEN30_FINITE_REFERENCE"
         and fresh30["cases"] == 30 and fresh30["actual_torch_executed"]
         and fresh30["immutable_wheel_members_verified_before_and_after"]
         and not fresh30["complete_private_reference_custody"],
         "complete actual finite reference with its original custody scope unchanged")
    need(recorded["reference"]["report"] == identity(evidence / "fresh30/report.json")
         and recorded["reference"]["observations"] == identity(evidence / "fresh30/reference/observations.jsonl"),
         "fresh44 consumes the exact fresh30 records included in this bundle")

    expand_reference = load("expand-reference", evidence / "expand-reference/report.json")
    expand_rows = identity(evidence / "expand-reference/cases.jsonl")
    need(expand_reference["status"] == "PASS_ACTUAL_PINNED_TORCH_EXPAND_REFERENCE"
         and expand_reference["count"] == 2676 and expand_reference["torch_executed"]
         and expand_reference["observations"] == expand_rows, "complete fresh expand reference")
    expand = gate("expand", "PASS_NATIVE_EXPAND_SCOPED_TESTS", ("native_sha256",))
    need(expand["fixed_cases"] == 138 and expand["supplied_reference_cases"] == 2676 and expand["cases"] == 2814
         and expand["actual_reference"]["sha256"] == expand_rows["sha256"] and expand["native_executed"]
         and expand["exit_code"] == 0, "full fixed and fresh-reference expand populations")
    storage = load("expand-owner-replay", evidence / "expand/owner-replay.json")
    need(storage["status"] == "PASS_COMPLETE_OWNER_STORAGE_READBACK"
         and storage["observations"] == expand["owner_observations"]
         and storage["complete_native_report_sha256"] == identity(evidence / "expand/report.json")["sha256"]
         and storage["complete_witnesses_sha256"] == identity(evidence / "expand/owner-witnesses.jsonl")["sha256"]
         and storage["native_sha256"] == native["sha256"] and not storage["owner_bytes_sampled"],
         "lossless readback of every complete expand Owner observation")
    repeat_reference = load("repeat-reference", evidence / "repeat-reference/report.json")
    repeat = gate("repeat", "PASS_NATIVE_REPEAT_FINITE_DIFFERENTIAL", ("build", "native_sha256"))
    repeat_inputs = load("repeat-inputs", evidence / "repeat/inputs.json")
    need(repeat_reference["status"] == "PASS_ACTUAL_TORCH_FINITE_REFERENCE"
         and repeat_reference["cases"] == repeat["cases"] == 2004
         and repeat_reference["torch_executed"] and repeat["actual_torch_comparison"] and not repeat["smoke"]
         and identity(evidence / "repeat-reference/observations.jsonl.gz")["sha256"] ==
         repeat_reference["observations_sha256"], "complete repeat/tile actual differential")
    need(repeat_inputs["reference_sha256"] == repeat_reference["observations_sha256"]
         and repeat_inputs["limit"] is None and repeat_inputs["build"] == repeat["build"],
         "the entire actual repeat reference was consumed by this selected image")
    need(repeat_reference["torch_version"] == "2.15.0+cpu"
         and repeat_reference["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
         "fixed repeat reference version and source commit")
    boundary_reference = load("repeat-boundary-reference", evidence / "repeat-boundary-reference/report.json")
    boundary = gate("repeat-boundary432", "PASS_NATIVE_REPEAT_BOUNDARY_DIFFERENTIAL", ("build", "native_sha256"))
    need(boundary["cases"] == 432 and boundary["successes"] == 288 and boundary["errors"] == 144
         and boundary["complete_failure_owner_rollbacks"] == 144 and boundary["all_owners_reclaimed"]
         and boundary["actual_torch_comparison"] and not boundary["original_2004_population_modified"]
         and boundary["original_execute_function_unchanged"], "complete signed-boundary repeat population")
    need(boundary_reference["status"] == "PASS_ACTUAL_TORCH_BOUNDARY_REFERENCE"
         and boundary_reference["torch_executed"] and boundary_reference["cases"] == 432
         and boundary_reference["population_sha256"] == boundary["population_sha256"]
         and boundary_reference["torch_version"] == "2.15.0+cpu"
         and boundary_reference["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and boundary["reference"]["report_sha256"] == identity(evidence / "repeat-boundary-reference/report.json")["sha256"]
         and boundary["reference"]["observations_sha256"] == identity(evidence / "repeat-boundary-reference/observations.jsonl.gz")["sha256"],
         "actual boundary reference and all observations consumed by the same native executable")
    unfold_reference = load("unfold-reference", evidence / "unfold-reference/report.json")
    unfold = gate("unfold", "PASS_NATIVE_UNFOLD_ACTUAL_DIFFERENTIAL", ("build", "native_sha256"))
    need(unfold_reference["status"] == "PASS_ACTUAL_TORCH_UNFOLD_REFERENCE"
         and unfold_reference["cases"] == unfold["cases"] == 1800 and unfold_reference["torch_executed"]
         and unfold["actual_torch_comparison"] and unfold["reference"]["report_sha256"] ==
         identity(evidence / "unfold-reference/report.json")["sha256"]
         and identity(evidence / "unfold-reference/cases.jsonl")["sha256"] == unfold_reference["cases_sha256"],
         "complete unfold actual differential with representation refusals kept separate")
    for label, ref in (("expand-reference", expand_reference), ("unfold-reference", unfold_reference)):
        need(ref["wheel_before"] == ref["wheel_after"] == dict(bytes=209530490,
                 sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3")
             and ref["immutable_installed_members"] == 12567
             and ref["process"]["torch_version"] == "2.15.0+cpu"
             and ref["process"]["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
             "whole wheel and immutable installed members before/after: " + label)
        before = load(label + "-installed-before", evidence / label / "installed-before.json")
        after = load(label + "-installed-after", evidence / label / "installed-after.json")
        need(before == after and before["count"] == len(before["members"]) == 12567,
             "whole immutable member population: " + label)

    controls = gate("repeat-controls", "PASS_NATIVE_REPEAT_CONTROLS", ("build", "native_sha256"))
    need(controls["counts"] == dict(actual_allocation_failures=6, same_child_recoveries=6,
         autograd_refusals=26, dimension_cap_refusals=12, dimension_cap_successes=12, protocol_refusals=210),
         "all allocation failures, same-child recoveries and protocol controls")
    combined = gate("expand-repeat", "PASS_NATIVE_EXPAND_REPEAT_INTEGRATION", ("native_sha256",))
    need(len(combined["cases"]) == 36 and combined["exit_code"] == 0,
         "complete retained expand/repeat integration")

    private = not args.wheel_reference_only
    if private:
        before = load("oracle-before", evidence / "oracle-before.json")
        after = load("oracle-after", evidence / "oracle-after.json")
        need(before["status"] == after["status"] == "PASS_PINNED_TORCH_ORACLE_IDENTITY"
             and before["installed"] == after["installed"] and before["wheel"] == after["wheel"],
             "private installed official reference unchanged")
        before_import = load("reference-import-before", evidence / "reference-import-before.json")
        after_import = load("reference-import-after", evidence / "reference-import-after.json")
        plan = identity(evidence / "complete-reference-dependencies.json")
        need(before_import["reference_import_executed"] and after_import["reference_import_executed"]
             and before_import["status"] == after_import["status"] ==
             "PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT",
             "complete private dependency import gates")
        need(before_import["plan_sha256"] == after_import["plan_sha256"] == plan["sha256"]
             and before_import["prefix"] == after_import["prefix"] == before["prefix"] == after["prefix"],
             "both private import observations bind the same dependency plan and Torch environment")
    need(identity(application / "native/heptatorch") == native
         and identity(application / "native/runtime.hepta") == source, "complete final image unchanged")
    for path, pin in bound.items():
        need(identity(path) == pin, "complete evidence record changed: " + path)
    summary = dict(schema="heptatorch.unified-native-integration.v1",
        status=("PASS_UNIFIED_NATIVE_PRIVATE_DEPENDENCIES" if private else "PASS_UNIFIED_NATIVE_OBSERVED_TORCH"),
        native=native, source=source, functions=2191, units=40, same_image_all_native_gates=True,
        private_reference_dependencies_verified=private, actual_torch_executed=True,
        fresh44_reference_kind="fresh actual frozen30 Torch observations compared with the historical fields",
        original_complete_private_interpreter_custody_replayed=False,
        counts=dict(branching=12, ieee=52, original_finite_successor=284, family_isolation=8,
                    mixed_layout_backward=6, original_add_chain_native=44, expand_fixed=138,
                    expand_actual=2676, repeat_actual=2004, repeat_boundary_actual=432,
                    unfold_population=1800, expand_repeat=36),
        native_unfold_representation_refusals=unfold["population_representation_refusals"],
        actual_unfold_accepted_domain_comparisons=unfold["actual_accepted_domain_comparisons"],
        gate_statuses={label: value.get("status", "COMPLETE_MEMBER_MAP") for label, value in records.items()},
        complete_record_identities=bound, whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    need(not args.output.exists(), "new integration result")
    args.output.write_text(json.dumps(summary, indent=2, sort_keys=True, allow_nan=False) + "\n")
    print(json.dumps({k: summary[k] for k in ("status", "functions", "units", "native", "counts",
          "private_reference_dependencies_verified", "full_pytorch_rewrite_complete")}, sort_keys=True))


if __name__ == "__main__":
    main()
