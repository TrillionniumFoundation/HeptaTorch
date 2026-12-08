#!/usr/bin/env python3
"""Retain all70 predecessor source controls and admit the complete919 projection."""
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
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def run(parent):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    original = load(RUNTIME / "native_extension_integration/source_controls.py", "clamp_original_source_controls")
    retained = original.run(parent)
    assert retained["functions"] == 909 and retained["rejected_mutations"] == 70
    component = load(RUNTIME / "clamp_activations_f32/source_controls.py", "clamp_component_source_controls")
    additional = component.run(parent)
    p = load(HERE / "project.py", "clamp_integration_source_controls")
    candidate = p.project(parent)
    admitted = p.verify(parent, candidate)
    assert admitted["functions"] == 919 and admitted["whole_source_inverse_verified"]
    assert admitted["inherited909_admission"]["whole_source_inverse_verified"]
    lineage = json.loads((HERE / "adapter-lineage.json").read_bytes())
    original_adapter = (RUNTIME / "native_extension_integration/adapter.py").read_bytes()
    new_adapter = (HERE / "adapter.py").read_bytes()
    assert sha(original_adapter) == lineage["original_adapter_sha256"]
    assert sha(new_adapter) == lineage["adapted_adapter_sha256"]
    assert original_adapter.count(b"909") == lineage["replacement_sites"] == 12
    assert new_adapter == original_adapter.replace(b"909", b"919")
    assert new_adapter.replace(b"919", b"909") == original_adapter
    for name, digest in lineage["unchanged_wrappers"].items():
        assert sha((HERE / name).read_bytes()) == digest
        assert (HERE / name).read_bytes() == (RUNTIME / "native_extension_integration" / name).read_bytes()
    adapted, original29_gate = load(HERE / "inherited29.py", "clamp_original29_gate").adapted_source()
    compile(adapted, str(HERE / "inherited29.py"), "exec")
    replay = load(HERE / "adapter.py", "clamp_replay_controls").controls()
    assert replay["required_original_observers"] == 27
    rejected = []

    def reject(label, operation):
        try:
            operation()
        except ValueError as error:
            rejected.append({"control": label, "error": str(error)})
        else:
            raise AssertionError("invalid integrated source was admitted: " + label)

    reject("changed fixed858", lambda: p.project(parent + b"\n"))
    reject("truncated919", lambda: p.verify(parent, candidate[:-1]))
    reject("appended919", lambda: p.verify(parent, candidate + b"\n"))
    original909 = p.parent_module().project(parent)
    reject("unextended909 substituted", lambda: p.verify(parent, original909))
    reject("unknown inherited predecessor", lambda: p.predecessor(parent, "replacement"))
    reject("unregistered inherited input", lambda: p.pinned("replacement/project.py"))
    reject("unregistered clamp input", lambda: p.pinned("clamp_activations_f32/replacement.py"))
    stages = p.load("native_integration/project.py").compose(parent)[1]
    entries = {}
    for name, function in (("sign-frac", p.from_sign_frac), ("half-scalar", p.from_half_scalar),
                           ("half-rank2", p.from_half_rank2)):
        original_source = stages[name]
        assert function(original_source) == candidate
        reject("changed replay " + name, lambda fn=function, raw=original_source: fn(raw + b"\n"))
        entries[name] = {"input_sha256": sha(original_source), "output_sha256": sha(candidate),
                         "complete_source_equal": True}
    for name in (None, "abs", "activation"):
        assert p.predecessor(parent, name) == p.parent_module().predecessor(parent, name)
    return {"schema": "heptatorch.clamp-activation-integration-source-controls.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "functions": 919,
            "source_sha256": sha(candidate), "source_admission": admitted,
            "original909_source_controls": retained, "clamp_component_source_controls": additional,
            "original29_coordinator_adaptation": original29_gate, "original27_replay_adapters": replay,
            "integration_rejections": rejected, "original_replay_entries": entries,
            "original70_controls_preserved": True, "native_execution_performed": False,
            "canonical_credit": False, "full_pytorch_rewrite_complete": False}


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
                      "original70_controls_preserved": True,
                      "integration_rejections": len(report["integration_rejections"])}))
