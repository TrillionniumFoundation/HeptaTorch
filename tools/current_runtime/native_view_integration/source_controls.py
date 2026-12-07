#!/usr/bin/env python3
"""Reject incomplete shared sources and prove whole-source and whole-observer inverses."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location("shared_view_controls_" + name, HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(parent):
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    projection, replay = load("project"), load("replay")
    candidate, base, stages = projection.compose(parent)
    admission = projection.verify(parent, candidate)
    before, after = projection.bodies(base), projection.bodies(candidate)
    assert len(before) == 885 and len(after) == 898 and before.keys() <= after.keys()
    rejected = []

    def reject(label, operation):
        try:
            operation()
        except ValueError as error:
            rejected.append({"control": label, "error": str(error)})
        else:
            raise AssertionError("invalid composed source was accepted: " + label)

    reject("changed fixed858 parent", lambda: projection.compose(parent + b"\n"))
    reject("changed complete 885 predecessor", lambda: projection.extend_base(base + b"\n"))
    reject("changed complete 898 candidate", lambda: projection.verify(parent, candidate + b"\n"))
    for name, directory, _, original, extended in stages:
        module = projection.load(directory + "/project.py")
        reject("duplicate extension " + name, lambda m=module, raw=extended: m.apply_extension(raw))
        # Mutate an actual declared dependency of each exact component.
        contract = json.loads(projection.pinned(directory + "/source-contract.json"))
        dependencies = contract.get("native_dependencies", contract.get("unchanged_dependencies_sha256"))
        dependency = sorted(dependencies)[0]
        body = projection.bodies(original)[dependency]
        changed = body.replace(b"\n", b"\n  # changed ownership dependency\n", 1)
        reject("changed declared dependency " + name + ":" + dependency,
               lambda m=module, raw=original.replace(body, changed, 1): m.apply_extension(raw))
    adapters = []
    for name in replay.OBSERVERS:
        relative, raw, report = replay.adapt(name)
        compile(raw, str(projection.RUNTIME / relative), "exec")
        assert report["whole_observer_inverse_verified"] and report["required_units"] == 17
        for helper in report["artifact_admission_helpers"]:
            adapted, helper_report = replay.adapt_helper(helper["original_observer"])
            compile(adapted, str(projection.RUNTIME / helper["original_observer"]), "exec")
            assert helper_report == helper
        adapters.append(report)
    activation = projection.predecessor(parent, "activation")
    assert activation == projection.load("half_tanh/project.py").predecessor(parent)
    assert activation == projection.load("half_exp/project.py").predecessor(parent)
    inherited = load("inherited_replay").source_controls()
    assert inherited["suite_count"] == 17 and inherited["metadata_replacement_sites"] == 10
    legacy = load("legacy_replay")
    legacy_adapters = []
    for name, expected_sites in (("half-rank2", 7), ("half-rounding", 4)):
        relative, raw, report = legacy.adapt(name)
        compile(raw, str(projection.RUNTIME / relative), "exec")
        assert report["replacement_sites"] == expected_sites and report["whole_observer_inverse_verified"]
        legacy_adapters.append(report)
    coordinator, coordinator_report = load("inherited_ci").adapt()
    compile(coordinator, str(HERE / "inherited_ci.py"), "exec")
    assert coordinator_report["whole_coordinator_inverse_verified"]
    return {"schema": "heptatorch.native-view-integration-source-controls.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "source_admission": admission,
            "source_sha256": projection.sha(candidate), "functions": 898,
            "rejections": rejected, "additional_observer_adapters": adapters,
            "inherited_observer_adapters": inherited, "legacy_observer_adapters": legacy_adapters,
            "inherited_coordinator_adapter": coordinator_report,
            "shared_activation_predecessor_sha256": projection.sha(activation),
            "original19_qualification_pending": True, "native_execution_performed": False,
            "canonical_credit": False, "full_pytorch_rewrite_complete": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("source-control output must be new")
    result = run(args.parent_source.read_bytes())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "functions": result["functions"],
                      "rejected_mutations": len(result["rejections"]),
                      "complete_additional_observer_adapters": len(result["additional_observer_adapters"])}))
