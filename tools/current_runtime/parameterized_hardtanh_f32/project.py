#!/usr/bin/env python3
"""Extend exact complete919 with binary64-parameterized native F32 Hardtanh."""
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
REPOSITORY = RUNTIME.parents[1]
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
PREDECESSOR = "04fbb49dc6502aa1ff217c8e91d48fdefb293b7b5330e1975045f1ca1058a9bb"
FUNCTIONS = 927
CHANGED = {"command", "partial_apply_node", "record_body", "gradient_direct",
           "to_original_incoming_describe"}
ADDED = {"native_parameterized_hardtanh_unary", "native_hardtanh_greater64",
         "native_hardtanh_bound_convert", "native_parameterized_hardtanh",
         "native_parameterized_hardtanh_word", "native_parameterized_hardtanh_backward",
         "native_parameterized_hardtanh_backward_word",
         "parameterized_hardtanh_previous_apply_node"}
KERNELS = ("unary_bridge.hepta", "bounds.hepta", "forward.hepta", "backward.hepta")
OPERATIONS = {"hardtanh": {"wire": 65540, "graph": 61, "bound_format": "binary64-pair"}}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(ok, message):
    if not ok:
        raise ValueError(message)

def pinned_file(root, relative, digest):
    need(isinstance(relative, str) and "\\" not in relative, "canonical source path required")
    parsed = PurePosixPath(relative)
    need(not parsed.is_absolute() and parsed.parts and str(parsed) == relative
         and not {".", ".."} & set(parsed.parts), "canonical source path required")
    need(root.is_absolute() and root.is_dir() and not root.is_symlink()
         and root.resolve() == root, "canonical input root required")
    path = root
    for part in parsed.parts:
        path /= part
        need(not path.is_symlink(), "symlink source input refused: " + relative)
    need(path.is_file(), "regular source input required: " + relative)
    raw = path.read_bytes()
    need(sha(raw) == digest, "parameterized Hardtanh input changed: " + relative)
    return path, raw

def contract():
    path = HERE / "source-contract.json"
    need(path.is_file() and not path.is_symlink(), "regular source contract required")
    locked = json.loads(path.read_bytes())
    need(locked["schema"] == "heptatorch.parameterized-hardtanh-f32-source-contract.v1"
         and locked["parent_sha256"] == PARENT and locked["predecessor_sha256"] == PREDECESSOR
         and locked["predecessor_functions"] == 919 and locked["candidate_functions"] == FUNCTIONS,
         "complete parameterized Hardtanh lineage required")
    need(locked["operations"] == OPERATIONS, "parameterized Hardtanh operation assignments changed")
    need(locked["saved_bound_offsets"] == [176, 184], "saved binary64 bound layout changed")
    need(set(locked["kernel_files"]) == set(KERNELS), "complete native kernel pins required")
    return locked

def base_module():
    locked = contract()
    relative = "clamp_activations_f32/project.py"
    path, raw = pinned_file(RUNTIME, relative, locked["inputs"][relative])
    spec = importlib.util.spec_from_file_location("parameterized_hardtanh_native919_parent", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module

def verify_inputs(repository):
    need(repository == REPOSITORY, "exact current repository root required")
    need(not sys.flags.optimize, "unoptimized Python is required")
    locked = contract()
    result = {}
    for root, group in ((RUNTIME, "inputs"), (REPOSITORY, "repository_inputs"),
                        (HERE, "local_inputs")):
        for relative, digest in locked[group].items():
            path, raw = pinned_file(root, relative, digest)
            result[path] = raw
    for name, digest in locked["kernel_files"].items():
        path, raw = pinned_file(HERE, name, digest)
        result[path] = raw
    for path, raw in base_module().verify_inputs(REPOSITORY).items():
        need(path.is_file() and path.read_bytes() == raw, "changed complete919 closure input")
        result[path] = raw
    return result

def bodies(raw):
    result = {}
    for match in re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw):
        name = match[1].decode()
        end = raw.find(b"\nend\n", match.start())
        need(name not in result and end >= 0, "duplicate or unterminated HIA function: " + name)
        result[name] = raw[match.start():end + 5]
    return result

def replace(raw, old, new):
    need(old and raw.count(old) == 1, "ambiguous parameterized Hardtanh source transition")
    return raw.replace(old, new, 1)

def predecessor(parent):
    need(sha(parent) == PARENT, "exact complete fixed858 input required")
    verify_inputs(REPOSITORY)
    source = base_module().project(parent)
    need(sha(source) == PREDECESSOR and len(bodies(source)) == 919, "exact complete919 source required")
    return source

def construct(parent):
    need(not sys.flags.optimize, "unoptimized Python is required")
    need(sha(parent) == PREDECESSOR, "exact complete919 predecessor required")
    verify_inputs(REPOSITORY)
    locked = contract()
    old = bodies(parent)
    need(len(old) == 919 and not old.keys() & ADDED, "unextended complete919 inventory required")
    for name, digest in locked["native_dependencies"].items():
        need(name in old and sha(old[name]) == digest, "native dependency changed: " + name)
    need(b'{"value":65540}' not in parent, "parameterized selector already present")
    kernels = b"".join((HERE / name).read_bytes() for name in KERNELS)
    need(set(bodies(kernels)) == {"partial_apply_node"} | (ADDED - {
        "parameterized_hardtanh_previous_apply_node"}), "complete native kernel inventory required")
    changes = {
        "command": replace(old["command"],
            b'  v494:u64 = call(v469,v474,v475) {"function":"unary"}\n',
            b'  v494:u64 = call(v467,v469,v470,v474,v475) {"function":"native_parameterized_hardtanh_unary"}\n'),
        "partial_apply_node": replace(old["partial_apply_node"], b"fn partial_apply_node(",
            b"fn parameterized_hardtanh_previous_apply_node("),
    }
    hooks = (
        ("record_body", b"  v378:u64 = select(clamp_or_previous,v377,v363)\n",
         "v357", b"  v378:u64 = select(parameter_or_previous,v377,v363)\n"),
        ("gradient_direct", b"  direct_edge:bool = bool.or(v11,clamp_or_previous)\n",
         "v6", b"  direct_edge:bool = bool.or(v11,parameter_or_previous)\n"),
        ("to_original_incoming_describe",
         b"  owned_contribution:bool = bool.or(v352,clamp_or_previous)\n",
         "v311", b"  owned_contribution:bool = bool.or(v352,parameter_or_previous)\n"),
    )
    for name, anchor, operation, ending in hooks:
        addition = (
            '  parameter_hardtanh_graph:u64 = const() {"value":61}\n'
            f'  parameter_hardtanh_selected:bool = compare.eq({operation},parameter_hardtanh_graph)\n'
            '  parameter_or_previous:bool = bool.or(clamp_or_previous,parameter_hardtanh_selected)\n'
        ).encode() + ending
        changes[name] = replace(old[name], anchor, addition)
    source = parent
    for name, value in changes.items():
        source = replace(source, old[name], value)
    source += kernels
    new = bodies(source)
    need(len(new) == FUNCTIONS and new.keys() == old.keys() | ADDED,
         "complete927 function inventory required")
    need({name for name in old if old[name] != new[name]} == CHANGED,
         "unrelated predecessor function changed")
    inverse = source[:-len(kernels)]
    for name, value in changes.items():
        inverse = replace(inverse, value, old[name])
    need(inverse == parent, "whole-source927-to919 inverse failed")
    return source

def apply_extension(parent):
    source = construct(parent)
    need(sha(source) == contract()["candidate_sha256"], "complete parameterized candidate identity changed")
    return source

def project(parent):
    return apply_extension(predecessor(parent))

def verify(parent, candidate):
    baseline = predecessor(parent)
    need(candidate == apply_extension(baseline), "complete parameterized source differs")
    return {
        "schema": "heptatorch.parameterized-hardtanh-f32-source.v1",
        "status": "SOURCE_CHECKED_NATIVE_NOT_RUN",
        "parent_sha256": sha(parent), "predecessor_sha256": sha(baseline),
        "source_sha256": sha(candidate), "functions": FUNCTIONS,
        "unchanged_predecessor_functions": 919 - len(CHANGED),
        "changed_functions": sorted(CHANGED), "added_functions": sorted(ADDED),
        "whole_source_inverse_verified": True, "dtype": "F32", "rank": [0, 4],
        "operations": OPERATIONS, "derivative_order": 1,
        "saved_bound_offsets": [176, 184], "saved_bound_format": "binary64",
        "kernel_sha256": contract()["kernel_files"],
        "source_contract_sha256": sha((HERE / "source-contract.json").read_bytes()),
        "native_execution_performed": False, "canonical_credit": False,
        "full_pytorch_rewrite_complete": False,
    }

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    parser.add_argument("--predecessor", action="store_true")
    args = parser.parse_args()
    parent = args.parent_source.read_bytes()
    source = predecessor(parent) if args.predecessor else project(parent)
    report = ({"status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "source_sha256": sha(source),
               "functions": 919, "native_execution_performed": False}
              if args.predecessor else verify(parent, source))
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    (args.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-f32-parameterized-hardtanh",
               "--prefix", "parameterizedhardtanh", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(report, sort_keys=True))

if __name__ == "__main__":
    main()
