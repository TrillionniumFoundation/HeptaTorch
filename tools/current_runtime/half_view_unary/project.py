#!/usr/bin/env python3
"""Repair three unary iterator extents while retaining their complete native semantics."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
CHANGED = {"half_neg_tensor", "typed_relu_tensor", "opt_in_half_round"}
DEPENDENCIES = {
    "dist_probability_stride", "dptr", "dtype_width", "getw", "half_mul_cast",
    "half_mul_inner_extent", "half_mul_nan_word", "half_mul_to_f32", "half_neg_value",
    "integer_pointwise_layout", "opt_in_round_or_frac_f32_word", "taddr",
    "tensor_dtype", "terror", "tget", "typed_descriptor", "typed_relu_value", "typed_store",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(relative):
    spec = importlib.util.spec_from_file_location("half_view_unary_" + relative.replace("/", "_"), RUNTIME / relative)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def bodies(raw):
    result = {}
    for match in re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw, re.M):
        name = match[1].decode()
        if name in result:
            raise ValueError("duplicate native function: " + name)
        result[name] = raw[match.start():raw.index(b"\nend\n", match.start()) + 5]
    return result


def contract():
    value = json.loads((HERE / "source-contract.json").read_bytes())
    if set(value["original_functions"]) != CHANGED or set(value["replacement_functions"]) != CHANGED:
        raise ValueError("unexpected unary repair inventory")
    if set(value["native_dependencies"]) != DEPENDENCIES:
        raise ValueError("unexpected unary repair dependency inventory")
    return value


def unfixed(parent, rounding=True):
    if sys.flags.optimize or sha(parent) != PARENT:
        raise ValueError("unoptimized Python and the exact fixed858 parent are required")
    specification = contract()
    for relative, digest in specification["inputs"].items():
        if sha((RUNTIME / relative).read_bytes()) != digest:
            raise ValueError("composition input differs: " + relative)
    result = load("opt_in_half_strided_view/project.py").project(parent)
    result = load("opt_in_half_square/project.py").apply_extension(result)
    result = load("opt_in_half_reciprocal/project.py").apply_extension(result)
    if rounding:
        result = load("opt_in_half_rounding/project.py").apply_extension(result)
    return result


def apply_extension(parent):
    """Use output strides for the independent contiguous unary iterator operand."""
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    specification = contract()
    before = bodies(parent)
    for name, digest in specification["native_dependencies"].items():
        if sha(before.get(name, b"")) != digest:
            raise ValueError("unary repair native dependency differs: " + name)
    replacements = []
    candidate = parent
    for name in sorted(CHANGED):
        old = before.get(name, b"")
        new = (HERE / (name + ".hepta")).read_bytes()
        if (sha(old) != specification["original_functions"][name] or
                sha(new) != specification["replacement_functions"][name]):
            raise ValueError("unary repair predecessor or replacement differs: " + name)
        if name == "opt_in_half_round":
            old_call = b'  inner:u64 = call(ss,ys,xs,xs,zeros) {"function":"half_mul_inner_extent"}\n'
            new_call = b'  inner:u64 = call(ss,ys,xs,ys,zeros) {"function":"half_mul_inner_extent"}\n'
        else:
            old_call = b'  inner7:u64 = call(s7,y7,x7,x7,zero7) {"function":"half_mul_inner_extent"}\n'
            new_call = b'  inner7:u64 = call(s7,y7,x7,y7,zero7) {"function":"half_mul_inner_extent"}\n'
        if old.count(old_call) != 1 or old.replace(old_call, new_call, 1) != new:
            raise ValueError("repair must change exactly one iterator operand: " + name)
        if bodies(new) != {name: new} or candidate.count(old) != 1:
            raise ValueError("unary repair body boundary differs: " + name)
        candidate = candidate.replace(old, new, 1)
        replacements.append((old, new))
    after = bodies(candidate)
    if after.keys() != before.keys() or {name for name in before if after[name] != before[name]} != CHANGED:
        raise ValueError("unrelated native function changed")
    inverse = candidate
    for old, new in replacements:
        if inverse.count(new) != 1:
            raise ValueError("ambiguous source inverse")
        inverse = inverse.replace(new, old, 1)
    if inverse != parent:
        raise ValueError("whole source inverse differs")
    return candidate


def project(parent):
    return apply_extension(unfixed(parent))


def verify(parent, candidate, rounding=True, repaired=True):
    if repaired and not rounding:
        raise ValueError("the three-kernel unary repair requires Half rounding")
    expected = project(parent) if repaired else unfixed(parent, rounding)
    if expected != candidate:
        raise ValueError("whole-source Half view unary projection differs")
    functions = len(bodies(candidate))
    if functions != (870 if rounding else 869):
        raise ValueError("unexpected Half view unary function inventory")
    return {"schema": "heptatorch.half-view-unary-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "source_sha256": sha(candidate),
            "parent_sha256": sha(parent), "functions": functions,
            "rounding_included": rounding, "whole_source_projection_checked": True,
            "repaired": repaired, "changed_functions": sorted(CHANGED) if repaired else [],
            "whole_source_inverse_verified": repaired,
            "native_execution_performed": False, "canonical_credit": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expected-build", type=Path)
    p.add_argument("--unfixed", action="store_true")
    a = p.parse_args()
    parent = a.parent_source.read_bytes()
    source = unfixed(parent) if a.unfixed else project(parent)
    a.output.mkdir(parents=True, exist_ok=False)
    aggregate = a.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    report = verify(parent, source, repaired=not a.unfixed)
    (a.output / "projection.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-half-view-unary",
               "--prefix", "halfviewunary", "--output", str(a.output / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
