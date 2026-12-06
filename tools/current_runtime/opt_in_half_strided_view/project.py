#!/usr/bin/env python3
"""Project native F16/BF16 strided aliases with full-width empty offsets."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
CHANGED = {"to_command", "to_strided_view", "public_f64_empty_strided_view", "so_tensor_live"}
ADDED = {"native_half_empty_byte_offset_live", "native_float_empty_byte_offset_live"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(condition, message):
    if not condition:
        raise ValueError(message)


def bodies(raw):
    result = {}
    for match in re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw):
        name = match[1].decode()
        need(name not in result, "duplicate HIA function: " + name)
        result[name] = raw[match.start():raw.index(b"\nend\n", match.start()) + 5]
    return result


def empty_parent():
    path = HERE.parent / "opt_in_empty_f32_view/project.py"
    spec = importlib.util.spec_from_file_location("half_view_empty_parent", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def apply_extension(parent):
    """Keep independent operators when all alias and ownership dependencies match."""
    before = bodies(parent)
    contract = json.loads((HERE / "source-contract.json").read_bytes())
    need(set(contract["parent_function_sha256"]) == CHANGED, "incorrect replacement inventory")
    need(set(contract["native_function_sha256"]) == CHANGED, "incorrect native inventory")
    need(not (before.keys() & ADDED), "Half view helpers already exist")
    for name, digest in contract["unchanged_dependencies_sha256"].items():
        need(name in before and sha(before[name]) == digest, "Half view dependency differs: " + name)
    result, replacements = parent, []
    for name in sorted(CHANGED):
        old = before[name]
        new = (HERE / (name + ".hepta")).read_bytes()
        need(sha(old) == contract["parent_function_sha256"][name], "Half view predecessor differs: " + name)
        need(sha(new) == contract["native_function_sha256"][name], "Half view source differs: " + name)
        need(bodies(new) == {name: new}, "replacement must be exactly one native function")
        need(result.count(old) == 1, "ambiguous native replacement")
        result = result.replace(old, new, 1)
        replacements.append((old, new))
    helper = (HERE / "offset_live.hepta").read_bytes()
    need(sha(helper) == contract["helper_sha256"], "Half view offset helper differs")
    need(set(bodies(helper)) == ADDED, "unexpected Half view helper inventory")
    candidate = result + helper
    inverse = candidate[:-len(helper)]
    for old, new in replacements:
        need(inverse.count(new) == 1, "ambiguous Half view inverse")
        inverse = inverse.replace(new, old, 1)
    need(inverse == parent, "complete Half view source inverse failed")
    after = bodies(candidate)
    need(after.keys() == before.keys() | ADDED, "Half view function inventory changed")
    need({name for name in before if before[name] != after[name]} == CHANGED,
         "unrelated native functions changed")
    return candidate


def project(parent):
    return apply_extension(empty_parent().project(parent))


def verify(parent, candidate):
    previous = empty_parent().project(parent)
    need(candidate == apply_extension(previous), "complete Half view projection differs")
    return {"schema": "heptatorch.half-strided-view-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "parent_sha256": sha(parent),
            "empty_view_parent_sha256": sha(previous), "source_sha256": sha(candidate),
            "functions": len(bodies(candidate)), "changed_functions": sorted(CHANGED),
            "added_functions": sorted(ADDED), "whole_source_inverse_verified": True,
            "wire_operation": 111, "dtypes": [5, 6], "rank": [0, 4],
            "ordinary_half_byte_offset_limit": (1 << 62) - 1,
            "maximum_empty_element_offset": (1 << 63) - 1,
            "native_executed": False, "canonical_credit": False,
            "full_pytorch_rewrite_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    need(not sys.flags.optimize, "assertions must remain enabled")
    parent = args.parent_source.read_bytes()
    source = project(parent)
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    report = verify(parent, source)
    (args.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-half-strided-view", "--prefix", "halfview",
               "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
