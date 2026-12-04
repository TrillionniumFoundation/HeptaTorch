#!/usr/bin/env python3
"""Extend common854 unary18 to six public dtypes, layouts and F32 AD."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "f5ef75009dc6d83b5af5166315e6bebdf6badd9ab902eb9cfc3bc8ed55090a52"
OPERATION = 18
CHANGED = {"unary"}
ADDED = {"typed_sign_tensor", "typed_sign_word", "typed_sign_float"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def bodies(raw):
    starts = list(re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw))
    result = {m[1].decode(): raw[m.start():raw.index(b"\nend\n", m.start()) + 5] for m in starts}
    if len(result) != len(starts):
        raise ValueError("duplicate native function")
    return result


def project(parent):
    if sha(parent) != PARENT:
        raise ValueError("the exact common854 parent is required")
    old = b"  branch failed failure() round_rne_select(s,operation,input)\n"
    new = b'''  branch failed failure() typed_sign_select(s,operation,input)
block typed_sign_select(ss:mutbuf,so:u64,sx:u64)
  sign_op:u64 = const() {"value":18}
  is_sign:bool = compare.eq(so,sign_op)
  branch is_sign typed_sign_execute(ss,sx) round_rne_select(ss,so,sx)
block typed_sign_execute(se:mutbuf,xe:u64)
  result:u64 = call(se,xe) {"function":"typed_sign_tensor"}
  ret(result)
'''
    before = bodies(parent)
    if parent.count(old) != 1 or not old in before["unary"]:
        raise ValueError("ambiguous unary entry route")
    kernel = (HERE / "sign.hepta").read_bytes()
    if bodies(kernel).keys() != ADDED or before.keys() & ADDED:
        raise ValueError("unexpected sign native function inventory")
    candidate = parent.replace(old, new, 1) + kernel
    after = bodies(candidate)
    if {name for name in before if before[name] != after[name]} != CHANGED:
        raise ValueError("unexpected native function change")
    if candidate[:-len(kernel)].replace(new, old, 1) != parent:
        raise ValueError("typed sign inverse failed")
    return candidate


def verify(parent, candidate):
    if project(parent) != candidate:
        raise ValueError("candidate is not this exact native sign extension")
    return {"schema": "heptatorch.typed-sign-source.v1", "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
            "parent_sha256": sha(parent), "source_sha256": sha(candidate),
            "projector_sha256": sha(Path(__file__).read_bytes()),
            "kernel_sha256": sha((HERE / "sign.hepta").read_bytes()),
            "unary_operation": OPERATION, "dtypes": [0, 1, 2, 4, 5, 6],
            "changed_functions": sorted(CHANGED), "added_functions": sorted(ADDED),
            "functions": len(bodies(candidate)), "exact_inverse_verified": True,
            "f32_gradient_operation": 52, "other_parent_bodies_unchanged": True,
            "native_executed": False, "full_pytorch_rewrite_complete": False,
            "canonical_credit": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--expected-build", type=Path)
    a = parser.parse_args()
    parent = a.parent_source.read_bytes()
    candidate = project(parent)
    report = verify(parent, candidate)
    a.output.mkdir(parents=True, exist_ok=False)
    aggregate = a.output / "aggregate.hepta"
    aggregate.write_bytes(candidate)
    (a.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "typed-sign", "--prefix", "sign",
               "--output", str(a.output / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
