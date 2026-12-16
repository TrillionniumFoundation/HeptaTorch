#!/usr/bin/env python3
"""Join the complete326 gate and its required fixed3 lifecycle companions."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def need(value, message):
    if not value:
        raise ValueError("original326 complete result join: " + message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated final custody check")
    spec = importlib.util.spec_from_file_location("entry326_final_admission", HERE / "admission.py")
    current = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(current)
    inputs = current.Inputs()
    inputs.bind(Path(__file__).resolve())
    root = args.root.resolve(strict=True)
    evidence = root / "evidence"

    def document(path):
        return json.loads(inputs.bind(path))

    source = document(evidence / "source-admission.json")
    need(source["status"] == "PASS_EXACT_ORIGINAL326_DRIVER_SOURCES", "all exact workflow source pins")
    for relative, pin in source["files"].items():
        inputs.bind(ROOT / relative, pin["sha256"], pin["bytes"])
    current_source = document(evidence / "current-source-admission.json")
    source_reader = current.module(ROOT / "tests/canonical_leaf2483_original95_v1/sources.py", inputs)
    need(current_source == source_reader.check()
         and current_source["status"] == "PASS_COMPLETE_CANONICAL2483_ORIGINAL95_RECEIVING_SOURCES_ONLY",
         "complete original and current whole-source inverses and workflow pins independently repeated")
    for relative, pin in current_source["files"].items():
        inputs.bind(ROOT / relative, pin["sha256"], pin["bytes"])
    controls = document(evidence / "source-controls/report.json")
    need(controls["status"] == "PASS_COMPLETE_ORIGINAL326_OBSERVER_SOURCE_AND_INTERFACE_CONTROLS_ONLY"
         and controls["controls_executed"] == len(controls["controls"]) == 52
         and controls["negative_controls"] == 33 and controls["all_inputs_unchanged"] is True
         and all(row["passed"] for row in controls["controls"]), "every declared real interface and inverse control")
    alias_controls = document(evidence / "alias-source-controls.json")
    need(alias_controls["status"] == "PASS_EXACT_ALIAS_ENTRY_SOURCE_CONTROLS_ONLY"
         and alias_controls["controls"] == 31 and alias_controls["negative_controls"] == 21,
         "all original alias dispatcher controls")
    typed_controls = document(evidence / "typed-source-controls.json")
    need(typed_controls["status"] == "PASS_OPTIONS2317_TYPED_DETACH_SOURCE_AND_REFERENCE_CONTROLS_ONLY"
         and typed_controls["controls_executed"] == 44 and typed_controls["negative_controls"] == 34,
         "complete original typed predicates and actual legacy input controls")
    current_controls = document(evidence / "current-source-controls/report.json")
    need(current_controls["status"] == "PASS_COMPLETE_ORIGINAL326_OBSERVER_SOURCE_AND_INTERFACE_CONTROLS_ONLY"
         and current_controls["controls_executed"] == len(current_controls["controls"]) == 58
         and current_controls["negative_controls"] == 39
         and all(row["passed"] for row in current_controls["controls"])
         and current_controls["all_inputs_unchanged"] is True,
         "all52 original controls plus six current-profile refusals")
    current_typed = document(evidence / "current-typed-source-controls.json")
    need(current_typed["status"] == "PASS_CANONICAL2483_TYPED_DETACH_SOURCE_AND_REFERENCE_CONTROLS_ONLY"
         and current_typed["controls_executed"] == len(current_typed["controls"]) == 44
         and current_typed["negative_controls"] == 34
         and all(row["passed"] for row in current_typed["controls"])
         and current_typed["all_inputs_unchanged"] is True,
         "every original typed source/reference control also executes for the current receiving profile")
    before = document(evidence / "cold-build-before.json")
    after = document(evidence / "cold-build-after.json")
    need(before == after and before["source_sha256"] == current.SOURCE
         and before["native_sha256"] == current.IMAGE and before["functions"] == 2483
         and before["units"] == 44 and before["compiler_linker_processes"] == 90
         and before["all_inputs_unchanged"] is True and before["objects_reused"] is False,
         "same complete source and all cold build artifacts before and after execution")
    need(document(evidence / "private-dependencies-before.json")
         == document(evidence / "private-dependencies-after.json"),
         "all selected private interpreter dependencies unchanged")
    installation = document(evidence / "legacy-installed-preparation.json")
    need(installation["schema"] == "heptatorch.pinned-reference.shared-installed-preparation.v1"
         and installation["official_wheel_sha256"] == "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
         and installation["installed_members"] == 12567 and installation["installed_bytes"] == 751277549
         and installation["Torch_executed"] is installation["native_executed"] is False,
         "original shared raw installed snapshot prepared from the complete selected wheel")
    preparation = document(root / "prepared/preparation.json")
    need(preparation["status"] == "PASS_COMPLETE_ORIGINAL326_SOURCE_AND_REFERENCE_PREPARATION_ONLY"
         and preparation["original_requests"] == 326
         and preparation["complete_original_package_members"] == 580
         and preparation["complete_original_producer_inputs"] == 242,
         "every original archive member and original producer input")
    references = document(evidence / "shared-references/collection.json")
    need(references["status"] == "PASS_COMPLETE_ORIGINAL_ENTRY_SHARED_REFERENCES"
         and references["earlier_shared_cases"] == 5831 and references["original_view_cases"] == 188
         and references["additional_sqrt_cases"] == 2 and references["additional_semantic_cases"] == 16
         and references["all_inputs_unchanged"] is references["fresh_Torch_observations"] is True,
         "complete fresh original shared populations and strict additional references")
    alias_reference = document(evidence / "alias-reference/report.json")
    need(alias_reference["status"] == "PASS_COMPLETE_PRIVATE_FIXED3_COLLECTION"
         and alias_reference["complete_private_custody"] is alias_reference["fresh_torch_execution"] is True,
         "fresh fixed3 reference with the complete private installation")
    actual = document(evidence / "entry326/report.json")
    need(actual["status"] == "PASS_CANONICAL2483_COMPLETE_ORIGINAL326_AND_PHYSICAL_REPLAY"
         and actual["source_sha256"] == current.SOURCE and actual["native_sha256"] == current.IMAGE
         and actual["counts"]["requests"] == 326 and actual["counts"]["refusals"] == 199
         and actual["counts"]["successes"] == 127 and actual["counts"]["detaches"] == 3
         and actual["counts"]["data_aliases"] == 3 and actual["actual_entry_native_children"] == 2
         and actual["actual_view_companion_children"] == 3 and actual["replay_native_children"] == 0
         and actual["complete_physical_replay"] is actual["all_inputs_unchanged"] is True
         and actual["original_request_recipes_unchanged"] is actual["complete_old_reference_provenance_retained"] is True
         and actual["separate_complete_alias3_lifetimes_required"] is True
         and actual["failures"] == [], "entire original326 numerical and physical replay gate")
    need(actual["complete_current_build"]["complete_current_admission"] == before,
         "actual326 selected exactly the separately reconstructed cold image")
    independently_bound = current.bind_current(root / "application/cold-a", inputs,
                                               evidence / "entry326/admission")
    need(independently_bound["complete_current_admission"] == before
         and independently_bound == actual["complete_current_build"],
         "independent whole original artifact predicates and current two-cold ancestry on the exact selected image")
    for kind, denominator in (("f64", 87), ("half", 239)):
        row = actual["entries"][kind]
        need(row["counts"]["requests"] == denominator and row["actual"]["status"] == "PASS"
             and row["complete_original_predicates_replayed"] is row["all_inputs_unchanged"] is True
             and row["physical"]["actual_native_children"] == 0
             and row["physical"]["all_blob_bytes_consumed"] is True
             and row["corruption_control"]["type"] in ("ValueError", "AssertionError"),
             "complete entry, all physical blobs and real corrupt-copy refusal")
        directory = evidence / "entry326" / ("entry-" + kind)
        paths = {p.relative_to(directory).as_posix() for p in directory.rglob("*") if p.is_file()}
        need(paths == set(row["actual_evidence_inventory"]), "complete unchanged actual native evidence census")
        for relative, pin in row["actual_evidence_inventory"].items():
            inputs.bind(directory / relative, pin["sha256"], pin["bytes"], pin["mode"])
    alias = document(evidence / "alias-lifetimes/report.json")
    need(alias["status"] == "PASS_CURRENT_ORIGINAL_ALIAS_SLOTS_AND_FIXED3_LIFETIMES"
         and alias["source_sha256"] == current.SOURCE and alias["native_sha256"] == current.IMAGE
         and alias["counts"]["actual_native_children"] == 5
         and alias["counts"]["original_alias_requests"] == alias["counts"]["lifecycle_cases"] == 3
         and alias["complete_physical_replay"] is alias["all_inputs_unchanged"] is True
         and alias["replay_native_children"] == 0
         and alias["corruption_control"]["original_records_unchanged"] is True,
         "all original alias slots and all fixed3 lifetimes execute and fully replay on the same image")
    for value in (controls, current_controls, current_typed, preparation, references, actual):
        for path, pin in value["inputs"].items():
            inputs.bind(path, pin["sha256"], pin["bytes"], pin.get("mode"))
    for path, pin in before["complete_artifacts"].items():
        inputs.bind(path, pin["sha256"], pin["bytes"], pin.get("mode"))
    for value in (actual, alias):
        need(value["original35_qualified"] is value["full_pytorch_rewrite_complete"] is False,
             "finite actual populations grant no Original35 or full rewrite status")
    need(actual["original47_48_complete"] is False and alias["original_entire47_48_entrances_executed"] is False,
         "complete entry326 is distinct from all95 original child groups")
    inputs.recheck()
    need("torch" not in sys.modules, "final reader imports no reference runtime")
    result = dict(schema="heptatorch.canonical2483.original326-qualified.v1",
        status="PASS_CANONICAL2483_COMPLETE_ORIGINAL326_WITH_ALL_REQUIRED_LIFETIMES",
        source_sha256=current.SOURCE, native_sha256=current.IMAGE,
        original_requests=326, original_refusals=199, explicit_successors=127,
        original_typed_detach_successors=3, original_data_alias_successors=3,
        original_entry_children=2, required_original_view_companion_children=3,
        separate_fixed3_lifecycle_and_slot_children=5, actual_native_children=10,
        complete_physical_replay=True, replay_native_children=0,
        complete_original_source_reference_and_numeric_predicates=True,
        all_inputs_unchanged=True, all_cold_artifacts_unchanged=True,
        complete_original47_48_children=95, executed_original47_48_children=2,
        original47_48_complete=False, original35_qualified=False,
        full_pytorch_rewrite_complete=False, inputs=inputs.rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in ("status", "original_requests", "original_refusals",
        "explicit_successors", "actual_native_children", "complete_physical_replay")}), flush=True)


if __name__ == "__main__":
    main()
