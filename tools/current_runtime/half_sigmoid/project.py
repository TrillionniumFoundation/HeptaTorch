#!/usr/bin/env python3
"""Compose native Half sigmoid for every admitted rank-four direct strided layout."""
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
NEW_NAMES = {"half_sigmoid_previous_unary", "native_half_sigmoid", "native_half_sigmoid_word"}
DEPENDENCIES = {
    'addf',
    'dist_probability_stride',
    'divf',
    'dptr',
    'dtype_width',
    'expf',
    'fromu',
    'getw',
    'half_mul_cast',
    'half_mul_inner_extent',
    'half_mul_nan_word',
    'half_mul_to_f32',
    'half_narrow_bf16',
    'half_widen_bf16',
    'integer_pointwise_layout',
    'ltf',
    'mulf',
    'native_float_empty_byte_offset_live',
    'native_half_empty_byte_offset_live',
    'negf',
    'packf',
    'public_f64_empty_strided_view',
    'round_magnitude',
    'scalar_previous_typed_descriptor',
    'scale2f',
    'shrjam',
    'so_tensor_live',
    'subf',
    'taddr',
    'tensor_dtype',
    'terror',
    'tget',
    'to_command',
    'to_strided_view',
    'typed_descriptor',
    'typed_store',
    'valid',
    'widen32',
    'widen_f16',
    'wrapped_f64_to_f32',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def bodies(raw):
    result = {}
    for match in re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw, re.M):
        name = match[1].decode()
        need(name not in result, "duplicate native function: " + name)
        result[name] = raw[match.start():raw.index(b"\nend\n", match.start()) + 5]
    return result


def contract():
    value = json.loads((HERE / "source-contract.json").read_bytes())
    need(value["parent_sha256"] == PARENT, "fixed parent identity changed")
    need(set(value["native_dependencies"]) == DEPENDENCIES, "native dependency inventory changed")
    need(set(value["kernel_files"]) == {"sigmoid.hepta", "unary.hepta"}, "kernel inventory changed")
    return value


def load(relative):
    path = RUNTIME / relative
    expected = contract()["inputs"][relative]
    need(path.is_file() and not path.is_symlink() and sha(path.read_bytes()) == expected,
         "composition input differs: " + relative)
    spec = importlib.util.spec_from_file_location("half_sigmoid_" + relative.replace("/", "_"), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def predecessor(parent):
    """Rebuild actual pre-sigmoid native runtime with direct Half constructors."""
    need(not sys.flags.optimize and sha(parent) == PARENT, "unoptimized Python and fixed858 required")
    for name, digest in contract()["inputs"].items():
        need(sha((RUNTIME / name).read_bytes()) == digest, "composition input differs: " + name)
    source = parent
    for name in ("opt_in_empty_f32_view", "opt_in_half_strided_view"):
        source = load(name + "/project.py").apply_extension(source)
    return source


def apply_extension(parent):
    """Preserve all other operators while replacing only the public Half sigmoid route."""
    need(not sys.flags.optimize, "assertions must remain enabled")
    before, specification = bodies(parent), contract()
    for name, digest in specification["native_dependencies"].items():
        need(name in before and sha(before[name]) == digest, "Half sigmoid dependency differs: " + name)
    need("unary" in before and not (before.keys() & NEW_NAMES), "unprojected unary dispatcher required")
    kernels = {}
    for name, digest in specification["kernel_files"].items():
        kernels[name] = (HERE / name).read_bytes()
        need(sha(kernels[name]) == digest, "Half sigmoid kernel differs: " + name)
    old = before["unary"]
    saved = old.replace(b"fn unary(", b"fn half_sigmoid_previous_unary(", 1)
    need(parent.count(old) == 1, "ambiguous unary dispatcher")
    suffix = kernels["unary.hepta"] + kernels["sigmoid.hepta"]
    candidate = parent.replace(old, saved, 1) + suffix
    after = bodies(candidate)
    need(after.keys() == before.keys() | NEW_NAMES, "native function inventory changed")
    need(all(after[name] == raw for name, raw in before.items() if name != "unary"),
         "unrelated native function changed")
    need(candidate[:-len(suffix)].replace(saved, old, 1) == parent, "complete source inverse differs")
    return candidate


def project(parent):
    return apply_extension(predecessor(parent))


def verify(parent, candidate, old=False):
    previous = predecessor(parent)
    need(candidate == (previous if old else apply_extension(previous)), "complete Half sigmoid source differs")
    return {"schema": "heptatorch.half-sigmoid-source.v1", "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
            "parent_sha256": sha(parent), "source_sha256": sha(candidate),
            "predecessor_sha256": sha(previous), "functions": len(bodies(candidate)),
            "native_execution_performed": False, "whole_source_inverse_verified": not old,
            "dtypes": [5, 6], "rank": [0, 4], "operation": 14, "maximum_dimension": 262144, "maximum_nonempty_elements": 16777216,
            "canonical_credit": False, "full_pytorch_rewrite_complete": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expected-build", type=Path)
    p.add_argument("--predecessor", action="store_true")
    a = p.parse_args()
    parent = a.parent_source.read_bytes()
    source = predecessor(parent) if a.predecessor else project(parent)
    report = verify(parent, source, a.predecessor)
    a.output.mkdir(parents=True, exist_ok=False)
    aggregate = a.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    (a.output / "projection.json").write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-half-sigmoid",
               "--prefix", "halfsigmoid", "--output", str(a.output / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
