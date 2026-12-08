#!/usr/bin/env python3
"""Keep all original919 source controls and bind the complete successor."""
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
    original = load(RUNTIME / "clamp_activation_integration/source_controls.py", "parameterized_old_controls")
    retained = original.run(parent)
    assert retained["functions"] == 919 and retained["original70_controls_preserved"]
    assert len(retained["integration_rejections"]) == 10
    assert retained["clamp_component_source_controls"]["controls"] == 74
    component = load(RUNTIME / "parameterized_hardtanh_f32/source_controls.py", "parameterized_component_controls")
    additional = component.run(parent)
    assert additional["status"] == "PASS_SOURCE_CONTROLS_ONLY" and additional["controls"] == 83
    p = load(HERE / "project.py", "parameterized_integration_source_controls")
    candidate = p.project(parent)
    admitted = p.verify(parent, candidate)
    assert admitted["functions"] == p.FUNCTIONS and admitted["whole_source_inverse_verified"]
    assert admitted["inherited919_admission"]["whole_source_inverse_verified"]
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
    wrappers = ("inherited29.py", "inherited_ci.py", "inherited_replay.py",
                "legacy_replay.py", "replay.py", "extension_replay.py")
    for name in wrappers:
        assert (HERE / name).read_bytes() == (RUNTIME / "clamp_activation_integration" / name).read_bytes()
    adapted, old30 = load(HERE / "inherited30.py", "parameterized_old30_gate").adapted_source()
    compile(adapted, str(HERE / "inherited30.py"), "exec")
    observer = load(HERE / "clamp_replay.py", "parameterized_clamp_observer")
    assert sha(observer.original_bytes()) == observer.ORIGINAL_SHA256
    replay = load(HERE / "adapter.py", "parameterized_replay_controls").controls()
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
    reject("truncated successor", lambda: p.verify(parent, candidate[:-1]))
    reject("appended successor", lambda: p.verify(parent, candidate + b"\n"))
    previous = p.parent_module().project(parent)
    reject("unextended919 substituted", lambda: p.verify(parent, previous))
    reject("unknown inherited predecessor", lambda: p.predecessor(parent, "replacement"))
    reject("unregistered inherited input", lambda: p.pinned("replacement/project.py"))
    reject("unregistered parameter input", lambda: p.pinned("parameterized_hardtanh_f32/replacement.py"))
    stages = p.load("native_integration/project.py").compose(parent)[1]
    entries = {}
    for name, function in (("sign-frac", p.from_sign_frac), ("half-scalar", p.from_half_scalar),
                           ("half-rank2", p.from_half_rank2)):
        raw = stages[name]
        assert function(raw) == candidate
        reject("changed replay " + name, lambda fn=function, data=raw: fn(data + b"\n"))
        entries[name] = {"input_sha256": sha(raw), "output_sha256": sha(candidate),
                         "complete_source_equal": True}
    for name in (None, "abs", "activation"):
        assert p.predecessor(parent, name) == p.parent_module().predecessor(parent, name)
    return {"schema": "heptatorch.parameterized-hardtanh-integration-source-controls.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "functions": p.FUNCTIONS,
            "source_sha256": sha(candidate), "source_admission": admitted,
            "original919_source_controls": retained,
            "parameterized_component_source_controls": additional,
            "original30_coordinator_adaptation": old30,
            "original852_qualifier_sha256": observer.ORIGINAL_SHA256,
            "original27_replay_adapters": replay, "integration_rejections": rejected,
            "original_replay_entries": entries, "original154_controls_preserved": True,
            "native_execution_performed": False, "canonical_credit": False,
            "full_pytorch_rewrite_complete": False}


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
                      "original154_controls_preserved": True,
                      "integration_rejections": len(report["integration_rejections"])}))
