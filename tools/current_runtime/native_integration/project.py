#!/usr/bin/env python3
"""Compose independently implemented native extensions without changing their kernels."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import types

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
HALF_TRANSPOSE = "ebd6c04de46c99d73817102416341bb5af40acfff7296c9aed542ebec3f979d5"
UNARY_FUNCTIONS = {"opt_in_round_f32", "opt_in_sign_f32"}
SQUARE_FUNCTIONS = {"opt_in_square_f32", "opt_in_square_f32_backward"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def pins():
    return json.loads((HERE / "input-pins.json").read_bytes())


def pinned(relative):
    path = RUNTIME / relative
    need(path.is_file() and not path.is_symlink(), "regular component input required: " + relative)
    raw = path.read_bytes()
    need(sha(raw) == pins()[relative], "native integration dependency changed: " + relative)
    return raw


def load(relative):
    path = RUNTIME / relative
    raw = pinned(relative)
    module = types.ModuleType("native_integration_" + relative.replace("/", "_").replace(".", "_"))
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def extend_half(half_source, include_half_operations=True):
    """Apply each exact extension to the complete transposed-Half predecessor."""
    need(sha(half_source) == HALF_TRANSPOSE, "the exact transposed-half source is required")
    unary = load("opt_in_unary_strided/project.py")
    result = unary.apply_extension(half_source)
    before, after = unary.bodies(half_source), unary.bodies(result)
    need(before.keys() == after.keys(), "integration changed the function inventory")
    changed = {name for name in before if before[name] != after[name]}
    need(changed == UNARY_FUNCTIONS, "unexpected integrated function changes")
    inverse = result
    for name in sorted(changed):
        need(inverse.count(after[name]) == 1, "ambiguous integrated source inverse")
        inverse = inverse.replace(after[name], before[name], 1)
    need(inverse == half_source, "complete integrated source inverse differs")
    # The square projector verifies every predecessor and dependency body,
    # proves its full-source inverse, then adds the exact native gradient
    # iteration helpers.  Its arithmetic and observers remain independent.
    square = load("opt_in_square_strided/project.py").apply_extension(result)
    reciprocal = load("opt_in_reciprocal_autograd/project.py").apply_extension(square)
    if not include_half_operations:
        return reciprocal
    rounded = load("opt_in_half_rounding/project.py").apply_extension(reciprocal)
    signed = load("opt_in_half_sign/project.py").apply_extension(rounded)
    empty = load("opt_in_empty_f32_view/project.py").apply_extension(signed)
    squared = load("opt_in_half_square/project.py").apply_extension(empty)
    reciprocal_half = load("opt_in_half_reciprocal/project.py").apply_extension(squared)
    return load("half_sqrt/project.py").apply_extension(reciprocal_half)


def from_half_rank2(rank2_source):
    """Strict source-admission successor for the unchanged transpose observer."""
    return extend_half(load("opt_in_half_abs_transpose/project.py").project(rank2_source))


def from_half_scalar(scalar_source):
    """Require the original scalar source before applying the two later Half steps."""
    rank2 = load("opt_in_half_abs_rank2/project.py").project(scalar_source)
    return from_half_rank2(rank2)


def from_sign_frac(sign_source):
    """Require the original sign/frac source before applying all Half steps."""
    scalar = load("opt_in_half_abs_avx2/project.py").project(sign_source)
    return from_half_scalar(scalar)


def compose(parent):
    need(sha(parent) == PARENT, "the complete fixed858 parent is required")
    for relative in pins():
        pinned(relative)
    sign = load("opt_in_sign_frac_autograd/project.py").project(parent)
    scalar = load("opt_in_half_abs_avx2/project.py").project(sign)
    rank2 = load("opt_in_half_abs_rank2/project.py").project(scalar)
    transpose = load("opt_in_half_abs_transpose/project.py").project(rank2)
    candidate = extend_half(transpose)
    return candidate, {"sign-frac": sign, "half-scalar": scalar,
                       "half-rank2": rank2, "half-transpose": transpose,
                       "unary": load("opt_in_unary_strided/project.py").project(parent),
                       "before-half-operations": extend_half(transpose, include_half_operations=False)}


def project(parent):
    return compose(parent)[0]


def verify(parent, candidate):
    expected, stages = compose(parent)
    need(candidate == expected, "candidate differs from the complete native composition")
    unary = load("opt_in_unary_strided/project.py")
    before, after = unary.bodies(stages["half-transpose"]), unary.bodies(candidate)
    need(before.keys() <= after.keys(), "integration removed a predecessor function")
    changed = {name for name in before if before[name] != after[name]}
    reciprocal = load("opt_in_reciprocal_autograd/project.py")
    empty = load("opt_in_empty_f32_view/project.py")
    need(changed == UNARY_FUNCTIONS | SQUARE_FUNCTIONS | reciprocal.CHANGED | {"unary"} | empty.FUNCTIONS,
         "unexpected complete integrated function changes")
    return {"schema": "heptatorch.native-integration-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "parent_sha256": sha(parent),
            "source_sha256": sha(candidate), "functions": len(after),
            "stage_sha256": {name: sha(raw) for name, raw in stages.items()},
            "components": ["sign-frac-and-integral", "half-abs-avx2",
                           "half-abs-rank2", "half-abs-transpose", "f32-unary-strided",
                           "f32-square-strided", "native-gradient-layout", "f32-reciprocal-autograd",
                           "half-rounding", "half-sign", "empty-f32-view", "half-square",
                           "half-reciprocal", "half-sqrt"],
            "changed_half_candidate_functions": sorted(changed),
            "added_functions": sorted(after.keys() - before.keys()),
            "unchanged_half_candidate_functions": sum(before[name] == after[name] for name in before),
            "whole_source_inverse_verified": True, "input_pins": pins(),
            "native_executed": False, "canonical_credit": False,
            "full_pytorch_rewrite_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    a = parser.parse_args()
    need(not sys.flags.optimize, "assertions must remain enabled")
    parent = a.parent_source.read_bytes()
    source, stages = compose(parent)
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "stages").mkdir()
    for name, raw in stages.items():
        (a.output / "stages" / (name + ".hepta")).write_bytes(raw)
    aggregate = a.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    report = verify(parent, source)
    (a.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
               "--runtime", str(aggregate), "--name", "integrated-unary-half-native",
               "--prefix", "integrated", "--output", str(a.output / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps({key: report[key] for key in ("status", "source_sha256", "functions")}))


if __name__ == "__main__":
    main()
