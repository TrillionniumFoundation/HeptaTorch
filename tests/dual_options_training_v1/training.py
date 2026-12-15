"""Replay all original training gates and the genuine coupled88 on one combined image."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "tests/typed_sgd_v1/reference.py": "0e771c850209185976d6b8148838a5e52013be8f4a9b3882f36b08cd93a5a97c",
    "tests/typed_sgd_v1/run.py": "7833db305f98e32814374b1598037bfd2452ca6dffedc4b4187986a3184a2f42",
    "tests/typed_owned_sgd_v1/reference.py": "3a3c44c506d5a735e3ba72708ab76a4d674d5838bf4addd12e4c5e345c9c00f4",
    "tests/typed_owned_sgd_v1/run.py": "0de3dfeaed36c2f0c29c747b74a0cf41ec30f32a1befba431d63ffe05858c125",
    "tests/typed_owned_sgd_maximize_v1/reference.py": "0cbe56f6d7e40f90ad8ad5e8c60ce02cccebf22bd91e5c0ba95658d9aed44903",
    "tests/typed_owned_sgd_maximize_v1/run.py": "84720b744f5f41405a5aa4f12d9b9bf8668261320d0224fc9c20e526950bf919",
    "tests/typed_owned_sgd_weight_decay_v1/reference.py": "e69372ae94d2c646d00a33e31522a49180e201b8c3467b210ba628fc0b1a12f4",
    "tests/typed_owned_sgd_weight_decay_v1/run.py": "08ef1f973ec8dba9049993044275fd5d9f4359e6ccc991b09830f333031f662d",
    "tests/typed_owned_sgd_captured_v1/reference.py": "1b5fcfcd3520b3971612f4d592fe4330c9063770d8d6b38cb870c9c34879a082",
    "tests/typed_owned_sgd_captured_v1/run.py": "21d34283924777fde54f7a56c2e2b988b26a1b73ad01a29aa648f7377327d7d0",
    "tests/typed_owned_sgd_captured_v1/owner_replay.py": "f73bc0cfcc5726419776203e7c89d4ac77dddc0abf4775772cfbced0d9a55566",
    "tests/typed_owned_sgd_options_v1/reference.py": "bc8baff1e7469685e4ec4ebb9a80813e38a76c5f06eb1789ef2dc9af8277e765",
    "tests/typed_owned_sgd_options_v1/run.py": "e71f22e1ea01d8885565dd9942c1d563956d4513365fee1b3bc333d6bad9882b",
    "tests/typed_owned_sgd_options_v1/collect.py": "5e20853d3e9df8f16f284638d4aa6bb40b4455e627f11c508be2254287355509",
    "tests/typed_owned_sgd_options_v1/run_mode0.py": "2da19f702b1dea2d44bf83b652462ecd4a6ada33ff5e78829b05348c127d6a71",
    "tests/typed_owned_sgd_options_v1/owner_replay.py": "43b2a243b2bd3c2446b82894ee185c81d7de456dc065894e49be80dfa1e13fa5",
    "tests/typed_owned_sgd_options_v1/owner_replay_mode0.py": "748dab806911bf6f8f34f14ea0ea25259e933d554a76f271f0f0e27bd00febcd",
    "tests/typed_owned_momentum_view_v1/run.py": "6475b79a9c30819cee892446164dfd8565befcb4cdcbd9b5e3ed9d36eac17fbf",
    "tests/unified_owned_sgd_v1/gate_support.py": "1709f322b35d4a55dd06c0a7345ebfe5691a659b1bc00528d4ddedaab1009d49"
}
REFERENCE_PRODUCER_SHA = "8e9e9cd720d3f9565f244faa2061cdc4b27ff5d19b8c62e872418e66c1d97b0d"
SUITES = (
    ("functional120", "typed_sgd_v1", 120,
     "PASS_ACTUAL_TORCH_PLAIN_SGD_REFERENCE", "PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_FUNCTIONAL_SGD"),
    ("owned168", "typed_owned_sgd_v1", 168,
     "PASS_ACTUAL_TORCH_TYPED_OWNED_SGD_REFERENCE", "PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_OWNED_SGD"),
    ("maximize96", "typed_owned_sgd_maximize_v1", 96,
     "PASS_ACTUAL_TORCH_TYPED_OWNED_SGD_MAXIMIZE_REFERENCE", "PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_OWNED_SGD_MAXIMIZE"),
    ("weight-decay216", "typed_owned_sgd_weight_decay_v1", 216,
     "PASS_ACTUAL_TORCH_TYPED_OWNED_SGD_WEIGHT_DECAY_REFERENCE", "PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_OWNED_SGD_WEIGHT_DECAY"),
    ("captured96", "typed_owned_sgd_captured_v1", 96,
     "PASS_ACTUAL_TORCH_CAPTURED_SGD_REFERENCE96", "PASS_ACTUAL_TORCH_AND_NATIVE_CAPTURED_SGD"),
    ("options320", "typed_owned_sgd_options_v1", 320,
     "PASS_ACTUAL_TORCH_TYPED_SGD_OPTIONS_REFERENCE320", "PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_SGD_OPTIONS"),
)
REQUIRED = {
    "reference-coupled88", "native-coupled88",
    "reference-functional120", "native-functional120",
    "reference-owned168", "native-owned168",
    "reference-maximize96", "native-maximize96",
    "reference-weight-decay216", "native-weight-decay216",
    "reference-captured96", "native-captured96", "owners-captured96",
    "reference-options320", "native-options320", "owners-options320",
    "native-options-mode0-280", "owners-options-mode0-280", "native-momentum-view12",
}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def execute(stage, inputs, application, prefix, wheel, binary, baseline, references, native, output):
    assert __debug__ and len(REQUIRED) == 19
    for relative, pin in PINS.items():
        inputs.read(ROOT / relative, dict(sha256=pin))
    for name in ("training.py", "coupled.py", "cases.py", "reference.py", "binding.py", "inherit.py"):
        inputs.read(HERE / name)
    inputs.read(HERE / "reference.py", dict(sha256=REFERENCE_PRODUCER_SHA))
    completed = set()

    def selected(label, *args, **kwargs):
        need(label in REQUIRED and label not in completed, "exact complete training stage census")
        result = stage(label, *args, **kwargs)
        completed.add(label)
        return result

    def reference(label, producer, producer_sha, count, expected):
        directory = references / label
        selected("reference-" + label, "tests/typed_owned_sgd_options_v1/collect.py",
            ["--torch-python", prefix / "bin/python3.12", "--wheel", wheel,
             "--producer", ROOT / producer, "--producer-sha256", producer_sha,
             "--output", directory],
            directory / "collection.json", "PASS_SUPERVISED_ACTUAL_REFERENCE",
            {"cases": count, "actual_torch_completion_verified": True, "no_native_or_analytic_fallback": True})
        report = inputs.json(directory / "report.json")
        need(report["status"] == expected and report["cases"] == count
             and report["actual_torch_executed"] and not report["native_executed"]
             and not report["arithmetic_model_executed"]
             and report["torch_version"] == "2.15.0+cpu"
             and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
             and report["cpu_capability"] == "AVX2"
             and report["immutable_installed_members"] == 12567
             and report["immutable_members_before_after_equal"]
             and report["exact_official_wheel_and_installed_members_verified"],
             "entire fresh genuine training reference and official member custody")
        need(inputs.read(directory / "installed-before.json") == inputs.read(directory / "installed-after.json"),
             "complete byte-identical immutable official inventories")
        child = inputs.json(directory / "capture-process.json")
        need(child["started"] and child["exit_code"] == 0 and child["stdout_EOF"]
             and child["stderr_EOF"] and not child["timed_out"] and child["stderr"]["bytes"] == 0,
             "complete separately supervised actual reference")
        for channel in ("stdout", "stderr"):
            inputs.read(directory / ("capture." + channel), child[channel])
        inputs.read(directory / "observations.jsonl.gz", report["observations"])
        return directory

    # Exercise the new coupling before the inherited populations, so admission
    # failures retain their actual mixed-engine child evidence immediately.
    ref = reference("coupled88", "tests/dual_options_training_v1/reference.py", REFERENCE_PRODUCER_SHA, 88,
                    "PASS_ACTUAL_TORCH_DUAL_OPTIONS_REFERENCE88")
    coupled = selected("native-coupled88", "tests/dual_options_training_v1/coupled.py",
        ["--application", application, "--reference", ref, "--output", native / "coupled88"],
        native / "coupled88/report.json", "PASS_ACTUAL_TORCH_AND_NATIVE_COUPLED_DUAL_OPTIONS88",
        {"cases_executed": 88, "complete88": True, "native_executed": True,
         "fresh_reference_compared": True, "all_cases_reclaimed": True,
         "all_eight_tables_accounted": True, "complete_physical_owner_readback": True,
         "backwards_by_engine": {"A": 444, "B": 444},
         "mixed_gradient_sgd_steps": 432, "same_group_mixed_sgd_steps": 408,
         "shared_leaf_mixed_sgd_steps": 40, "actual_torch_events_compared": 1672,
         "actual_step_effects_compared": 704, "caught_exceptions": 56,
         "legacy_mode0_atomic_refusals": 56, "exact_owner_refusals": 1992,
         "reference_mismatches": 0},
        image_path="complete_current_build.native_sha256", count=("cases", 88))

    native_reports = {}
    for label, package, count, ref_status, native_status in SUITES:
        producer = "tests/" + package + "/reference.py"
        ref = reference(label, producer, PINS[producer], count, ref_status)
        directory = native / label
        fields = {"cases_executed": count, "complete" + str(count): True,
                  "actual_reference_compared": True, "all_inputs_unchanged": True,
                  "all_selected_cases_reclaimed": True}
        if label != "functional120":
            fields.update(reference_mismatches=0, all_selected_cases_executed=True)
        result = selected("native-" + label, "tests/" + package + "/run.py",
            ["--binary", binary, "--repository", ROOT, "--reference", ref, "--output", directory],
            directory / "report.json", native_status, fields,
            image_path="binary.sha256", count=("cases", count))
        native_reports[label] = result

    mode0 = native / "options-mode0-280"
    native_reports["options-mode0-280"] = selected("native-options-mode0-280",
        "tests/typed_owned_sgd_options_v1/run_mode0.py",
        ["--binary", binary, "--repository", ROOT, "--reference", references / "options320", "--output", mode0],
        mode0 / "report.json", "PASS_ACTUAL_TORCH_AND_NATIVE_TYPED_SGD_OPTIONS_MODE0",
        {"cases_executed": 280, "complete_successful_population280": True, "complete320": False,
         "all_selected_cases_executed": True, "all_inputs_unchanged": True,
         "actual_reference_compared": True, "all_selected_cases_reclaimed": True,
         "reference_mismatches": 0, "native_step_mode": 0, "complete_actual_reference_cases": 320,
         "exception_trajectory_count": 40, "exception_trajectories_qualified_by_this_run": False},
        image_path="binary.sha256", count=("cases", 280))

    reread = output / "training-owner-readback"
    reread.mkdir()
    for label, reader, count in (
            ("captured96", "typed_owned_sgd_captured_v1/owner_replay.py", 96),
            ("options320", "typed_owned_sgd_options_v1/owner_replay.py", 320),
            ("options-mode0-280", "typed_owned_sgd_options_v1/owner_replay_mode0.py", 280)):
        result = selected("owners-" + label, "tests/" + reader,
            ["--records", native / label, "--repository", ROOT,
             "--output", reread / (label + ".json"),
             "--negative-control", reread / (label + "-corruption-control")],
            reread / (label + ".json"), "PASS_COMPLETE_RECORDED_OWNER_READBACK",
            {"cases": count, "all_selected_case_snapshots_read": True, "exact_manifest_and_block_census": True,
             "negative_control.original_untouched": True, "negative_control.corruption_refused": True,
             "actual_native_executed": False, "actual_torch_executed": False,
             "numerical_qualification_claimed": False})
        need(result["owner_observations"] == native_reports[label]["owner_storage"]["actual_observations"]
             and result["cumulative_raw_bytes"] == native_reports[label]["owner_storage"]["cumulative_raw_bytes"],
             "all native captured-state physical Owner observations reread")

    selected("native-momentum-view12", "tests/typed_owned_momentum_view_v1/run.py",
        ["--binary", binary, "--repository", ROOT, "--output", native / "momentum-view12"],
        native / "momentum-view12/report.json", "PASS_NATIVE_TYPED_OWNED_MOMENTUM_VIEW_LIFETIME",
        {"cases_executed": 12, "actual_torch_executed": False, "all_inputs_unchanged": True},
        image_path="binary.sha256", count=("cases", 12))
    need(completed == REQUIRED, "every complete original and mixed training gate without selection")
    return dict(required=sorted(completed), original_native_training_cases=1308,
                coupled_native_training_cases=88, native_training_cases=1396,
                fresh_training_reference_cases=1104,
                both_engine_orders_in_one_owner_and_optimizer_executed=True,
                mixed_gradient_sgd_steps=coupled["mixed_gradient_sgd_steps"],
                same_group_mixed_sgd_steps=coupled["same_group_mixed_sgd_steps"],
                shared_leaf_mixed_sgd_steps=coupled["shared_leaf_mixed_sgd_steps"],
                all_original_training_numeric_state_lifetime_and_rollback_predicates_preserved=True,
                momentum_view12_uses_explicit_physical_model=True,
                mode0_exception_side_effect_equivalence_claimed=False,
                nested_cross_family2230_scope_transferred=False,
                full_pytorch_rewrite_complete=False)
