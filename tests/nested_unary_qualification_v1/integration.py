"""Add complete nested graph88 and genuine nested-gradient SGD88 to the unchanged parent gates."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REQUIRED = {
    "prepare-nested88", "reference-nested88", "native-nested88",
    "reference-nested-training88", "native-nested-training88",
}
NESTED_REFERENCE_SHA = "7c1fdb4f5fbbc3cade09a2715eead0152fa9654718a1c7fc5d987c92c0ed520a"


def need(ok, message):
    if not ok:
        raise ValueError(message)


def execute(stage, inputs, application, prefix, manifest, wheel, binary, baseline, references, native, output):
    assert __debug__ and len(REQUIRED) == 5
    need(baseline["functions"] == 2371, "exact complete nested dual training profile")
    for name in ("integration.py", "prepare.py", "coexistence_scope.py", "source-lock.json",
                 "build_bridge.py", "nested_gate.py", "gate_derivation.py", "nested_training.py",
                 "nested_reference.py", "nested_coupled.py", "inherit.py", "binding.py"):
        inputs.read(HERE / name)
    inputs.read(HERE / "nested_reference.py", dict(sha256=NESTED_REFERENCE_SHA))
    complete = set()

    def selected(label, *args, **kwargs):
        need(label in REQUIRED and label not in complete, "complete additional nested stage census")
        result = stage(label, *args, **kwargs)
        complete.add(label)
        return result

    prepared = output / "nested-preparation"
    fresh_graph = references / "nested88"
    preparation = selected("prepare-nested88", "tests/nested_unary_qualification_v1/prepare.py",
        ["--application", application, "--prefix", prefix, "--manifest", manifest,
         "--reference-output", fresh_graph, "--output", prepared],
        prepared / "report.json", "PASS_NESTED_DUAL2371_GATE_PREPARATION_ONLY",
        {"functions": 2371, "source_preparation_only": True, "native_executed": False,
         "actual_Torch_executed": False, "original_gate_files": 29, "source_adapter_count": 7,
         "complete_original_source_inverses": True, "original_qualification_transferred": False})
    need(preparation["source_sha256"] == baseline["source_sha256"]
         and preparation["native_sha256"] == baseline["native_sha256"]
         and Path(preparation["gate"]) == prepared / "gate"
         and Path(preparation["reference_driver"]) == prepared / "reference-driver.py",
         "complete source preparation belongs to this exact same cold image")
    for name, wanted in preparation["files"].items():
        inputs.read(Path(name), wanted)
    actual_graph = selected("reference-nested88", preparation["reference_driver"], [],
        fresh_graph / "report.json", "PASS_ACTUAL_PRIVATE_TORCH88_WITH_FULL_CUSTODY",
        {"cases": 88, "supported": 80, "native_domain_refusals": 8, "backwards": 500,
         "complete_private_reference_custody": True, "native_executed": False})
    mixed = selected("native-nested88", "tests/nested_unary_qualification_v1/nested_gate.py",
        ["--gate", prepared / "gate", "--application", application, "--reference", fresh_graph,
         "--original-package", ROOT / "tests/typed_view_vjp_common_v1",
         "--supervisor", ROOT / "tests/current_runtime_process.py", "--output", native / "nested88"],
        native / "nested88/report.json", "PASS_NESTED_DUAL2371_MIXED88_AND_COMPLETE_REPLAY",
        {"original_reference_cases": 88, "actual_supported_cases": 80, "domain_refusals": 8,
         "native_executed": True, "complete88": True, "complete_raw_replay": True,
         "frames": 5968, "owner_observations": 19852, "ordered_events": 25820, "fields": 117232,
         "actual_counts.backwards": 500, "actual_counts.late_rollbacks": 500,
         "actual_counts.views_created": 352, "actual_counts.chain_holds_reclaimed": 352,
         "actual_counts.create_refusals": 304, "actual_counts.format_refusals": 264,
         "actual_counts.snapshots": 6896,
         "new_coexistence_successes": 352, "new_coexistence_late_rollbacks": 352,
         "actual_counts.coexistence_views_created": 176,
         "actual_counts.coexistence_views_reclaimed": 176,
         "actual_counts.coexistence_empty_grad_queries": 176,
         "original352_family_refusal_qualification_transferred": False},
        image_path="native_sha256")

    fresh_training = references / "nested-training88"
    selected("reference-nested-training88", "tests/typed_owned_sgd_options_v1/collect.py",
        ["--torch-python", prefix / "bin/python3.12", "--wheel", wheel,
         "--producer", HERE / "nested_reference.py", "--producer-sha256", NESTED_REFERENCE_SHA,
         "--output", fresh_training],
        fresh_training / "collection.json", "PASS_SUPERVISED_ACTUAL_REFERENCE",
        {"cases": 88, "actual_torch_completion_verified": True, "no_native_or_analytic_fallback": True})
    reference = inputs.json(fresh_training / "report.json")
    need(reference["status"] == "PASS_ACTUAL_TORCH_NESTED_DUAL_OPTIONS_REFERENCE88"
         and reference["cases"] == 88 and reference["actual_torch_executed"]
         and not reference["native_executed"] and not reference["arithmetic_model_executed"]
         and reference["actual_nested_views"] == 1776 and reference["actual_nested_backwards"] == 888
         and reference["actual_exceptions"] == 56 and reference["actual_step_calls"] == 704
         and reference["torch_version"] == "2.15.0+cpu"
         and reference["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
         and reference["cpu_capability"] == "AVX2"
         and reference["immutable_installed_members"] == 12567
         and reference["immutable_members_before_after_equal"]
         and reference["exact_official_wheel_and_installed_members_verified"],
         "fresh actual two-view reference retains every original event/state and exception predicate")
    need(inputs.read(fresh_training / "installed-before.json") ==
         inputs.read(fresh_training / "installed-after.json"), "whole immutable actual wheel inventory")
    for key in ("nested-training-source-inverse.json", "original-options-reference.py",
                "derived-options-reference.py", "population.json", "capture-process.json"):
        inputs.read(fresh_training / key)
    training = selected("native-nested-training88", "tests/nested_unary_qualification_v1/nested_coupled.py",
        ["--application", application, "--reference", fresh_training, "--output", native / "nested-training88"],
        native / "nested-training88/report.json", "PASS_ACTUAL_TORCH_AND_NATIVE_NESTED_COUPLED_DUAL_OPTIONS88",
        {"cases_executed": 88, "complete88": True, "native_executed": True,
         "fresh_reference_compared": True, "all_cases_reclaimed": True,
         "all_eight_tables_accounted": True, "complete_physical_owner_readback": True,
         "nested_backwards_by_creator_order": {"A": 444, "B": 444},
         "nested_backwards": 888, "nested_views_created": 1776, "private_intermediate_lifecycles": 888,
         "nested_extra_exact_owner_refusals": 2664, "actual_backward_entry_opcode": 2300,
         "independent_backend_218_backwards_claimed": False,
         "mixed_gradient_sgd_steps": 432, "same_group_mixed_sgd_steps": 408,
         "shared_leaf_mixed_sgd_steps": 40, "actual_torch_events_compared": 1672,
         "actual_step_effects_compared": 704, "caught_exceptions": 56,
         "legacy_mode0_atomic_refusals": 56, "exact_owner_refusals": 1992, "reference_mismatches": 0},
        image_path="complete_current_build.native_sha256", count=("cases", 88))
    for name, wanted in preparation["files"].items():
        inputs.read(Path(name), wanted)
    need(complete == REQUIRED, "every full nested graph and nested training stage completed")
    return dict(required=sorted(complete), additional_native_cases=176, additional_fresh_reference_cases=176,
        nested_graph_cases=88, nested_training_cases=88, actual_supported_nested_graphs=80,
        explicit_nested_domain_refusals=8, original_full17_snapshots=6896,
        new_legacy_coexistence_successes=352, new_legacy_coexistence_late_rollbacks=352,
        original_mode223_family_refusal_qualification_transferred=False,
        nested_graph_backwards=500, nested_graph_late_rollbacks=500,
        nested_training_backwards=training["nested_backwards"],
        nested_training_views=training["nested_views_created"],
        nested_training_extra_owner_rollbacks=training["nested_extra_exact_owner_refusals"],
        nested_creator_orders=training["creator_order_labels"],
        original_independent_engine_coupled88_retained=True,
        both_orders_train_in_one_owner_and_one_optimizer=True,
        entire_original8_step19_event_numeric_gradient_state_and_rollback_predicates_retained=True,
        complete_mixed_graph_raw_replay=True, complete_training_physical_owner_readback=True,
        whole_same_source_and_cold_native_image=True, general_autograd_qualified=False,
        multi_parent_Add_qualified=False, full_pytorch_rewrite_complete=False)
