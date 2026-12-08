#!/usr/bin/env python3
"""Pin AVX2 F32 zero-stride view-gradient reduction geometry; source proof only."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
FUNCTIONS = 933
PARENT = "49f8dfda01aa293461e2d19765868ad1185ff1fc579ea6a0266638ac783320ce"
CHANGED = frozenset({'to_sum_lane3', 'to_sum_value3', 'to_sum_value1', 'to_sum_lane2', 'to_sum_route', 'to_sum_value2', 'to_sum_lane0', 'to_sum_value0', 'to_sum_lane1'})
ADDED = frozenset()

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(ok, message):
    if not ok:
        raise ValueError(message)

def bodies(raw):
    result = {}
    for match in re.finditer(rb"(?m)^fn ([A-Za-z0-9_]+)\(", raw):
        name = match[1].decode("ascii")
        end = raw.index(b"\nend\n", match.start()) + 5
        need(name not in result, "duplicate native function: " + name)
        result[name] = raw[match.start():end]
    return result

def contract():
    return json.loads((HERE / "source-contract.json").read_bytes())

def verify_inputs(repository=None):
    value = contract()
    need(value["parent_sha256"] == PARENT and value["functions"] == FUNCTIONS, "view-gradient parent contract changed")
    need(set(value["changed_functions"]) == CHANGED and not value["added_functions"], "view-gradient function inventory changed")
    path = HERE / "native.hepta"
    need(path.is_file() and not path.is_symlink(), "regular view-gradient HIA input required")
    need(sha(path.read_bytes()) == value["kernel_sha256"], "view-gradient HIA kernel identity changed")
    paths = [HERE / "source-contract.json", path, HERE / "project.py"]
    return {item: item.read_bytes() for item in paths}

def construct(parent):
    verify_inputs()
    value = contract()
    need(sha(parent) == PARENT, "exact phase-fixed933 parent required")
    old = bodies(parent)
    need(len(old) == FUNCTIONS, "complete933-function parent required")
    replacements = bodies((HERE / "native.hepta").read_bytes())
    need(set(replacements) == CHANGED, "exact nine view-gradient replacement functions required")
    for name in CHANGED:
        need(sha(old[name]) == value["parent_functions"][name], "parent native body differs: " + name)
        need(sha(replacements[name]) == value["candidate_functions"][name], "candidate native body differs: " + name)
    source = parent
    for name in sorted(CHANGED):
        need(source.count(old[name]) == 1, "unique full native function required: " + name)
        source = source.replace(old[name], replacements[name], 1)
    new = bodies(source)
    need(new.keys() == old.keys() and len(new) == FUNCTIONS, "view-gradient patch changed function inventory")
    need({name for name in old if old[name] != new[name]} == CHANGED, "unrelated native body changed")
    inverse = source
    for name in sorted(CHANGED):
        need(inverse.count(replacements[name]) == 1, "unique inverse function required: " + name)
        inverse = inverse.replace(replacements[name], old[name], 1)
    need(inverse == parent, "whole-source933-to933 inverse failed")
    return source

def apply_extension(parent):
    source = construct(parent)
    need(sha(source) == contract()["candidate_sha256"], "complete view-gradient candidate identity changed")
    return source

def verify(parent, candidate):
    expected = apply_extension(parent)
    need(candidate == expected, "complete view-gradient source differs")
    value = contract()
    return {"schema": "heptatorch.strided-view-grad-accumulation-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
            "parent_sha256": sha(parent), "predecessor_sha256": sha(parent),
            "source_sha256": sha(candidate), "functions": FUNCTIONS,
            "changed_functions": sorted(CHANGED), "added_functions": [],
            "unchanged_predecessor_functions": FUNCTIONS - len(CHANGED),
            "whole_source_inverse_verified": True,
            "dtype": "F32", "rank": [0, 4], "derivative_order": 1,
            "simd": "fixed pinned Torch AVX2", "vector_lanes": 8,
            "public_sum_and_shared_add_helpers_byte_unchanged": True,
            "kernel_sha256": value["kernel_sha256"],
            "source_contract_sha256": sha((HERE / "source-contract.json").read_bytes()),
            "native_execution_performed": False, "canonical_credit": False,
            "full_pytorch_rewrite_complete": False}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    parent = args.parent_source.read_bytes()
    source = apply_extension(parent)
    report = verify(parent, source)
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    (args.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-strided-view-grad-accumulation",
               "--prefix", "stridedviewgrad", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(report, sort_keys=True))

if __name__ == "__main__":
    main()
