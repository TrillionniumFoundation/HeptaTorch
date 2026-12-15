"""Append all original legacy221 depth32/64/65 cases to the complete2345 gates."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REQUIRED = {"prepare-legacy221148", "reference-legacy221148", "native-legacy221148"}
RUN_SHA = "e197518070012d5fcec5cfd76a8f21dfeb53a0a286639bd854934ec86dff742e"
COLLECT_SHA = "5fccf47996c83bc9c2dfbe5fb30ba3960f3c417078009494b521e05fcd6dc60a"


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def execute(stage, inputs, application, prefix, manifest, wheel, binary, baseline, references, native, output):
    assert __debug__ and len(REQUIRED) == 3
    need(baseline["functions"] == 2345 and binary == application / "native/heptatorch",
         "complete parent and original148 gates execute exactly one receiving image")
    for name in ("integration.py", "run.py", "prepare.py", "support.py", "build_bridge.py", "source-lock.json"):
        inputs.read(HERE / name)
    inputs.read(HERE / "run.py", dict(sha256=RUN_SHA))
    collector = ROOT / "tests/typed_backward_chain_v1/collect.py"
    inputs.read(collector, dict(sha256=COLLECT_SHA))
    complete = set()

    def selected(label, *args, **kwargs):
        need(label in REQUIRED and label not in complete, "complete additional original148 stage census")
        value = stage(label, *args, **kwargs)
        complete.add(label)
        return value

    prepared = output / "legacy221148-preparation"
    preparation = selected("prepare-legacy221148", "tests/combined_legacy221_v1/prepare.py",
        ["--application", application, "--output", prepared], prepared / "report.json",
        "PASS_CURRENT2345_COMPLETE_LEGACY148_GATE_PREPARATION_ONLY",
        {"functions": 2345, "original_files": 19, "staged_files": 25, "source_adapters": 3,
         "complete_original_source_inverses": True, "original_numerical_predicates_unchanged": True,
         "original_reference_unchanged": True, "source_preparation_only": True,
         "native_executed": False, "actual_Torch_executed": False,
         "original2069_runtime_qualification_transferred": False})
    need(preparation["source_sha256"] == baseline["source_sha256"]
         and preparation["native_sha256"] == baseline["native_sha256"]
         and Path(preparation["gate"]) == prepared / "gate",
         "complete original148 adapters bind the same cold source and ELF")
    for name, wanted in preparation["staged"].items():
        inputs.read(Path(name), wanted)
    fresh = references / "legacy221148"
    selected("reference-legacy221148", str(collector),
        ["--repository", ROOT, "--prefix", prefix, "--copied-manifest", manifest, "--output", fresh],
        fresh / "report.json", "PASS_COMPLETE_PRIVATE_REFERENCE_COLLECTION",
        {"native_executed": False, "wheel_members": 12567,
         "complete_installation_verified_before_and_after": True,
         "fresh_staged_reference_sources_executed": True, "private_interpreter_executed": True,
         "reference.status": "PASS_REFERENCE_CAPTURE_TYPED_CHAIN",
         "reference.counts.cases": 148, "reference.counts.supported": 132,
         "reference.counts.unsupported": 16, "reference.counts.torch_success": 146,
         "reference.counts.torch_errors": 2,
         "reference.actual_tensor_backward": True, "reference.actual_multilevel_graph_edges": True,
         "reference.all_ranks_5_through_64_in_both_dtypes": True,
         "reference.implementation_labels_never_filter_Torch_calls": True})
    result = selected("native-legacy221148", "tests/combined_legacy221_v1/run.py",
        ["--application", application, "--prepared", prepared, "--reference", fresh,
         "--output", native / "legacy221148"], native / "legacy221148/report.json",
        "PASS_CURRENT2345_ORIGINAL_LEGACY221_ALL148_AND_COMPLETE_RAW_REPLAY",
        {"functions": 2345, "native_executed": True, "all148_numerical_and_raw_gates_admitted": True,
         "original_reference_cases": 148, "actual_supported_cases": 132, "domain_refusals": 16,
         "actual_Torch_successes": 146, "actual_Torch_errors": 2,
         "actual_counts.backwards": 706, "actual_counts.late_rollbacks": 706,
         "actual_counts.private_leaf_backwards": 194, "actual_counts.private_chain_backwards": 132,
         "actual_counts.gradients_created": 178, "actual_counts.clears": 46,
         "actual_counts.format_refusals": 444, "actual_counts.tensors_retired": 1106,
         "actual_counts.views_created": 630, "actual_counts.create_rollbacks": 630,
         "actual_counts.create_refusals": 446, "actual_counts.private_intermediates_retained": 482,
         "actual_counts.chain_holds_reclaimed": 630, "original_gate_bytes_unchanged": True,
         "original_reference_bytes_unchanged": True, "complete_physical_raw_replay": True,
         "legacy_depths": [1, 2, 3, 4, 8, 32, 64], "legacy_depth65_refusal_preserved": True,
         "original2069_runtime_qualification_transferred": False,
         "numerical_qualification_inferred_from_original_run": False,
         "general_autograd_qualified": False, "multi_parent_Add_qualified": False},
        image_path="native_sha256")
    for name, wanted in preparation["staged"].items():
        inputs.read(Path(name), wanted)
    need(complete == REQUIRED, "all original148 preparation, fresh reference and native/raw gates complete")
    return dict(required=sorted(complete), additional_native_cases=148, additional_fresh_reference_cases=148,
        original_supported_cases=132, native_domain_refusals=16, actual_Torch_successes=146, actual_Torch_errors=2,
        actual_counts=result["actual_counts"], frames=result["frames"],
        owner_observations=result["owner_observations"], ordered_events=result["ordered_events"],
        fields=result["fields"], complete_original19_sources=True, staged25_sources_and_context=True,
        original_gate_and_reference_bytes_unchanged=True, complete_physical_raw_replay=True,
        legacy_depths=[1, 2, 3, 4, 8, 32, 64], legacy_depth65_refusal_preserved=True,
        whole_same_source_and_cold_native_image=True, original2069_qualification_transferred=False,
        general_autograd_qualified=False, full_pytorch_rewrite_complete=False)
