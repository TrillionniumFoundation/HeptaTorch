#!/usr/bin/env python3
"""Exact native F32 exceptional-word correction, recovered after host restart."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "334716a54a0a2cb0cdea74072648893372e59318cb0dd56aa84457d832be25d4"
FUNCTION = "incoming_merge_edge"
PARENT_FUNCTION = "9acb899b8881fdb5fd1ae7047bfc34cec0585497abe0db019df3e203f8cd2c8d"
HELPER = "b9d272f526920879e66970641f60cfcc0fc1d71aaf3c285e2781a5a909c6a436"
SCHEMA = "heptatorch.f32-incoming-bits-source.v1"
NAME = "expanded858-f32-incoming-bits"
PREFIX = "expandedincoming"
STRICT_TRANSFORM = False
BEFORE = "  v142:u64 = call(v141,v126) {\"function\":\"addf\"}\n".encode()
AFTER = "  v142:u64 = call(v141,v126) {\"function\":\"scalar_add_preserving_bits\"}\n".encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def body(raw, name):
    sites = list(re.finditer(rb"(?m)^fn " + name.encode() + rb"\(", raw))
    if len(sites) != 1:
        raise ValueError("ambiguous native function: " + name)
    start = sites[0].start()
    return raw[start:raw.index(b"\nend\n", start) + 5]


def transform(parent):
    if STRICT_TRANSFORM and sha(parent) != PARENT:
        raise ValueError("the exact expanded858 source is required")
    old = body(parent, FUNCTION)
    if sha(old) != PARENT_FUNCTION or old.count(BEFORE) != 1 or AFTER in old:
        raise ValueError("unexpected native predecessor")
    if sha(body(parent, "scalar_add_preserving_bits")) != HELPER:
        raise ValueError("exceptional-word addition helper changed")
    new = old.replace(BEFORE, AFTER, 1)
    candidate = parent.replace(old, new, 1)
    if candidate.replace(new, old, 1) != parent:
        raise ValueError("full-source inverse failed")
    return candidate


def project(parent):
    if sha(parent) != PARENT:
        raise ValueError("the exact component predecessor is required")
    return transform(parent)


def verify(parent, candidate):
    if candidate != project(parent):
        raise ValueError("candidate differs from exact correction")
    return {"schema": SCHEMA, "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
            "native_executed": False, "parent_source_sha256": sha(parent), "source_sha256": sha(candidate),
            "changed_functions": [FUNCTION], "added_functions": [],
            "parent_function_sha256": PARENT_FUNCTION,
            "function_sha256": sha(body(candidate, FUNCTION)),
            "preserving_add_helper_sha256": HELPER,
            "one_exact_call_target_changed": True, "exact_inverse_verified": True,
            "global_addf_unchanged": body(parent, "addf") == body(candidate, "addf"),
            "all_other_source_bytes_unchanged": True, "canonical_credit": False,
            "full_add_declaration_complete": False, "full_autograd_declaration_complete": False,
            "full_pytorch_rewrite_complete": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expected-build", type=Path)
    a = p.parse_args()
    assert not sys.flags.optimize
    parent = a.parent_source.read_bytes()
    source = project(parent)
    a.output.mkdir(parents=True, exist_ok=False)
    aggregate = a.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    (a.output / "projection.json").write_text(json.dumps(verify(parent, source), indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", NAME,
               "--prefix", PREFIX, "--output", str(a.output / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
