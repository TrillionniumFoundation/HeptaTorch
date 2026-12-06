#!/usr/bin/env python3
"""Add native RNE binary64 square root to the public tensor interface."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
NEW_NAMES = {"f64_sqrt_previous_unary", "native_f64_sqrt", "native_f64_sqrt_word"}
DEPENDENCIES = {'typed_store', 'terror', 'valid', 'pack64', 'typed_descriptor', 'tget', 'taddr', 'dptr', 'tensor_dtype', 'integer_pointwise_layout', 'shrjam', 'getw'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def bodies(raw):
    result = {}
    for match in re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw, re.M):
        name = match[1].decode()
        need(name not in result, "duplicate HIA function: " + name)
        end = raw.index(b"\nend\n", match.start()) + 5
        result[name] = raw[match.start():end]
    return result


def apply_extension(parent):
    """Compose with independent extensions when native dependencies are identical."""
    before = bodies(parent)
    contract = json.loads((HERE / "source-contract.json").read_bytes())
    need(set(contract["native_dependencies"]) == DEPENDENCIES, "F64 sqrt dependency inventory changed")
    need(set(contract["kernel_files"]) == {"unary.hepta", "sqrt_tensor.hepta", "sqrt_word.hepta"}, "F64 sqrt source inventory changed")
    for name, digest in contract["native_dependencies"].items():
        need(name in before and sha(before[name]) == digest,
             "F64 sqrt dependency changed: " + name)
    need("unary" in before and not (before.keys() & NEW_NAMES),
         "expected an unprojected unary dispatcher")
    sources = {}
    for name, digest in contract["kernel_files"].items():
        raw = (HERE / name).read_bytes()
        need(sha(raw) == digest, "F64 sqrt source differs: " + name)
        sources[name] = raw
    legacy = (HERE.parents[2] / "tools/dtype-f64/f64.hepta").read_bytes()
    legacy_word = bodies(legacy)["sqrt64"]
    need(sha(legacy_word) == contract["legacy_sqrt64_sha256"], "legacy RNE helper differs")
    old_nan = b'  branch v4 b1() b2(v0,v2)\nblock b1()\n  v9:u64 = const() {"value":9221120237041090560}\n  ret(v9)\n'
    new_nan = b'  branch v4 b1(v0) b2(v0,v2)\nblock b1(nan_input:u64)\n  quiet_bit:u64 = const() {"value":2251799813685248}\n  quiet_nan:u64 = bit.or(nan_input,quiet_bit)\n  ret(quiet_nan)\n'
    need(legacy_word.count(old_nan) == 1, "legacy sqrt NaN envelope differs")
    rewritten = legacy_word.replace(b"fn sqrt64(", b"fn native_f64_sqrt_word(", 1).replace(old_nan, new_nan, 1)
    need(rewritten == sources["sqrt_word.hepta"], "F64 finite sqrt arithmetic must be retained exactly")
    original = before["unary"]
    previous = original.replace(b"fn unary(", b"fn f64_sqrt_previous_unary(", 1)
    need(parent.count(original) == 1, "ambiguous unary dispatcher")
    candidate = parent.replace(original, previous, 1) + sources["unary.hepta"] + sources["sqrt_tensor.hepta"] + sources["sqrt_word.hepta"]
    after = bodies(candidate)
    need(after.keys() == before.keys() | NEW_NAMES, "unexpected function inventory")
    need(all(after[name] == body for name, body in before.items() if name != "unary"),
         "unrelated native function changed")
    suffix = sources["unary.hepta"] + sources["sqrt_tensor.hepta"] + sources["sqrt_word.hepta"]
    inverse = candidate[:-len(suffix)].replace(previous, original, 1)
    need(inverse == parent, "whole-source inverse failed")
    return candidate


def project(parent):
    need(sha(parent) == PARENT, "the exact fixed858 parent is required")
    return apply_extension(parent)


def verify(parent, candidate):
    expected = apply_extension(parent)
    need(candidate == expected, "native source differs from F64 sqrt projection")
    return {"schema": "heptatorch.f64-sqrt-source.v1", "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
            "parent_sha256": sha(parent), "source_sha256": sha(candidate),
            "parent_functions": len(bodies(parent)), "functions": len(bodies(candidate)),
            "new_functions": sorted(NEW_NAMES), "whole_source_inverse_verified": True,
            "native_execution_performed_here": False, "canonical_credit": False,
            "full_pytorch_rewrite_complete": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expected-build", type=Path)
    a = p.parse_args()
    need(not sys.flags.optimize, "assertions must remain enabled")
    parent = a.parent_source.read_bytes()
    candidate = project(parent)
    a.output.mkdir(parents=True, exist_ok=False)
    aggregate = a.output / "aggregate.hepta"
    aggregate.write_bytes(candidate)
    report = verify(parent, candidate)
    (a.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    argv = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
            "--runtime", str(aggregate), "--name", "native-f64-sqrt", "--prefix", "f64sqrt",
            "--output", str(a.output / "source")]
    if a.expected_build:
        argv += ["--expected-build", str(a.expected_build)]
    subprocess.run(argv, check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
