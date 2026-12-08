#!/usr/bin/env python3
"""Add native F16/BF16 log to the complete, source-pinned 898-function runtime."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNTIME = HERE.parent
REPOSITORY = HERE.parents[2]
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
BASE898 = "bfee021ec49bd3032845f04cf5d89176160e9c7b38904bb9520b1b2fbaedbc23"
NEW_NAMES = {"half_log_previous_unary", "native_half_log", "native_half_log_word"}
REPOSITORY_INPUTS = {
    "compatibility/pytorch-oracle-lock.json", "compatibility/upstream-lock.json",
    "tests/half_logical/__init__.py", "tests/half_logical/native.py",
    "tests/half_logical/reference.py", "tests/integer_tensor_review/wire/protocol.py",
    "tests/integer_tensor_review/wire/owner_client.py", "tests/pytorch_oracle.py",
    "tools/stack_budget/inspect_stack.py",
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
    need(value["parent_sha256"] == PARENT and value["predecessor_sha256"] == BASE898,
         "fixed parent identity changed")
    need(set(value["kernel_files"]) == {"log.hepta", "unary.hepta"}, "kernel inventory changed")
    need(set(value.get("repository_inputs", {})) == REPOSITORY_INPUTS,
         "complete Half log repository loading closure required")
    return value


def pinned_file(root, relative, digest):
    need(isinstance(relative, str) and relative and "\\" not in relative,
         "canonical relative input required")
    name = PurePosixPath(relative)
    need(not name.is_absolute() and name.parts and not ({".", ".."} & set(name.parts))
         and str(name) == relative, "canonical relative input required: " + relative)
    need(root.is_absolute() and root.is_dir() and not root.is_symlink()
         and root == root.resolve(), "canonical Half log input root required")
    path = root
    for part in name.parts:
        path = path / part
        need(not path.is_symlink(), "Half log input symlink refused: " + relative)
    need(path.is_file() and path.resolve().is_relative_to(root),
         "regular Half log input inside its root required: " + relative)
    raw = path.read_bytes()
    need(sha(raw) == digest, "Half log executed input changed: " + relative)
    return path, raw


def verify_inputs(repository=None):
    need(not sys.flags.optimize, "assertions must remain enabled")
    repository = REPOSITORY if repository is None else repository
    locked = contract()
    need(set(locked.get("repository_inputs", {})) == REPOSITORY_INPUTS,
         "complete Half log repository loading closure required")
    result = {}
    for root, group in ((RUNTIME, "inputs"), (repository, "repository_inputs")):
        for relative, digest in locked[group].items():
            path, raw = pinned_file(root, relative, digest)
            need(path not in result, "duplicate Half log input namespaces")
            result[path] = raw
    return result


def load(relative):
    expected = contract()["inputs"][relative]
    path, raw = pinned_file(RUNTIME, relative, expected)
    spec = importlib.util.spec_from_file_location("half_log_" + relative.replace("/", "_"), path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def predecessor(parent):
    """Reconstruct all 898 functions; no earlier component image substitutes."""
    need(not sys.flags.optimize and sha(parent) == PARENT, "unoptimized Python and fixed858 required")
    verify_inputs()
    source = load("native_view_integration/project.py").project(parent)
    need(sha(source) == BASE898 and len(bodies(source)) == 898, "complete pinned898 predecessor required")
    return source


def apply_extension(parent):
    """Change only the Half log route and preserve every predecessor byte."""
    need(not sys.flags.optimize, "assertions must remain enabled")
    need(sha(parent) == BASE898, "the complete exact898 parent is required")
    before, specification = bodies(parent), contract()
    need(len(before) == 898, "all898 predecessor functions are required")
    for name, digest in specification["native_dependencies"].items():
        need(name in before and sha(before[name]) == digest, "Half log dependency differs: " + name)
    need("unary" in before and not (before.keys() & NEW_NAMES), "unprojected unary dispatcher required")
    kernels = {}
    for name, digest in specification["kernel_files"].items():
        path = HERE / name
        need(path.is_file() and not path.is_symlink(), "regular native kernel required: " + name)
        kernels[name] = path.read_bytes()
        need(sha(kernels[name]) == digest, "Half log kernel differs: " + name)
    old = before["unary"]
    saved = old.replace(b"fn unary(", b"fn half_log_previous_unary(", 1)
    need(parent.count(old) == 1, "ambiguous unary dispatcher")
    suffix = kernels["unary.hepta"] + kernels["log.hepta"]
    candidate = parent.replace(old, saved, 1) + suffix
    after = bodies(candidate)
    need(after.keys() == before.keys() | NEW_NAMES and len(after) == 901, "native inventory changed")
    need(all(after[name] == raw for name, raw in before.items() if name != "unary"),
         "unrelated native function changed")
    need(candidate[:-len(suffix)].replace(saved, old, 1) == parent, "complete source inverse differs")
    return candidate


def project(parent):
    return apply_extension(predecessor(parent))


def verify(parent, candidate, old=False):
    previous = predecessor(parent)
    need(candidate == (previous if old else apply_extension(previous)), "complete Half log source differs")
    return {"schema": "heptatorch.half-log-source.v1", "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
            "parent_sha256": sha(parent), "source_sha256": sha(candidate),
            "predecessor_sha256": sha(previous), "functions": len(bodies(candidate)),
            "native_execution_performed": False, "whole_source_inverse_verified": not old,
            "dtypes": [5, 6], "rank": [0, 4], "operation": 13, "maximum_dimension": 262144,
            "maximum_nonempty_elements": 16777216, "canonical_credit": False,
            "full_pytorch_rewrite_complete": False}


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
               "--runtime", str(aggregate), "--name", "native-half-log",
               "--prefix", "halflog", "--output", str(a.output / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
