"""Append complete logical populations without replacing any receiving training or nested gate."""
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "tests/rankn_logical_reduce230_v1/collect_reference.py": "2fc0deff46fd3fa9d1941c15b11f9d24cd60f50bd5de0dbf56a476833cb5ebb7",
    "tests/rankn_logical_reduce230_v1/reference.py": "328baeab4a150156bd4371d2f8358f83e2813ce3f3631f98b1df522cd5b7ff1b",
    "tests/rankn_logical_reduce230_v1/cases.py": "544cde4d3fd75256b07ecf1f6569cc133b8054ede679ca7048999719856feb92",
    "tests/rankn_logical_axes231_v1/collect_reference.py": "476180483cf4d623de76de681465d2ecf275d698cee8a4cc5a2cbc3db1cb5b52",
    "tests/rankn_logical_axes231_v1/reference.py": "2b441fce1225c6a1be0eb2ad2c5f442ea52683102c73b844b6a687ea43e960b2",
    "tests/rankn_logical_axes231_v1/cases.py": "3bfb12ec4765e1d1789110484be35ba8b7d6cbed886845cb96809c00de4bc69c"
}
REQUIRED = {
    "reference-logical230", "native-logical230", "replay-logical230",
    "reference-axes231", "native-axes231", "replay-axes231",
    "complete-logical230-options320", "complete-axes231-logical230-options320",
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def execute(stage, inputs, application, prefix, wheel, binary, baseline, references, native, output):
    need(__debug__ and len(REQUIRED) == 8, "every complete logical stage is required")
    for relative, digest in PINS.items():
        inputs.read(ROOT / relative, dict(sha256=digest))
    for name in ("logical.py", "adapters.py", "binding.py", "source-edits.json"):
        inputs.read(HERE / name)
    spec = importlib.util.spec_from_file_location("nested_logical_whole_population_proofs", HERE / "adapters.py")
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    _, derivation = adapter.derive()
    for row in derivation["files"].values():
        inputs.read(row["path"], row["original"])
    for path, fact in derivation["unchanged_support_sources"].items():
        inputs.read(path, fact)
    completed, native_rows, replay_rows, reference_rows = set(), {}, {}, {}
    expected_image = baseline["artifacts"]["heptatorch"]
    need(binary == application / "native/heptatorch"
         and expected_image["sha256"] == baseline["native_sha256"]
         and baseline["functions"] == 2371, "one complete native2371 image")

    def selected(label, *args, **kwargs):
        need(label in REQUIRED and label not in completed, "exact complete logical stage census")
        result = stage(label, *args, **kwargs)
        completed.add(label)
        return result

    for family, label, package, count, gradients in (
        (230, "logical230", "rankn_logical_reduce230_v1", 489, 30),
        (231, "axes231", "rankn_logical_axes231_v1", 285, 530),
    ):
        ref = references / label
        reference = selected("reference-" + label, "tests/" + package + "/collect_reference.py",
            ["--python", prefix / "bin/python3.12", "--wheel", wheel, "--output", ref],
            ref / "report.json", "PASS_PINNED_TORCH_REFERENCE",
            {"cases": count, "grad_input_cases": 5, "grad_input_reduction_calls": gradients,
             "torch_version": "2.15.0+cpu", "torch_git": "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
             "complete_installed_members_unchanged": True, "installed_members": 12567,
             "native_executed": False})
        bound = adapter.native230() if family == 230 else adapter.native231()
        rows, reference_binding = bound.bind_reference(ref)
        need(len(rows) == count and reference_binding["grad_input_cases"] == 5,
             "full original actual-reference byte/process/source validation")
        reference_rows[family] = reference
        target = native / label
        fields = dict(cases_planned=count, cases_completed=count, grad_input_cases=5,
                      grad_input_reduction_calls=gradients, native_executed=True,
                      finite_gate_passed=True, actual_torch_in_native_process=False)
        if family == 230:
            fields.update(reduction_calls=1467, lifetimes=6)
        else:
            fields.update(reduction_calls=12030, normalized_axis_refusals=105,
                          alias_lifetimes=6, alias_reduction_calls=30)
        result = selected("native-" + label, "tests/nested_unary_qualification_v1/adapters.py",
            ["--family", family, "--mode", "native", "--build", application,
             "--reference", ref, "--output", target],
            target / "report.json", "PASS_FINITE_NATIVE_DIFFERENTIAL", fields,
            image_path="native.sha256")
        need(result["native"] == expected_image and result["source_sha256"] == baseline["source_sha256"],
             "complete logical source and executable identity equals every receiving gate")
        native_rows[family] = result
        replay = output / ("logical-readback-" + str(family))
        fields = dict(cases=count, grad_input_cases=5, grad_input_reduction_results=gradients,
                      native_executed_in_replay=False,
                      **{"native.sha256": baseline["native_sha256"],
                         "source_sha256": baseline["source_sha256"]})
        if family == 230:
            fields.update(reduction_results=1467, structural_numerical_cases=21)
        else:
            fields.update(reduction_results=12030, structural_numerical_cases=285,
                          normalized_axis_refusals=105, alias_lifetimes=6, alias_reduction_results=30)
        replay_result = selected("replay-" + label, "tests/nested_unary_qualification_v1/adapters.py",
            ["--family", family, "--mode", "replay", "--build", application,
             "--reference", ref, "--native", target, "--output", replay],
            replay / "report.json", "PASS_RETAINED_FINITE_EVIDENCE", fields)
        need(replay_result["native"] == expected_image
             and replay_result["native_report_sha256"] == inputs.records[str((target / "report.json").resolve())]["sha256"],
             "entire retained logical transport and Owner population on this one image")
        replay_rows[family] = replay_result

    # Reuse the already completed full fresh options320 run on this same
    # receiving image. The original final gate revalidates every reference,
    # result, producer and complete Owner readback predicate independently.
    final230 = output / "logical230-options320.json"
    logical_result = selected("complete-logical230-options320", "tests/nested_unary_qualification_v1/adapters.py",
        ["--family", 230, "--mode", "final", "--build", application,
         "--reference", references / "logical230", "--native", native / "logical230",
         "--replay", output / "logical-readback-230",
         "--options-reference", references / "options320", "--options-native", native / "options320",
         "--options-replay", output / "training-owner-readback/options320.json", "--output", final230],
        final230, "PASS_LOGICAL230_AND_UNCHANGED_OPTIONS320",
        {"functions": 2371, "logical_cases": 489, "grad_input_cases": 5,
         "logical_native_reduction_results": 1497, "original_options_cases": 320,
         "original_options_mismatches": 0, "complete_original_options_owner_replay": True,
         "inherited_gate_predicates_changed": False, "old_image_results_transferred": False,
         "native.sha256": baseline["native_sha256"], "source_sha256": baseline["source_sha256"]})
    final231 = output / "axes231-logical230-options320.json"
    axes_result = selected("complete-axes231-logical230-options320", "tests/nested_unary_qualification_v1/adapters.py",
        ["--family", 231, "--mode", "final", "--build", application,
         "--reference", references / "axes231", "--native", native / "axes231",
         "--replay", output / "logical-readback-231", "--legacy-gate", final230, "--output", final231],
        final231, "PASS_FINITE231_COMPLETE230_AND_ORIGINAL_OPTIONS320",
        {"functions": 2371, "axis_cases": 285, "axis_grad_input_cases": 5,
         "axis_reduction_results": 12030, "axis_grad_reduction_results": 530,
         "axis_alias_results": 30, "normalized_axis_refusals": 105,
         "complete_logical230_cases": 489, "complete_logical230_reduction_results": 1497,
         "original_options_cases": 320, "original_options_mismatches": 0,
         "complete_original_options_owner_replay": True,
         "inherited_numerical_ownership_refusal_populations_changed": False,
         "old_image_evidence_transferred": False,
         "native.sha256": baseline["native_sha256"], "source_sha256": baseline["source_sha256"]})
    need(completed == REQUIRED and derivation == adapter.derive()[1],
         "every original logical stage and complete source inverse retained")
    need(logical_result["native"] == axes_result["native"] == expected_image,
         "one complete binary across both exact inherited final gates")
    return dict(required=sorted(completed), complete_producer_derivation=derivation,
        functions=2371, native=expected_image, source_sha256=baseline["source_sha256"],
        detached_logical_cases=489, logical_grad_input_cases=5, logical_reduction_results=1497,
        axis_cases=285, axis_grad_input_cases=5, axis_reduction_results=12030,
        axis_grad_reduction_results=530, axis_alias_results=30, normalized_axis_refusals=105,
        native_logical_input_cases=784, fresh_logical_input_cases=784,
        fresh_logical_reference_cases=889, fresh_axis_refusal_cases=105,
        original_options_cases=320, original_options_mismatches=0,
        original_options_owner_observations=logical_result["original_options_owner_observations"],
        both_complete_original_final_gates_passed=True,
        every_original_numeric_owner_graph_lifetime_refusal_population_preserved=True,
        original_options320_reused_only_from_this_same_fresh_image=True,
        old_image_qualification_transferred=False, full_pytorch_rewrite_complete=False)
