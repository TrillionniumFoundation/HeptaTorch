#!/usr/bin/env python3
"""Require actual unfold observations and complete parent layout comparisons on exact2102."""
import argparse
import json
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import cold_pair as cold
import preflight

LAYOUT_READER = ROOT / "tests/layout_extensions_v1/final.py"
LAYOUT_READER_SHA = "b30118c119a8def3bc772e3c5c71a292ae46f58f2543dcc1c72686502fe912e8"
need, load = cold.need, cold.load


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=cold.sha(raw))


def parent_layout_reader():
    """Change only explicit evidence paths and cold-image selection in the whole original gate."""
    original = LAYOUT_READER.read_bytes()
    need(cold.sha(original) == LAYOUT_READER_SHA, "whole fixed parent layout differential predicate")
    edits = (
        ('HERE / "cold_pair.py"', 'ROOT / "tests/unfold2102_ci_v1/cold_pair.py"'),
        ('"repeat-cold1/native"', '"unfold-cold1/native"'),
        ('"repeat-cold2/native"', '"unfold-cold2/native"'),
        ('"cold-pair-before.json"', '"unfold-cold-pair-before.json"'),
        ('"expand-native/report.json"', '"unfold-parent-expand-native/report.json"'),
        ('"repeat-native/report.json"', '"unfold-parent-repeat-native/report.json"'),
        ('"repeat-controls/report.json"', '"unfold-parent-repeat-controls/report.json"'),
        ('"expand-repeat-integration/report.json"', '"unfold-parent-integration/report.json"'),
    )
    derived = original
    for before, after in edits:
        need(derived.count(before.encode()) == 1, "exact original layout selection context")
        derived = derived.replace(before.encode(), after.encode())
    inverse = derived
    for before, after in reversed(edits):
        need(inverse.count(after.encode()) == 1, "exact inverse layout selection context")
        inverse = inverse.replace(after.encode(), before.encode())
    need(inverse == original and LAYOUT_READER.read_bytes() == original,
         "whole original layout reader inverse; all numerical and Owner predicates unchanged")
    module = types.ModuleType("unfold2102_parent_layout_original_gate")
    module.__file__ = str(LAYOUT_READER)
    exec(compile(derived, str(LAYOUT_READER) + ":explicit2102-selection", "exec",
                 dont_inherit=True, optimize=0), module.__dict__)
    return module, dict(original_sha256=LAYOUT_READER_SHA, derived_sha256=cold.sha(derived),
        whole_original_source_inverse=True, changes="only explicit evidence paths and cold-image selector",
        all_original_actual_Torch_native_Owner_and_integration_predicates_preserved=True)


def capture_inventory(directory, reader):
    facts = {}
    for path in sorted(directory.rglob("*")):
        need(not path.is_symlink(), "ordinary original capture paths")
        if path.is_file():
            facts[str(path.relative_to(directory))] = reader.identity(reader.read(path))
    need(len(facts) > 0, "complete original capture inventory")
    return facts


def complete(directory):
    directory = Path(directory).resolve(strict=True)
    def document(name):
        return json.loads((directory / name).read_bytes())
    parent = document("qualification.json")
    need(parent["status"] == "PASS_LAYOUT2096_FRESH_LAYOUT_DIFFERENTIAL_AND_HISTORICAL_CHAIN_REGRESSION"
         and parent["functions"] == 2096 and parent["source_sha256"] == cold.PARENT_SOURCE_SHA
         and parent["native_sha256"] == cold.PARENT_ELF_SHA
         and parent["fresh_layout_Torch_execution"] is True and parent["fresh_chain_Torch_execution"] is False,
         "separately completed2096 gate; its historical AD result remains scoped to2096")
    parent_reader, parent_inverse = parent_layout_reader()
    layout = parent_reader.complete(directory)
    need(layout["functions"] == 2102 and layout["units"] == 38
         and layout["source_sha256"] == cold.SOURCE_SHA and layout["native_sha256"] == cold.ELF_SHA
         and layout["compared_native_artifacts"] == 120
         and layout["expand_fixed_cases"] == 138 and layout["expand_actual_reference_cases"] == 2676
         and layout["expand_total_cases"] == 2814 and layout["repeat_actual_reference_cases"] == 2004
         and layout["expand_repeat_integration_cases"] == 36,
         "all complete parent layout populations on the same second2102 image")
    repeat_controls = document("unfold-parent-repeat-controls/report.json")
    expected_parent_controls = dict(protocol_refusals=210, dimension_cap_successes=12,
        dimension_cap_refusals=12, autograd_refusals=26, actual_allocation_failures=6, same_child_recoveries=6)
    need(repeat_controls["counts"] == expected_parent_controls
         and repeat_controls["owner_cas"]["full_raw_owner_bytes_retained"] is True,
         "complete parent repeat protocol, boundary, AD, real OOM and same-process recovery controls")

    native_module = load(ROOT / "tests/rankn_unfold_v1/native.py", "unfold2102_current_native_producer")
    rows = native_module.cases.cases()
    analytic = [native_module.model.expected(row) for row in rows]
    original_reader = load(ROOT / "tests/rankn_unfold_v1/reference_rows.py", "unfold2102_whole_actual_reference_reader")
    reference_dir = directory / "unfold-reference"
    predictions, kinds, actual_outcomes, binding = original_reader.read(
        reference_dir, rows, analytic, native_module.s, native_module.load, native_module.HERE, native_module.cases)
    reference, native = document("unfold-reference/report.json"), document("unfold-native/report.json")
    expected_counts = dict(torch_successes=1242, torch_errors=558, supported_successes=1242,
                           unrepresentable_successes=0)
    need(reference["status"] == "PASS_ACTUAL_TORCH_UNFOLD_REFERENCE"
         and reference["torch_executed"] is True and reference["native_executed"] is False
         and reference["cases"] == reference["planned_cases"] == len(rows) == 1800
         and reference["population_sha256"] == preflight.POPULATION_SHA
         and reference["counts"] == expected_counts
         and reference["observations"] == identity(reference_dir / "cases.jsonl")
         and reference["process"]["torch_version"] == layout["torch_version"]
         and reference["process"]["torch_git"] == layout["torch_git"],
         "entire separately observed fixed Torch population and literal outcome census")
    need(kinds == ["actual_torch"] * 1800 and binding["accepted_domain_comparisons"] == 1800
         and binding["native_representation_refusals"] == 0,
         "all frozen population rows are in the admitted actual comparison domain")
    controls = dict(header_and_handle_refusals=13, explicit_ad_refusals=20, late_error_rollbacks=2,
                    representability_refusals=5, empty_boundary_successes=1)
    need(native["status"] == "PASS_NATIVE_UNFOLD_ACTUAL_DIFFERENTIAL"
         and native["native_executed"] is True and native["actual_torch_comparison"] is True
         and native["cases"] == 1800 and native["population_sha256"] == preflight.POPULATION_SHA
         and native["coverage"] == native_module.cases.coverage(rows)
         and native["successes"] == 1242 and native["refusals"] == native["argument_refusals"] == 558
         and native["actual_accepted_domain_comparisons"] == 1800
         and native["population_representation_refusals"] == 0
         and native["separate_representation_controls"] == 5
         and native["controls"] == controls and native["reference"] == binding,
         "all actual unfold comparisons plus separate native controls")
    need(native["build"] == dict(functions=2102, units_planned=38,
         source_sha256=cold.SOURCE_SHA, native_sha256=cold.ELF_SHA), "unfold uses the same full selected2102 image")
    sessions = native["sessions"]
    need(len(sessions) == 58 and all(row["exit_code"] == 0 and row["stdout_EOF"] is True
         and row["stderr_EOF"] is True for row in sessions), "every native child completed with both raw stream EOFs")
    need(native["frames"] == sum(row["frames"] for row in sessions) == 12357
         and native["owner_observations"] == sum(row["owners"] for row in sessions) == 11035
         and native["rollback_frames"] == sum(row["rollbacks"] for row in sessions) == 1840,
         "complete actual native frame, Owner and whole-state rollback census")
    need(all(native[name] is False for name in ("runtime_qualified", "full_pytorch_rewrite_complete",
         "complete_original_regression_executed", "native_oom_recovery_executed")),
         "unfold scope flags remain explicit and separate from parent controls")
    completed = [json.loads(line) for line in (directory / "unfold-native/cases.jsonl").read_bytes().splitlines()]
    need(len(completed) == len({row["id"] for row in completed}) == 1800,
         "one complete native result per unique frozen recipe")
    for recipe, result, expected, upstream_outcome in zip(rows, completed, predictions, actual_outcomes):
        need(result["id"] == recipe["id"] and result["status"] == "PASS"
             and result["expectation_kind"] == "actual_torch"
             and result["actual_torch_outcome"] == upstream_outcome
             and result["outcome"] == expected["outcome"]["status"],
             "all native records retain the exact original upstream status and input order")
        if result["outcome"] == "success":
            need(all(result[key] is True for key in ("root_retained", "exact_storage_alias",
                 "complete_mutation_checked", "all_owners_reclaimed")), "complete view lifetime and shared mutation")
        else:
            need(result["complete_owner_rollback"] is True, "whole Owner rollback on every refused actual row")
    for relative, digest in native["sources"].items():
        source = ROOT / relative
        preserved = directory / "unfold-native/producer" / relative
        need(identity(source)["sha256"] == digest and source.read_bytes() == preserved.read_bytes(),
             "complete native producer source and original preserved copy: " + relative)

    reader, _ = cold.reader()
    captures = {name: capture_inventory(directory / name, reader)
                for name in ("unfold-reference", "unfold-native")}
    preflight.recheck(document("unfold-inputs-before.json"))
    return dict(schema="heptatorch.unfold2102.finite-ci.v1",
        status="PASS_UNFOLD2102_ACTUAL_DIFFERENTIAL_AND_PARENT_LAYOUT_REGRESSION",
        functions=2102, units=38, opcode=227, prefix=cold.PREFIX,
        source_sha256=cold.SOURCE_SHA, native_sha256=cold.ELF_SHA,
        parent_functions=2096, parent_source_sha256=cold.PARENT_SOURCE_SHA,
        complete_cold_artifacts_compared=120, fresh_Torch_execution=True, native_executed=True,
        actual_unfold_comparison_cases=1800, population_sha256=preflight.POPULATION_SHA,
        original_Torch_outcome_counts=reference["counts"], actual_accepted_domain_comparisons=1800,
        population_representation_refusals=0, separate_native_representation_controls=5,
        representation_controls_included_in_Torch_comparisons=False,
        representation_controls_upstream_outcomes_inferred=False,
        unfold_controls=controls, unfold_frames=12357, unfold_owner_observations=11035,
        unfold_rollback_frames=1840, complete_native_children=58,
        parent_layout_differential=layout, parent_layout_reader_inverse=parent_inverse,
        parent_repeat_controls=expected_parent_controls,
        all_present_capture_files_read_and_inventoried=True,
        complete_capture_reference_closure_verified=False, original_capture_inventory=captures,
        original44_AD_regression_executed_on2102=False, historical_AD_qualification_transferred=False,
        unfold_native_oom_recovery_executed=False, general_autograd_qualified=False,
        runtime_qualified=False, whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False,
        bound_reports={name: identity(directory / name) for name in (
            "qualification.json", "unfold-inputs-before.json", "unfold-cold-pair-before.json",
            "unfold-reference/report.json", "unfold-reference/cases.jsonl",
            "unfold-native/report.json", "unfold-native/cases.jsonl",
            "unfold-parent-expand-native/report.json", "unfold-parent-repeat-native/report.json",
            "unfold-parent-repeat-controls/report.json", "unfold-parent-integration/report.json")})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("directory", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    need(not args.output.exists(), "new final unfolded-image receipt")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    try:
        report = complete(args.directory)
    except BaseException as error:
        args.output.write_text(json.dumps(dict(status="FAIL_UNFOLD2102_FINITE_CI",
            error_type=type(error).__name__, error=str(error)), sort_keys=True, indent=2) + "\n")
        raise
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "functions", "units", "source_sha256",
         "native_sha256", "actual_unfold_comparison_cases", "fresh_Torch_execution",
         "original44_AD_regression_executed_on2102")}, sort_keys=True))


if __name__ == "__main__":
    main()
