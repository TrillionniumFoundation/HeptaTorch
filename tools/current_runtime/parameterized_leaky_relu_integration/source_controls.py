#!/usr/bin/env python3
"""Preserve every original31 control and require the complete owner-fixed successor."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name):
    if path.is_symlink() or not path.is_file():
        raise ValueError("regular source-control module required")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(parent):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    old_directory = RUNTIME / "parameterized_hardtanh_integration"
    original = load(old_directory / "source_controls.py", "full32_original31_controls")
    retained = original.run(parent)
    assert retained["functions"] == 927 and retained["original154_controls_preserved"]
    assert len(retained["integration_rejections"]) == 10
    assert retained["parameterized_component_source_controls"]["controls"] == 83
    component = load(RUNTIME / "parameterized_leaky_relu_f32/source_controls.py", "full32_leaky_controls")
    additional = component.run(parent)
    assert additional["status"] == "PASS_SOURCE_CONTROLS_ONLY" and additional["controls"] == 101
    p = load(HERE / "project.py", "full32_complete_projection")
    candidate = p.project(parent)
    admitted = p.verify(parent, candidate)
    assert admitted["functions"] == p.FUNCTIONS and admitted["whole_source_inverse_verified"]
    assert admitted["inherited927_admission"]["whole_source_inverse_verified"]
    assert admitted["half_view_owner_admission"]["whole_source_inverse_verified"]
    assert admitted["strided_view_gradient_admission"]["whole_source_inverse_verified"]

    lineage = json.loads((HERE / "adapter-lineage.json").read_bytes())
    original_adapter = (RUNTIME / lineage["parent_path"]).read_bytes()
    current_adapter = (HERE / "adapter.py").read_bytes()
    old, new = lineage["replacement"]["old"].encode(), lineage["replacement"]["new"].encode()
    assert sha(original_adapter) == lineage["parent_sha256"]
    assert sha(current_adapter) == lineage["adapted_sha256"]
    assert original_adapter.count(old) == lineage["metadata_sites"] == 12
    assert current_adapter == original_adapter.replace(old, new)
    assert current_adapter.replace(new, old) == original_adapter
    assert lineage["required_functions"] == p.FUNCTIONS
    wrappers = json.loads((HERE / "wrapper-lineage.json").read_bytes())
    assert set(wrappers["unchanged_wrappers"]) == {
        "inherited30.py", "inherited29.py", "inherited_ci.py",
        "inherited_replay.py", "legacy_replay.py", "replay.py", "extension_replay.py"}
    for name, digest in wrappers["unchanged_wrappers"].items():
        raw = (HERE / name).read_bytes()
        assert raw == (old_directory / name).read_bytes() and sha(raw) == digest
    changed = wrappers["clamp_receipt_update"]
    raw, adapted = [(directory / "clamp_replay.py").read_bytes() for directory in (old_directory, HERE)]
    before, after = changed["old"].encode(), changed["new"].encode()
    assert sha(raw) == changed["parent_sha256"] and sha(adapted) == changed["adapted_sha256"]
    assert raw.count(before) == adapted.count(after) == changed["count"] == 1
    assert adapted == raw.replace(before, after) and adapted.replace(after, before) == raw
    inherited = {}
    for name in ("inherited30", "inherited31"):
        raw, identity = load(HERE / (name + ".py"), "full32_" + name).adapted_source()
        compile(raw, str(HERE / (name + ".py")), "exec")
        inherited[name] = identity
    qualifiers = {}
    for name in ("clamp_replay", "hard_replay", "leaky_replay", "broadcast_replay", "generic_replay"):
        observer = load(HERE / (name + ".py"), "full32_" + name)
        assert sha(observer.original_bytes()) == observer.ORIGINAL_SHA256
        qualifiers[name] = observer.ORIGINAL_SHA256
    replay = load(HERE / "adapter.py", "full32_replay_controls").controls()
    assert replay["required_original_observers"] == 27
    rejected, owner_rejected, gradient_rejected = [], [], []

    def reject(destination, label, operation):
        try:
            operation()
        except ValueError as error:
            destination.append({"control": label, "error": str(error)})
        else:
            raise AssertionError("invalid integrated source was admitted: " + label)

    unpatched = p.component().project(parent)
    previous = p.parent_module().project(parent)
    for label, operation in (
        ("changed fixed858", lambda: p.project(parent + b"\n")),
        ("truncated successor", lambda: p.verify(parent, candidate[:-1])),
        ("appended successor", lambda: p.verify(parent, candidate + b"\n")),
        ("unextended927 substituted", lambda: p.verify(parent, previous)),
        ("unpatched933 substituted", lambda: p.verify(parent, unpatched)),
        ("unknown inherited predecessor", lambda: p.predecessor(parent, "replacement")),
        ("unregistered inherited input", lambda: p.pinned("replacement/project.py")),
        ("unregistered leaky input", lambda: p.pinned("parameterized_leaky_relu_f32/replacement.py")),
        ("unregistered owner input", lambda: p.pinned("half_view_owner_audit/replacement.py")),
    ):
        reject(rejected, label, operation)
    stages = p.load("native_integration/project.py").compose(parent)[1]
    entries = {}
    for name, function in (("sign-frac", p.from_sign_frac), ("half-scalar", p.from_half_scalar),
                           ("half-rank2", p.from_half_rank2)):
        raw = stages[name]
        assert function(raw) == candidate
        reject(rejected, "changed replay " + name, lambda fn=function, data=raw: fn(data + b"\n"))
        entries[name] = {"input_sha256": sha(raw), "output_sha256": sha(candidate), "complete_source_equal": True}
    assert len(rejected) == 12
    repair = p.owner_fix()
    bodies = repair.bodies(unpatched)
    for name in [repair.FUNCTION, *repair.DEPENDENCIES]:
        body = bodies[name]
        changed_body = body.replace(b"\n", b"\n ", 1)
        corrupted = unpatched.replace(body, changed_body, 1)
        reject(owner_rejected, "changed complete owner dependency " + name,
               lambda raw=corrupted: repair.apply_extension(raw))
    reject(owner_rejected, "repair applied twice", lambda: repair.apply_extension(candidate))
    assert len(repair.DEPENDENCIES) == 12 and len(owner_rejected) == 14
    gradient = p.view_gradient_fix()
    gradient_source = gradient.apply_extension(unpatched)
    for label, value in (("unrepaired phase parent", unpatched),
                         ("truncated repair", gradient_source[:-1]),
                         ("appended repair", gradient_source + b"\n"),
                         ("owner repair without gradient repair", repair.apply_extension(unpatched))):
        reject(gradient_rejected, label, lambda raw=value: gradient.verify(unpatched, raw))
    reject(gradient_rejected, "gradient repair applied twice", lambda: gradient.apply_extension(gradient_source))
    assert len(gradient_rejected) == 5
    generic_api = load(HERE / "generic_replay.py", "full32_generic_api").original_api_proof()
    assert generic_api["existing_run_callback_api_preserved"] is True
    assert generic_api["expected_cases"] == generic_api["expected_backwards"] == generic_api["expected_retained_gradients"] == 582
    assert generic_api["expected_frames"] == 4074 and generic_api["comparison_predicates_replaced"] is False
    generic_controls = load(RUNTIME / "strided_view_grad_accumulation/source_controls.py", "full32_generic_controls").run(unpatched)
    assert generic_controls["status"] == "PASS_SOURCE_CONTROLS_ONLY" and generic_controls["controls"] == 15
    owner_observer_sha = sha((RUNTIME / "half_view_owner_audit/geometry_v2/qualify.py").read_bytes())
    assert owner_observer_sha == "b2b13f9ebfc3dbf842f3c824b108d8772f371454361805ef3331d396a7e4c095"
    for name in (None, "abs", "activation"):
        assert p.predecessor(parent, name) == p.parent_module().predecessor(parent, name)
    return {
        "schema": "heptatorch.parameterized-leaky-relu-integration-source-controls.v1",
        "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "functions": p.FUNCTIONS,
        "source_sha256": sha(candidate), "source_admission": admitted,
        "original31_source_controls": retained, "original31_source_controls_preserved": True,
        "parameterized_leaky_source_controls": additional, "owner_dependency_rejections": owner_rejected,
        "view_gradient_rejections": gradient_rejected,
        "strided_view_gradient_source_controls": generic_controls,
        "strided_view_gradient_original_observer_api": generic_api,
        "half_owner_original_qualifier_sha256": owner_observer_sha,
        "inherited_coordinator_adaptations": inherited, "original_qualifier_sha256": qualifiers,
        "original27_replay_adapters": replay, "integration_rejections": rejected,
        "original_replay_entries": entries, "native_execution_performed": False,
        "canonical_credit": False, "full_pytorch_rewrite_complete": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("source-control output must be new")
    report = run(args.parent_source.read_bytes())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "functions": report["functions"],
                      "integration_rejections": len(report["integration_rejections"]),
                      "owner_dependency_rejections": len(report["owner_dependency_rejections"])}))
