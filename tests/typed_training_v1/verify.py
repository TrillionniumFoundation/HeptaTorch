#!/usr/bin/env python3
"""Bind complete typed SGD and backward regressions to one freshly built application."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
SOURCE_SHA = "d7b20a8b3d5e8be8a624177733eb0f260b6ea24999b7838ded006b870c910d58"
POPULATION_SHA = "57799bcfd49c57d4a5607898b81e8aebce2be5fc552328723eda90a1089fd5aa"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(path):
    path = Path(path)
    need(path.is_file() and not path.is_symlink(), "ordinary complete input: " + str(path))
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "evidence", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--wheel-reference-only", action="store_true",
                        help="Report observed wheel execution without claiming private support dependencies.")
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "use Python -I -S -B with assertions enabled")
    application, evidence = args.application.resolve(strict=True), args.evidence.resolve(strict=True)
    bound, records = {}, {}

    def load(label, path):
        path = Path(path)
        pin = identity(path)
        value = json.loads(path.read_bytes())
        need(identity(path) == pin, "stable complete report: " + label)
        bound[str(path)] = pin
        records[label] = value
        return value

    def matches(path, expected):
        need(identity(path) == {key: expected[key] for key in ("bytes", "sha256")},
             "complete retained input changed: " + str(path))
        key = str(Path(path))
        pin = {name: expected[name] for name in ("bytes", "sha256")}
        need(key not in bound or bound[key] == pin, "inconsistent repeated input identity: " + key)
        bound[key] = pin

    app = load("application", application / "report.json")
    build = load("native-build", application / "native/build.json")
    native = identity(application / "native/heptatorch")
    source = identity(application / "native/runtime.hepta")
    need(app["status"] == "PASS_TYPED_TRAINING_NATIVE_BUILD_ONLY" and app["functions"] == 2210
         and app["units"] == 40 and app["final_compile_link_processes"] == 41 and app["native"] == native
         and app["all_declared_source_inverses_passed"] and app["all_reported_inputs_rechecked_after_final_build"],
         "complete fixed typed-training coordinator build")
    need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["functions"] == 2210
         and build["units_planned"] == 40 and len(build["processes"]) == 41
         and not build["objects_reused"] and build["all_inputs_unchanged"]
         and build["native_sha256"] == native["sha256"]
         and build["source_sha256"] == source["sha256"] == SOURCE_SHA,
         "same complete freshly compiled source and native executable")
    need(len(re.findall(rb"^fn ", (application / "native/runtime.hepta").read_bytes(), re.M)) == 2210,
         "complete declared HIA function population")
    for record in (app, build):
        for path, pin in record["inputs"].items():
            matches(path, pin)
    for label, pin in app["child_reports"].items():
        matches(pin["path"], pin)

    def gate(label, status, keys):
        value = load(label, evidence / label / "report.json")
        need(value["status"] == status, "required gate passed: " + label)
        selected = value
        for key in keys:
            selected = selected[key]
        need(selected == native["sha256"], "gate used a different executable: " + label)
        return value

    sgd = gate("sgd", "PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_FUNCTIONAL_SGD", ("binary", "sha256"))
    need(sgd["complete120"] and sgd["cases_executed"] == 120 and not sgd["unexecuted_case_ids"]
         and not sgd["finite_nonempty_candidate_subset"] and sgd["actual_reference_compared"]
         and sgd["all_inputs_unchanged"] and sgd["all_selected_cases_reclaimed"],
         "complete original functional SGD population without a subset or missing case")
    need((sgd["parameter_updates"], sgd["none_gradient_steps"], sgd["exact_owner_refusals"],
          sgd["exact_mutation_footprints"], sgd["frames"]) == (480, 240, 1440, 480, 7680),
         "complete SGD update, skip, rollback, exact-write and frame denominators")
    for path, pin in sgd["producer_files"].items():
        matches(path, pin)
    for pin in sgd["dependencies"].values():
        matches(pin["path"], pin)
    package = ROOT / "tests/typed_sgd_v1"
    spec = importlib.util.spec_from_file_location("typed_training_frozen_cases", package / "cases.py")
    fixtures = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixtures)
    samples = fixtures.cases()
    ids = [sample["id"] for sample in samples]
    need(len(ids) == len(set(ids)) == 120 and fixtures.digest(samples) == POPULATION_SHA
         and sgd["selected_case_ids"] == ids and [row["id"] for row in sgd["cases"]] == ids,
         "exact unchanged ordered frozen120 inputs")
    for row in sgd["cases"]:
        need(row["status"] == "PASS_NATIVE_TYPED_FUNCTIONAL_SGD_CASE" and row["complete_reclamation"]
             and (row["parameter_updates"], row["none_gradient_steps"], row["exact_owner_refusals"],
                  row["exact_mutation_footprints"], row["frames"], row["retained_gradients"],
                  row["actual_torch_events_compared"]) == (4, 2, 12, 4, 64, 4, 12),
             "every complete case passed its original predicates")

    reference_dir = evidence / "sgd-reference"
    reference = load("sgd-reference", reference_dir / "report.json")
    matches(reference_dir / "report.json", sgd["actual_reference"]["report"])
    matches(reference_dir / "observations.jsonl.gz", sgd["actual_reference"]["observations"])
    need(reference["schema"] == "heptatorch.typed-sgd.actual-reference.v2"
         and reference["status"] == "PASS_ACTUAL_TORCH_PLAIN_SGD_REFERENCE"
         and reference["cases"] == 120 and reference["actual_torch_executed"]
         and not reference["arithmetic_model_executed"] and reference["gradient_installation"] == "identity_as_strided_backward"
         and reference["population_sha256"] == POPULATION_SHA
         and reference["torch_version"] == "2.15.0+cpu"
         and reference["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and reference["cpu_capability"] == "AVX2" and not reference["foreach"] and not reference["fused"],
         "actual fixed Torch observed the same original SGD population and gradient construction")
    for name in ("cases.py", "reference.py"):
        need(reference["source_files"][name] == identity(package / name)["sha256"],
             "unchanged actual reference producer: " + name)
    matches(reference_dir / "observations.jsonl.gz", reference["observations"])
    rows = [json.loads(line) for line in gzip.decompress((reference_dir / "observations.jsonl.gz").read_bytes()).splitlines()]
    need(len(rows) == 120, "complete actual observation stream")
    for sample, row in zip(samples, rows):
        need(row["input"] == sample and row["input_sha256"] == fixtures.digest(sample)
             and row["status"] == "OBSERVED_ACTUAL_TORCH_SGD" and row["actual_torch_executed"]
             and len(row["events"]) == 12, "complete actual input and all observed parameter events")
    before = load("sgd-installed-before", reference_dir / "installed-before.json")
    after = load("sgd-installed-after", reference_dir / "installed-after.json")
    need(before == after and before["count"] == len(before["members"]) == 12567
         and reference["exact_official_wheel_and_installed_members_verified"]
         and reference["immutable_members_before_after_equal"], "all installed official Torch members before and after")

    replay = load("sgd-owner-replay", evidence / "sgd/owner-replay.json")
    need(replay["status"] == "PASS_COMPLETE_RECORDED_OWNER_READBACK" and replay["cases"] == 120
         and replay["owner_observations"] == sgd["owner_storage"]["actual_observations"] == 9720
         and replay["all_selected_case_snapshots_read"] and replay["exact_manifest_and_block_census"]
         and replay["native_report"] == identity(evidence / "sgd/report.json"),
         "every entire Owner observation and the exact physical block/manifest census were read back")
    for name in ("cumulative_raw_bytes", "unique_owners", "unique_blocks"):
        need(replay[name] == sgd["owner_storage"][name], "complete replay denominator: " + name)
    matches(package / "owner_replay.py", replay["producer"])

    empty = gate("empty-lifecycles", "PASS_NATIVE_EMPTY_GRADIENT_LIFECYCLES_AND_ORIGINAL_REFUSALS",
                 ("binary", "sha256"))
    need(empty["leaf_cases"] == 4 and empty["chain_cases"] == 12 and len(empty["cases"]) == 16
         and empty["backwards"] == 100 and empty["original_negative_cases"] == 2
         and empty["all_eight_table_reclamation_checks_passed"]
         and empty["empty_gradient_never_substituted_with_none"] and not empty["actual_torch_comparison"],
         "all empty-gradient leaf/chain lifetimes and original nonempty-leaf refusal controls")

    branching = gate("branching", "PASS_TORCH_AND_NATIVE_BRANCHING_REGRESSION", ("binary", "sha256"))
    need(branching["complete12"] and branching["case_count"] == branching["final_reclaimed_cases"] == 12
         and branching["backward_calls"] == 84 and branching["transaction_rollbacks"] == 108
         and branching["actual_torch_executed"] and branching["torch_differential_passed"],
         "complete actual Torch shared-leaf backward regression")
    ieee = gate("ieee", "PASS_TORCH_AND_NATIVE_IEEE_REGRESSION", ("binary", "sha256"))
    need(ieee["case_count"] == 52 and ieee["backward_calls"] == 208
         and ieee["all65536_patterns_each_opcode_dtype"] and ieee["actual_torch_executed"]
         and ieee["torch_differential_passed"], "complete IEEE raw16 backward regression")
    for label, row in (("branching", branching), ("ieee", ieee)):
        need(identity(evidence / label / "reference.json")["sha256"] == row["reference"]["sha256"]
             and row["reference_process"]["exit_code"] == 0, "unchanged actual reference: " + label)
    finite = gate("finite284", "PASS_NATIVE_ORIGINAL_FINITE_SUCCESSOR_REGRESSION", ("binary", "sha256"))
    need(finite["complete284"] and finite["cases_executed"] == finite["final_reclaimed_cases"] == 284
         and finite["counts"] == {
             "leaf": dict(cases=136, original_finite=120, retained_refusals=12, explicit_nonfinite_migrations=4),
             "chain": dict(cases=148, original_finite=132, retained_refusals=12, explicit_nonfinite_migrations=4)}
         and not finite["actual_torch_executed"] and not finite["original_results_modified"],
         "all original finite inputs and separately identified nonfinite migrations")
    isolation = gate("isolation", "PASS_NATIVE_AUTOGRAD_SESSION_ISOLATION", ("binary", "sha256"))
    need(isolation["complete8"] and isolation["cases_executed"] == 8
         and isolation["neutral_no_binding_checks"] >= 48 and isolation["actual_native_executed"],
         "complete autograd-family isolation and neutral None-gradient controls")
    interleaving = gate("interleaving", "PASS_NATIVE_LAYOUT_AUTOGRAD_INTERLEAVING", ("binary", "sha256"))
    need(interleaving["case_count"] == 6 and interleaving["backward_calls"] == 42
         and interleaving["layout_successes"] == interleaving["layout_complete_rollbacks"] == 42,
         "complete live backward and layout interleaving")

    fresh44 = gate("fresh44", "PASS_NEW_NATIVE44_AGAINST_FRESH_TORCH30", ("binding", "native", "sha256"))
    need(fresh44["children"] == 44 and fresh44["supported_lifetimes"] == 26
         and fresh44["native_domain_refusal_children"] == 4 and fresh44["native_control_children"] == 14
         and fresh44["actual_torch_comparison"] and fresh44["binding"]["source"]["sha256"] == SOURCE_SHA,
         "all unchanged original native44 predicates against fresh actual Torch")
    fresh30 = load("fresh30", evidence / "fresh30/report.json")
    need(fresh30["status"] == "PASS_ACTUAL_TORCH_FROZEN30_FINITE_REFERENCE" and fresh30["cases"] == 30
         and fresh30["actual_torch_executed"] and fresh30["immutable_wheel_members_verified_before_and_after"],
         "all actual finite reference cases")
    need(fresh44["reference"]["report"] == identity(evidence / "fresh30/report.json")
         and fresh44["reference"]["observations"] == identity(evidence / "fresh30/reference/observations.jsonl"),
         "native44 used the exact retained actual Torch observations")
    adapted = load("fresh44-image16", evidence / "fresh44/image16-admission.json")
    need(adapted["status"] == "PASS_PINNED_IMAGE16_BUILD_ADMISSION"
         and adapted["native_sha256"] == native["sha256"] and adapted["source_sha256"] == SOURCE_SHA
         and adapted["selected_linker_sha256"] == build["linker_sha256"]
         and adapted["original_numerical_owner_lifetime_and_rollback_predicates_unchanged"],
         "explicit image16 tool admission retains all original native44 predicates")
    matches(ROOT / "tests/typed_training_v1/fresh44.py", adapted["wrapper"])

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
             "complete private dependency graph and actual reference imports")
        need(before_import["plan_sha256"] == after_import["plan_sha256"] == plan["sha256"]
             and before_import["prefix"] == after_import["prefix"] == before["prefix"] == after["prefix"],
             "both private import observations bind the same dependency plan and interpreter")
    need(identity(application / "native/heptatorch") == native
         and identity(application / "native/runtime.hepta") == source, "complete final source and image unchanged")
    for path, pin in bound.items():
        matches(path, pin)
    summary = dict(schema="heptatorch.typed-training.integration.v1",
                   status="PASS_TYPED_TRAINING_PRIVATE_REFERENCE" if private else "PASS_TYPED_TRAINING_OBSERVED_TORCH",
                   source=source, native=native, functions=2210, complete_sgd_cases=120,
                   parameter_updates=480, no_gradient_steps=240, complete_owner_rollbacks=1440,
                   owner_snapshots_read_back=9720, backward_regressions=dict(branching=12, ieee=52,
                       original_finite=284, family_isolation=8, layout_interleaving=6, native44=44, actual_reference30=30),
                   empty_gradient_native_lifecycles=16, empty_gradient_backward_calls=100,
                   all_required_gates_used_one_native_image=True, actual_pinned_torch_executed=True,
                   complete_private_reference_dependencies_qualified=private,
                   original_finite284_uses_frozen_expectations=True,
                   functional_sgd_step_only=True, owned_optimizer_state_qualified=False,
                   momentum_weight_decay_and_fused_variants_qualified=False,
                   all_reported_records_unchanged=True, bound_records=bound,
                   full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(summary, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps({key: summary[key] for key in ("status", "functions", "complete_sgd_cases", "native",
                      "complete_private_reference_dependencies_qualified")}, sort_keys=True))


if __name__ == "__main__":
    main()
