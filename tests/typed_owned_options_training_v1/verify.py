#!/usr/bin/env python3
"""Qualify options2317 against complete options320, successful mode0-280 and ancestors."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
SOURCE_SHA = "1d5ea872f0d76a484ebfbffaec91534f512e6d07fa2b64469ce9439237e83820"
NATIVE_SHA = "b0368b0a2f0753edacfb72efe5e6a6776f8bfcce9c8a68f2bc72b2c71d0e4dd8"
POPULATION_SHA = "aa6f04cdc268072a88c1de5f96acfe8782f208e6a0674efbe0c3e9ffce3242f0"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "ordinary complete input: " + str(path))
    digest, count = hashlib.sha256(), 0
    with path.open("rb") as stream:
        for data in iter(lambda: stream.read(1 << 20), b""):
            digest.update(data)
            count += len(data)
    return dict(bytes=count, sha256=digest.hexdigest())


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "evidence", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    application, evidence = args.application.resolve(strict=True), args.evidence.resolve(strict=True)
    need(not args.output.exists(), "fresh aggregate output")
    bound = {}

    def matches(path, pin):
        path = Path(path).absolute()
        actual = identity(path)
        expected = {key: pin[key] for key in ("bytes", "sha256")}
        need(actual == expected, "complete retained input changed: " + str(path))
        old = bound.get(str(path))
        need(old is None or old == expected, "conflicting input identity: " + str(path))
        bound[str(path)] = expected
        return actual

    def load(path):
        path = Path(path).absolute()
        pin = identity(path)
        result = json.loads(path.read_bytes())
        matches(path, pin)
        return result

    driver_admission = load(evidence / "driver-admission.json")
    need(driver_admission["status"] == "PASS_OPTIONS_DRIVER_SOURCE_ADMISSION"
         and not driver_admission["native_executed"], "new driver sources and complete derivations admitted")
    for relative, pin in driver_admission["files"].items():
        matches(ROOT / relative, pin)

    app = load(application / "report.json")
    build = load(application / "native/build.json")
    native_path = application / "native/heptatorch"
    source_path = application / "native/runtime.hepta"
    native, source = identity(native_path), identity(source_path)
    need(native["sha256"] == NATIVE_SHA and source["sha256"] == SOURCE_SHA,
         "exact original options2317 source and executable")
    need(app["status"] == "PASS_TYPED_OWNED_OPTIONS_TRAINING_NATIVE_BUILD_ONLY"
         and app["functions"] == 2317 and app["units"] == 42
         and app["final_compile_link_processes"] == 43 and app["native"] == native
         and app["all_declared_source_inverses_passed"]
         and app["all_reported_inputs_rechecked_after_final_build"],
         "complete cold options coordinator build")
    need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == 2317
         and build["units_planned"] == 42 and len(build["processes"]) == 43
         and not build["objects_reused"] and build["all_inputs_unchanged"]
         and build["source_sha256"] == SOURCE_SHA and build["native_sha256"] == NATIVE_SHA,
         "all 42 application units freshly compiled into the exact image")
    need(len(re.findall(rb"^fn ", source_path.read_bytes(), re.M)) == 2317,
         "complete declared native function census")
    for record in (app, build):
        for path, pin in record["inputs"].items():
            matches(path, pin)
    for pin in app["child_reports"].values():
        matches(pin["path"], pin)
    for pin in app["sources"].values():
        matches(pin["path"], pin)

    options = ROOT / "tests/typed_owned_sgd_options_v1"
    runner = module("qualified_options_original_runner", options / "run.py")
    fixtures = module("qualified_options_original_cases", options / "cases.py")
    reference_dir = evidence / "options-reference320"
    samples, reference_binding = runner.read_reference(reference_dir, fixtures)
    ids = [sample["id"] for sample in samples]
    need(len(ids) == len(set(ids)) == 320 and fixtures.digest(samples) == POPULATION_SHA,
         "complete original frozen320 population")
    actual = list(runner.observation_rows(reference_dir))
    success_ids = [row["input"]["id"] for row in actual
                   if all(step["status"] == "succeeded" and step["error"] is None for step in row["steps"])]
    exception_ids = [name for name in ids if name not in set(success_ids)]
    need(len(success_ids) == 280 and len(exception_ids) == 40,
         "independently observed complete successful and exception trajectory partition")
    actual_parameter_updates = {
        row["input"]["id"]: sum(sum(step["parameter_version_deltas"].values()) for step in row["steps"])
        for row in actual
    }
    need(set(actual_parameter_updates) == set(ids)
         and all(type(value) is int and value >= 0 for value in actual_parameter_updates.values()),
         "complete fresh actual parameter Version increments for every trajectory")
    reference = load(reference_dir / "report.json")
    collection = load(reference_dir / "collection.json")
    need(collection["status"] == "PASS_SUPERVISED_ACTUAL_REFERENCE"
         and collection["actual_torch_completion_verified"] and collection["cases"] == 320
         and collection["population_sha256"] == POPULATION_SHA,
         "actual reference child completed without an analytic fallback")
    for key, filename in (("reference_report", "report.json"),
                          ("child_process", "capture-process.json"),
                          ("observations", "observations.jsonl.gz")):
        matches(reference_dir / filename, collection[key])
    for path, pin in collection["source_pins"].items():
        matches(path, pin)
    need(reference["actual_exceptions"] == 164 and reference["actual_step_calls"] == 2560
         and reference["witness_comparisons"] == 10200
         and reference["witness_comparison_failures"] == 0
         and reference["partial_multiply_only_steps"] == 80,
         "all fixed actual step outcomes and staged arithmetic observations")

    mode1_dir, mode0_dir = evidence / "options-native320", evidence / "options-mode0-native280"
    mode1, mode0 = load(mode1_dir / "report.json"), load(mode0_dir / "report.json")
    need(mode1["schema"] == "heptatorch.typed-owned-sgd-options.native.v1"
         and mode1["status"] == "PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_SGD_OPTIONS"
         and mode1["complete320"] and mode1["cases_executed"] == 320
         and mode1["selected_case_ids"] == ids and not mode1["unexecuted_case_ids"],
         "complete original320 native mode-one execution")
    need(mode0["schema"] == "heptatorch.typed-owned-sgd-options.native-mode0.v1"
         and mode0["status"] == "PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_SGD_OPTIONS_MODE0"
         and mode0["native_step_mode"] == 0 and mode0["complete_successful_population280"]
         and not mode0["complete320"] and mode0["cases_executed"] == 280
         and mode0["selected_case_ids"] == success_ids
         and mode0["exception_case_ids"] == mode0["unexecuted_case_ids"] == exception_ids
         and not mode0["exception_trajectories_qualified_by_this_run"],
         "all280 successful original trajectories in atomic mode; all40 exceptions disclosed")
    mode0_module = module("qualified_options_mode0_runner", options / "run_mode0.py")
    _, mode0_proof = mode0_module.derive()
    need(driver_admission["derived"]["run_mode0.py"] == mode0_proof
         and mode0["mode0_derivation"] == mode0_proof and mode0_proof["complete_original_inverse"]
         and mode0_proof["original_numerical_metadata_state_lifetime_owner_predicates_preserved"],
         "complete mode-zero reader inverse preserves every original numerical predicate")
    expected_totals = (
        (mode1, ids, dict(parameter_updates=sum(actual_parameter_updates[name] for name in ids), none_gradient_steps=960, caught_exceptions=164,
                         legacy_mode0_atomic_refusals=164, exact_owner_refusals=7204,
                         actual_torch_events_compared=6080, actual_step_effects_compared=2560,
                         reference_mismatches=0)),
        (mode0, success_ids, dict(parameter_updates=sum(actual_parameter_updates[name] for name in success_ids), none_gradient_steps=840, caught_exceptions=0,
                                legacy_mode0_atomic_refusals=0, exact_owner_refusals=6160,
                                actual_torch_events_compared=5320, actual_step_effects_compared=2240,
                                reference_mismatches=0)),
    )
    for record, wanted_ids, totals in expected_totals:
        need(record["binary"]["sha256"] == NATIVE_SHA and record["binary"]["bytes"] == native["bytes"]
             and record["actual_reference"] == reference_binding
             and record["all_selected_cases_executed"] and record["all_inputs_unchanged"]
             and record["actual_reference_compared"] and record["all_selected_cases_reclaimed"]
             and not record["mode0_exception_side_effect_equivalence_claimed"],
             "same actual reference, complete lifetimes and exact native image in both modes")
        need([row["id"] for row in record["cases"]] == wanted_ids,
             "complete ordered case records")
        for name, expected in totals.items():
            need(record[name] == sum(row[name] for row in record["cases"]) == expected,
                 "fixed complete options denominator: " + name)
        need(record["frames"] == sum(row["frames"] for row in record["cases"]) > 0,
             "all actual native frames accounted")
        need(all(row["complete_reclamation"] and row["all_eight_tables_accounted"]
                 and row["reference_mismatches"] == 0 and row["owner_observations"] > 0
                 and row["actual_torch_events_compared"] == 19 and row["actual_step_effects_compared"] == 8
                 and row["parameter_updates"] == actual_parameter_updates[row["id"]]
                 for row in record["cases"]), "every original complete trajectory passed")
        for path, pin in record["producer_files"].items():
            matches(path, pin)
        for pin in record["dependencies"].values():
            matches(pin["path"], pin)

    replay0_module = module("qualified_options_mode0_replay", options / "owner_replay_mode0.py")
    _, replay0_proof = replay0_module.derive()
    need(driver_admission["derived"]["owner_replay_mode0.py"] == replay0_proof,
         "same complete mode-zero physical reader derivation")
    replay_results = []
    for directory, record, filename, producer, schema, count in (
        (mode1_dir, mode1, "options-owner-replay320.json", "owner_replay.py",
         "heptatorch.typed-owned-sgd-options.owner-replay.v1", 320),
        (mode0_dir, mode0, "options-mode0-owner-replay280.json", "owner_replay_mode0.py",
         "heptatorch.typed-owned-sgd-options.mode0.owner-replay.v1", 280),
    ):
        replay = load(evidence / filename)
        need(replay["schema"] == schema and replay["status"] == "PASS_COMPLETE_RECORDED_OWNER_READBACK"
             and replay["cases"] == count and replay["all_selected_case_snapshots_read"]
             and replay["exact_manifest_and_block_census"]
             and replay["native_report"] == identity(directory / "report.json")
             and replay["negative_control"]["corruption_refused"]
             and replay["negative_control"]["original_untouched"],
             "complete original physical replay and private corruption refusal")
        for name in ("cumulative_raw_bytes", "unique_owners", "unique_blocks"):
            need(replay[name] == record["owner_storage"][name], "whole replay denominator: " + name)
        need(replay["owner_observations"] == record["owner_storage"]["actual_observations"]
             == sum(row["owner_observations"] for row in record["cases"]),
             "every actual Owner observation read completely")
        matches(options / producer, replay["producer"])
        matches(ROOT / "tests/rankn_views/owner_cas.py", replay["cas_reader"])
        if count == 280:
            need(replay["mode0_reader_derivation"] == replay0_proof
                 and replay0_proof["complete_original_inverse"]
                 and replay0_proof["every_original_physical_and_negative_control_predicate_preserved"],
                 "unchanged complete physical replay predicates")
        replay_results.append(replay)

    ancestors = load(evidence / "ancestors/report.json")
    need(ancestors["status"] == "PASS_OPTIONS2317_CAPTURED96_AND_VIEW12"
         and ancestors["complete_captured96"] and ancestors["complete_view12"]
         and ancestors["all_inputs_unchanged"] and ancestors["actual_torch_executed"]
         and ancestors["actual_native_executed"] and not ancestors["original_predicates_modified"]
         and ancestors["binary"]["sha256"] == NATIVE_SHA
         and ancestors["source"]["sha256"] == SOURCE_SHA
         and ancestors["original_declared_populations"] == [96, 12],
         "complete original captured96 and genuine momentum-view12 on this exact image")
    for key in ("captured96", "captured_replay", "captured_reference",
                "captured_reference_process", "view12"):
        matches(ancestors[key]["path"], ancestors[key])
    for path, pin in ancestors["producer_files"].items():
        matches(path, pin)
    for pin in ancestors["child_processes"].values():
        child = load(pin["path"])
        matches(pin["path"], pin)
        need(child["started"] and child["exit_code"] == 0 and not child["timed_out"],
             "complete original ancestor child process")
        for key in ("producer", "stdout", "stderr"):
            matches(child[key]["path"], child[key])

    before, after = load(evidence / "oracle-before.json"), load(evidence / "oracle-after.json")
    need(before["status"] == after["status"] == "PASS_PINNED_TORCH_ORACLE_IDENTITY"
         and before["installed"] == after["installed"] and before["wheel"] == after["wheel"],
         "complete official installed wheel members unchanged")
    before_import = load(evidence / "reference-import-before.json")
    after_import = load(evidence / "reference-import-after.json")
    plan = identity(evidence / "complete-reference-dependencies.json")
    need(before_import["status"] == after_import["status"] ==
         "PASS_COMPLETE_REFERENCE_DEPENDENCIES_AND_ACTUAL_IMPORT"
         and before_import["reference_import_executed"] and after_import["reference_import_executed"]
         and before_import["plan_sha256"] == after_import["plan_sha256"] == plan["sha256"]
         and before_import["prefix"] == after_import["prefix"] == before["prefix"] == after["prefix"]
         and before_import["installed"] == after_import["installed"]
         and before_import["actual_module_origins"] == after_import["actual_module_origins"],
         "complete fixed private dependencies and actual imports before and after every gate")

    # Bind every stored raw case, Owner block and process stream without sampling.
    # The preceding full replay reconstructs all logical Owner observations;
    # this final stored-file census also detects changed or missing artifacts.
    tree_census = {}
    for directory in (mode1_dir, mode0_dir, evidence / "ancestors", reference_dir):
        files = sorted(path for path in directory.rglob("*") if path.is_file())
        need(files and not any(path.is_symlink() for path in files), "complete ordinary evidence tree")
        tree_census[str(directory)] = sorted(str(path.relative_to(directory)) for path in files)
        for path in files:
            matches(path, identity(path))
    for path in (native_path, source_path, Path(__file__).resolve()):
        matches(path, identity(path))
    for path, pin in list(bound.items()):
        matches(path, pin)
    for directory, names in tree_census.items():
        need(sorted(str(path.relative_to(directory)) for path in Path(directory).rglob("*") if path.is_file()) == names,
             "complete stored evidence file census unchanged")

    summary = dict(
        schema="heptatorch.typed-owned-options-training.integration.v1",
        status="PASS_OPTIONS2317_PRIVATE_REFERENCE_AND_NATIVE_GATES",
        source=source, native=native, functions=2317, fresh_units=42,
        complete_actual_reference320=True, complete_mode1_native320=True,
        complete_successful_mode0_native280=True, mode0_exception_trajectories_separate=40,
        actual_mode1_caught_exceptions=164, original_captured96=True, original_momentum_view12=True,
        all_required_gates_used_one_native_image=True,
        complete_private_reference_dependencies_qualified=True,
        complete_owner_observations_replayed=sum(row["owner_observations"] for row in replay_results),
        complete_stored_evidence_census=tree_census,
        all_reported_records_unchanged=True, bound_records=bound,
        public_pytorch_declaration_closure_claimed=False,
        original35_qualification_claimed=False, repository_default_promoted=False,
        full_pytorch_rewrite_complete=False,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(summary, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: summary[key] for key in ("status", "functions",
        "complete_mode1_native320", "complete_successful_mode0_native280", "native")}, sort_keys=True))


if __name__ == "__main__":
    main()
