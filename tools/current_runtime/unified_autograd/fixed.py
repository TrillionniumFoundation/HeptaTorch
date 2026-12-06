#!/usr/bin/env python3
"""Compose common858 with two exact F32 exceptional-word corrections."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "7c694aa22f70e7d9ed4f044fce73ad0e56d730b37fd8a38b3c5a3cd4a8165157"
BASE854 = "87e459f0db0b18aa3e1f3b0fb752dc16c51e97b1a606f9a7fcba45bcbcc580e7"
FIXED = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PINS = {
    "unified_autograd/expanded.py": "8a166b2908cb56c4472c97dcbe18298cf2d54303cd5928a37730771aab21ee40",
    "opt_in_f32_add_bits/project.py": "3e6ba69e523595d88bc5ee8dd9c95551af9b91a439738a62aa73219e6741be09",
    "opt_in_f32_incoming_bits/project.py": "297c3d7c3d2dddfe63d893a951d03771bee0ece9e8816223847d1cd0bcaeac00",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(relative):
    path = HERE.parent / relative
    if sha(path.read_bytes()) != PINS[relative]:
        raise ValueError("fixed composition input changed: " + relative)
    spec = importlib.util.spec_from_file_location("fixed_" + path.parent.name + "_" + path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


expanded = load("unified_autograd/expanded.py")
PINS.update(expanded.PINS)


def expand(parent854):
    original, expansion, _ = expanded.expand(parent854)
    addition = load("opt_in_f32_add_bits/project.py")
    incoming = load("opt_in_f32_incoming_bits/project.py")
    add_source = addition.project(original)
    result = incoming.project(add_source)
    add_report = addition.verify(original, add_source)
    incoming_report = incoming.verify(add_source, result)
    if sha(result) != FIXED:
        raise ValueError("the complete fixed858 source identity differs")
    utility = load("unified_round_arg/compose.py")
    base, before, final = map(utility.bodies, (parent854, original, result))
    corrections = {b"scalar_binary", b"incoming_merge_edge"}
    if utility.changed(before, final) != (corrections, set()):
        raise ValueError("F32 corrections changed an undeclared function")
    inverse = result
    for name in sorted(corrections):
        inverse = expanded.replace(inverse, final[name], before[name])
    if inverse != original:
        raise ValueError("F32 corrections failed their complete-source inverse")
    changed = expanded.CHANGED | corrections
    if utility.changed(base, final) != (changed, expanded.ADDED):
        raise ValueError("fixed858 function inventory differs")
    pre_f64 = expanded.replace(result, final[b"opt_in_f64_unary"], base[b"opt_in_f64_unary"])
    f64 = load("opt_in_f64_unary_strided/project.py")
    f64_report = f64.source_report(pre_f64, result, composed=True)
    if f64.transform(pre_f64) != result:
        raise ValueError("fixed858 F64 predecessor does not reproduce the candidate")
    report = {
        "schema": "heptatorch.unified-fixed-autograd-source.v1",
        "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "native_executed": False,
        "parent_source_sha256": BASE854, "base_source_sha256": BASE854,
        "expanded_source_sha256": sha(original), "add_source_sha256": sha(add_source),
        "source_sha256": sha(result), "pre_f64_source_sha256": sha(pre_f64),
        "functions": len(final), "changed_functions": [name.decode() for name in sorted(changed)],
        "added_functions": [name.decode() for name in sorted(expanded.ADDED)],
        "function_sha256": {name.decode(): sha(final[name]) for name in sorted(changed | expanded.ADDED)},
        "exact_inverse_to_expanded858_verified": True,
        "exact_inverse_to_common854_verified": expansion["exact_inverse_to_common854_verified"],
        "exact_inverse_to_pre_f64_verified": True,
        "all_845_unrelated_parent_functions_unchanged": len(base) - len(changed) == 845,
        "global_addf_unchanged": base[b"addf"] == final[b"addf"],
        "incoming_gadd_unchanged": base[b"incoming_gadd"] == final[b"incoming_gadd"],
        "graph_operations": expansion["graph_operations"], "expanded_component": expansion,
        "add_correction": add_report, "incoming_correction": incoming_report,
        "f64_component": f64_report, "component_pins": PINS,
        "canonical_credit": False, "full_pytorch_rewrite_complete": False,
    }
    return result, report, pre_f64


def compose(parent848):
    if sha(parent848) != PARENT:
        raise ValueError("the fixed preserving-profile848 source is required")
    parent854, base_report = load("unified_autograd/compose.py").compose(parent848)
    source, report, _ = expand(parent854)
    report.update(parent_source_sha256=PARENT, parent848_source_sha256=PARENT,
                  round_parent_source_sha256=base_report["round_parent_source_sha256"],
                  base854_report=base_report)
    return source, report


def verify(parent854, candidate):
    source, report, _ = expand(parent854)
    if source != candidate:
        raise ValueError("candidate differs from the full common854-to-fixed858 composition")
    return report


def source_report(parent848, candidate):
    source, report = compose(parent848)
    if source != candidate:
        raise ValueError("candidate differs from the full common848-to-fixed858 composition")
    return report


def write_source(path, source, report, expected=None, pre_f64=False):
    path.mkdir(parents=True, exist_ok=False)
    aggregate = path / "aggregate.hepta"
    aggregate.write_bytes(source)
    (path / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "expanded858-f32-incoming-bits" + ("-pre-f64" if pre_f64 else ""),
               "--prefix", "expandedincoming", "--output", str(path / "source")]
    if expected:
        command += ["--expected-build", str(expected)]
    subprocess.run(command, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    parser.add_argument("--pre-f64-output", type=Path)
    parser.add_argument("--expected-pre-f64-build", type=Path)
    a = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    parent = a.parent_source.read_bytes()
    source, report = compose(parent)
    write_source(a.output, source, report, a.expected_build)
    if a.pre_f64_output:
        base, _ = load("unified_autograd/compose.py").compose(parent)
        final, _, pre_f64 = expand(base)
        if final != source:
            raise ValueError("fixed composition changed during partitioning")
        pre_report = {"schema": "heptatorch.unified-fixed-autograd-pref64-source.v1",
                      "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "native_executed": False,
                      "source_sha256": sha(pre_f64), "final_source_sha256": sha(final),
                      "functions": 858, "stage": "before_strided_f64_unary",
                      "final_successor_projection": report, "canonical_credit": False}
        write_source(a.pre_f64_output, pre_f64, pre_report, a.expected_pre_f64_build, True)
    elif a.expected_pre_f64_build:
        raise ValueError("--expected-pre-f64-build requires --pre-f64-output")
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "pre_f64_source_sha256", "functions")}, sort_keys=True))


if __name__ == "__main__":
    main()
