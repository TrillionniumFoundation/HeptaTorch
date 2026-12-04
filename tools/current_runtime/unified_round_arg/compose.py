#!/usr/bin/env python3
"""Compose independently pinned round and floating-arg extensions on exact848."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "7c694aa22f70e7d9ed4f044fce73ad0e56d730b37fd8a38b3c5a3cd4a8165157"
ROUND_PROJECTOR = "e7b90d99f230b80cfd7ad9a745374381889671e50990e9e4f62ccf6c00a71bf5"
ARG_PROJECTOR = "8e77faa31865e5708cf80b791d4f64f8e1d9eef6fc10e8bfb0d3a95a840cb966"
ARG_SOURCE = "e1ea9cf6f9f1ff2dfbf13bfe39fb9169de4d7895c46b82aebff96c1f270ae692"
ROUND_CHANGED = {b"unary"}
ROUND_ADDED = {b"opt_in_round_rne", b"opt_in_round_rne_word", b"opt_in_round_rne_binary"}
ARG_CHANGED = {b"entry", b"predicate_command", b"opt_in_integral_reduce_axis"}
ARG_ADDED = {b"floating_arg_axis_previous_command", b"opt_in_floating_arg_extrema_word"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name, expected=None):
    if expected is not None and sha(path.read_bytes()) != expected:
        raise ValueError("component source digest mismatch: " + str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def bodies(source):
    matches = list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z_0-9]*)\(", source, re.M))
    result = {match[1]: source[match.start():source.index(b"\nend\n", match.start()) + 5] for match in matches}
    if len(result) != len(matches):
        raise ValueError("duplicate native function")
    return result


def changed(parent, successor):
    if not parent.keys() <= successor.keys():
        raise ValueError("component removed a predecessor function")
    return {name for name in parent if parent[name] != successor[name]}, successor.keys() - parent.keys()


def compose(parent):
    if sha(parent) != PARENT:
        raise ValueError("the exact848 preserving-profile source is required")
    runtime = HERE.parent
    rounded = load(runtime / "opt_in_round_rne/project.py", "combined_round", ROUND_PROJECTOR)
    indexed = load(runtime / "opt_in_floating_arg_axis/project.py", "combined_arg", ARG_PROJECTOR)
    utility = indexed.utilities()
    round_source = rounded.project(parent)
    # Invoke the original pinned transformation and independently check its
    # complete historical source identity and every native function below.
    arg_source, _, _ = indexed.compose(parent, indexed.source_contract(), utility)
    if sha(arg_source) != ARG_SOURCE:
        raise ValueError("original arg transformation did not reproduce its historical source")
    parent_bodies, round_bodies, arg_bodies = map(bodies, (parent, round_source, arg_source))
    round_changed, round_added = changed(parent_bodies, round_bodies)
    arg_changed, arg_added = changed(parent_bodies, arg_bodies)
    if (round_changed, round_added) != (ROUND_CHANGED, ROUND_ADDED):
        raise ValueError("round component changed unexpected functions")
    if (arg_changed, arg_added) != (ARG_CHANGED, ARG_ADDED):
        raise ValueError("arg component changed unexpected functions")
    if (round_changed | round_added) & (arg_changed | arg_added):
        raise ValueError("native component function conflict")
    result = arg_source
    for name in sorted(round_changed):
        result = result.replace(parent_bodies[name], round_bodies[name], 1)
    kernel = (runtime / "opt_in_round_rne/round.hepta").read_bytes()
    if utility.names(kernel) != ROUND_ADDED:
        raise ValueError("unexpected round kernel function set")
    result += kernel
    # Recover the exact historical arg source, not only its function mapping.
    inverse_arg = result[:-len(kernel)]
    for name in sorted(round_changed):
        inverse_arg = inverse_arg.replace(round_bodies[name], parent_bodies[name], 1)
    if inverse_arg != arg_source:
        raise ValueError("combined inverse did not recover exact arg source")
    result_bodies = bodies(result)
    if result_bodies.keys() != parent_bodies.keys() | ROUND_ADDED | ARG_ADDED:
        raise ValueError("combined function inventory mismatch")
    expected_bodies = {}
    for name in sorted(result_bodies):
        body = (round_bodies if name in ROUND_CHANGED | ROUND_ADDED else arg_bodies)[name]
        if result_bodies[name] != body:
            raise ValueError("combined function differs: " + name.decode())
        expected_bodies[name.decode()] = sha(body)
    unchanged = parent_bodies.keys() - ROUND_CHANGED - ARG_CHANGED
    if not all(parent_bodies[name] == result_bodies[name] for name in unchanged):
        raise ValueError("unrelated predecessor function changed")
    detail = {
        "schema": "heptatorch.unified-round-arg-source.v1", "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
        "parent_source_sha256": PARENT, "round_source_sha256": sha(round_source),
        "floating_arg_source_sha256": sha(arg_source), "source_sha256": sha(result),
        "functions": len(expected_bodies), "parent_functions": len(parent_bodies),
        "round_changed": [x.decode() for x in sorted(ROUND_CHANGED)],
        "round_added": [x.decode() for x in sorted(ROUND_ADDED)],
        "floating_arg_changed": [x.decode() for x in sorted(ARG_CHANGED)],
        "floating_arg_added": [x.decode() for x in sorted(ARG_ADDED)],
        "disjoint_component_changes": True, "exact_arg_inverse_verified": True,
        "all_other_parent_function_bodies_unchanged": True,
        "round_projector_sha256": ROUND_PROJECTOR, "floating_arg_projector_sha256": ARG_PROJECTOR,
        "function_sha256": expected_bodies, "native_executed": False, "canonical_credit": False,
        "whole_pytorch_rewrite_complete": False,
    }
    return result, detail


def source_report(parent, candidate):
    result, detail = compose(parent)
    if candidate != result:
        raise ValueError("candidate is not the exact combined projection")
    return detail


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    a = parser.parse_args()
    assert not sys.flags.optimize
    raw, report = compose(a.parent_source.read_bytes())
    a.output.mkdir(parents=True, exist_ok=False)
    (a.output / "aggregate.hepta").write_bytes(raw)
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(a.output / "aggregate.hepta"), "--name", "unified-round-floating-arg",
               "--prefix", "roundarg", "--output", str(a.output / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)
    (a.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in report.items() if key != "function_sha256"}, sort_keys=True))


if __name__ == "__main__":
    main()
