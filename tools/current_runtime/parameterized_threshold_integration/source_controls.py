#!/usr/bin/env python3
"""Execute all original32 source controls and exact complete938 admission inverses."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
ROOT = RUNTIME.parents[1]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    if path.is_symlink() or not path.is_file():
        raise ValueError("regular exact source-control input required")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(parent):
    if sys.flags.optimize:
        raise ValueError("source-control assertions remain enabled")
    old_directory = RUNTIME / "parameterized_leaky_relu_integration"
    original = load(old_directory / "source_controls.py", "threshold_original32_source_controls")
    retained = original.run(parent)
    assert retained["functions"] == 933 and retained["original31_source_controls_preserved"]
    assert retained["parameterized_leaky_source_controls"]["controls"] == 101
    assert retained["strided_view_gradient_source_controls"]["controls"] == 15
    assert len(retained["integration_rejections"]) == 12
    assert len(retained["owner_dependency_rejections"]) == 14
    assert len(retained["view_gradient_rejections"]) == 5
    component = load(RUNTIME / "parameterized_threshold_f32/source_controls.py", "threshold_complete_source_controls")
    additional = component.run(parent)
    assert additional["status"] == "PASS_SOURCE_CONTROLS_ONLY" and additional["controls"] == 454
    p = load(HERE / "project.py", "threshold_full33_source_projection")
    candidate = p.project(parent)
    admitted = p.verify(parent, candidate)
    assert admitted["functions"] == 938 and admitted["whole_source_inverse_verified"]
    assert admitted["complete_source_inverse_chain_verified"]
    assert admitted["inherited933_admission"]["complete_source_inverse_chain_verified"]

    lineage = json.loads((HERE / "wrapper-lineage.json").read_bytes())
    assert set(lineage["unchanged_wrappers"]) == {
        "inherited29.py", "inherited30.py", "inherited31.py", "inherited_ci.py",
        "inherited_replay.py", "legacy_replay.py", "replay.py", "extension_replay.py"}
    for name, digest in lineage["unchanged_wrappers"].items():
        raw = (HERE / name).read_bytes()
        assert raw == (old_directory / name).read_bytes() and sha(raw) == digest
    assert set(lineage["receipt_label_changes"]) == {
        "clamp_replay.py", "hard_replay.py", "leaky_replay.py", "broadcast_replay.py", "generic_replay.py"}
    for name, record in lineage["receipt_label_changes"].items():
        raw, new = [(directory / name).read_bytes() for directory in (old_directory, HERE)]
        before, after = record["before"].encode(), record["after"].encode()
        assert sha(raw) == record["original_sha256"] and sha(new) == record["adapted_sha256"]
        assert raw.count(before) == new.count(after) == record["count"] == 1
        assert new == raw.replace(before, after) and new.replace(after, before) == raw
    rewrite = load(HERE / "rewrite.py", "threshold_source_inverse_checks")
    adapter_raw = (old_directory / "adapter.py").read_bytes()
    adapter, adapter_proof = rewrite.derive(adapter_raw, [("933", "938", 12)], {"adapt", "controls"}, 2)
    assert adapter == (HERE / "adapter.py").read_bytes() and adapter_proof == lineage["adapter"]
    replay = load(HERE / "adapter.py", "threshold_original27_replay_controls").controls()
    assert replay["required_original_observers"] == 27
    coordinators = {}
    for name in ("inherited29", "inherited30", "inherited31", "inherited32"):
        raw, identity = load(HERE / (name + ".py"), "threshold_" + name + "_controls").adapted_source()
        compile(raw, str(HERE / (name + ".py")), "exec")
        assert identity["whole_file_inverse_verified"]
        coordinators[name] = identity
    assert coordinators["inherited32"]["replacement_sites"] == 9
    observers = {}
    for name in ("clamp_replay", "hard_replay", "leaky_replay", "broadcast_replay", "generic_replay", "threshold_replay"):
        value = load(HERE / (name + ".py"), "threshold_" + name + "_controls")
        assert sha(value.original_bytes()) == value.ORIGINAL_SHA256
        observers[name] = value.ORIGINAL_SHA256
    generic = load(HERE / "generic_replay.py", "threshold_generic_original_callback").original_api_proof()
    assert generic["existing_run_callback_api_preserved"] and generic["expected_cases"] == 582
    assert generic["comparison_predicates_replaced"] is False

    owner_record = json.loads((HERE / "runner-derivation.json").read_bytes())
    owner_original_path = ROOT / owner_record["original_path"]
    owner_original = owner_original_path.read_bytes()
    owner_changes = [(row["before"], row["after"], row["count"]) for row in owner_record["replacements"]]
    owner_observer, owner_proof = rewrite.derive(owner_original, owner_changes, {"main", "readers"}, 1)
    assert owner_observer == (HERE / "owner_observer.py").read_bytes()
    assert owner_proof == {key: owner_record[key] for key in owner_proof}
    assert owner_record["original140_native_and_replay_predicates_preserved"]
    assert sha(owner_original_path.with_name("runner-derivation.json").read_bytes()) == owner_record["original_runner_derivation_sha256"]
    owner_admission = load(HERE / "owner_admission.py", "threshold_full938_owner_controls")
    owner_parent = p.owner_parent(parent)
    owner = owner_admission.verify(owner_parent, candidate)
    assert owner["functions"] == 938 and owner["unchanged_predecessor_functions"] == 937
    assert owner["changed_functions"] == ["half_dtype_audit"] and owner["whole_source_inverse_verified"]
    assert owner["original_source_contract_function_counts_retained"] == [927, 933]
    assert owner["actual_successor_function_count"] == 938
    assert owner["predecessor_sha256"] == admitted["threshold_owner_parent_sha256"]

    rejected, owner_rejected, inverse_rejected = [], [], []

    def reject(destination, label, action):
        try:
            action()
        except (ValueError, AssertionError) as error:
            destination.append(dict(control=label, error=str(error)))
        else:
            raise AssertionError("source admission accepted " + label)

    complete933 = p.parent_module().project(parent)
    for label, action in (
        ("changed fixed858", lambda: p.project(parent + b"\n")),
        ("truncated938", lambda: p.verify(parent, candidate[:-1])),
        ("appended938", lambda: p.verify(parent, candidate + b"\n")),
        ("unextended933 substituted", lambda: p.verify(parent, complete933)),
        ("owner-unfixed938 substituted", lambda: p.verify(parent, owner_parent)),
        ("unknown predecessor", lambda: p.predecessor(parent, "replacement")),
        ("unknown inherited source", lambda: p.pinned("replacement/project.py")),
        ("unknown threshold source", lambda: p.pinned("parameterized_threshold_f32/replacement.py")),
        ("unknown integration source", lambda: p.pinned("parameterized_threshold_integration/replacement.py")),
    ):
        reject(rejected, label, action)
    stages = p.load("native_integration/project.py").compose(parent)[1]
    entries = {}
    for name, function in (("sign-frac", p.from_sign_frac), ("half-scalar", p.from_half_scalar), ("half-rank2", p.from_half_rank2)):
        raw = stages[name]
        assert function(raw) == candidate
        reject(rejected, "changed replay " + name, lambda fn=function, raw=raw: fn(raw + b"\n"))
        entries[name] = dict(input_sha256=sha(raw), output_sha256=sha(candidate), complete_source_equal=True)
    assert len(rejected) == 12
    bodies = p.unextended_bodies(owner_parent)
    for label, before, after in (
        ("candidate appended", owner_parent, candidate + b"\n"),
        ("candidate truncated", owner_parent, candidate[:-1]),
        ("old933 candidate", owner_parent, complete933),
        ("already repaired parent", candidate, candidate),
        ("parent appended", owner_parent + b"\n", candidate),
        ("parent dependency changed", owner_parent.replace(bodies["getw"], bodies["getw"].replace(b"block ", b"block  ", 1), 1), candidate),
    ):
        reject(owner_rejected, label, lambda before=before, after=after: owner_admission.verify(before, after))
    assert len(owner_rejected) == 6
    for index, (before, after, count) in enumerate(owner_changes):
        damaged = owner_original.replace(before.encode(), b"", 1)
        reject(inverse_rejected, "owner removed admission site " + str(index),
               lambda raw=damaged: rewrite.derive(raw, owner_changes, {"main", "readers"}, 1))
    inherited32 = load(HERE / "inherited32.py", "threshold_inherited32_inverse_controls")
    original32 = inherited32.ORIGINAL.read_bytes()
    for index, (before, after, count) in enumerate(inherited32.REPLACEMENTS):
        damaged = original32.replace(before.encode(), b"", 1)
        reject(inverse_rejected, "inherited32 removed admission site " + str(index),
               lambda raw=damaged: rewrite.derive(raw, inherited32.REPLACEMENTS, {"run", "main"}))
    assert len(inverse_rejected) == 8
    for name in (None, "abs", "activation"):
        assert p.predecessor(parent, name) == p.parent_module().predecessor(parent, name)
    selector = load(HERE / "operation_review.py", "threshold_selector_domain_review").run(parent, candidate)
    return dict(schema="heptatorch.parameterized-threshold-integration-source-controls.v1",
        status="SOURCE_CHECKED_NATIVE_NOT_RUN", functions=938, source_sha256=sha(candidate),
        source_admission=admitted, selector_domain_review=selector, original32_source_controls=retained,
        original32_source_controls_preserved=True, threshold_component_source_controls=additional,
        original27_replay_adapters=replay, inherited_coordinator_adaptations=coordinators,
        original_qualifier_sha256=observers, generic_original_callback=generic,
        owner_observer_adaptation=owner_proof, actual938_owner_source_admission=owner,
        integration_rejections=rejected, owner_successor_rejections=owner_rejected,
        source_inverse_rejections=inverse_rejected, original_replay_entries=entries,
        native_execution_performed=False, canonical_credit=False, full_pytorch_rewrite_complete=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("new source-control report path required")
    report = run(args.parent_source.read_bytes())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(dict(status=report["status"], functions=report["functions"],
        integration_rejections=len(report["integration_rejections"]),
        owner_successor_rejections=len(report["owner_successor_rejections"]),
        source_inverse_rejections=len(report["source_inverse_rejections"]))))
