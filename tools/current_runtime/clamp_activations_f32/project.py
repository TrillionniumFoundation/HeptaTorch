#!/usr/bin/env python3
"""Extend the exact complete909 image with native F32 Hardtanh and ReLU6."""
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
PREDECESSOR = "84a61713f7fe03af421f021f53941ec0e910e89b370acc1e4a73cdb50725462e"
FUNCTIONS = 919
CHANGED = {"unary", "partial_apply_node", "record_body", "gradient_direct", "to_original_incoming_describe"}
ADDED = {"clamp_activation_previous_unary", "clamp_activation_previous_apply_node",
         "native_f32_clamp_activation", "native_f32_clamp_activation_word",
         "native_f32_clamp_activation_backward", "native_f32_clamp_activation_backward_word",
         "native_clamp_activation_vector_lane", "native_clamp_empty_layout",
         "native_clamp_empty_axis_order", "native_clamp_empty_compare_axes"}
KERNELS = ("unary.hepta", "forward.hepta", "backward.hepta", "vector_lane.hepta", "layout.hepta")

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
    need(sha(raw) == digest, "clamp activation input changed: " + relative)
    return path, raw

def contract():
    path = HERE / "source-contract.json"
    need(path.is_file() and not path.is_symlink(), "regular source contract required")
    locked = json.loads(path.read_bytes())
    need(locked["schema"] == "heptatorch.clamp-activations-f32-source-contract.v1"
         and locked["parent_sha256"] == PARENT and locked["predecessor_sha256"] == PREDECESSOR
         and locked["predecessor_functions"] == 909 and locked["candidate_functions"] == FUNCTIONS,
         "complete clamp activation lineage required")
    need(locked["operations"] == {"hardtanh": {"wire": 65538, "graph": 59}, "relu6": {"wire": 65539, "graph": 60}},
         "clamp activation operation assignments changed")
    need(set(locked["kernel_files"]) == set(KERNELS), "complete native kernel pins required")
    return locked

def base_module():
    locked = contract()
    relative = "native_extension_integration/project.py"
    path, raw = pinned_file(RUNTIME, relative, locked["inputs"][relative])
    spec = importlib.util.spec_from_file_location("clamp_native909_parent", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module

def verify_inputs(repository):
    need(repository == REPOSITORY, "exact current repository root required")
    need(not sys.flags.optimize, "unoptimized Python is required")
    locked = contract()
    result = {}
    for root, group in ((RUNTIME, "inputs"), (REPOSITORY, "repository_inputs")):
        for relative, digest in locked[group].items():
            path, raw = pinned_file(root, relative, digest)
            result[path] = raw
    for name, digest in locked["kernel_files"].items():
        path, raw = pinned_file(HERE, name, digest)
        result[path] = raw
    # The pinned predecessor validates the complete transitive runtime and
    # external dependency closure before any parent projection executes.
    for path, digest in base_module().input_inventory().items():
        path = Path(path)
        need(path.is_file() and sha(path.read_bytes()) == digest, "changed parent closure input")
        result[path] = path.read_bytes()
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
    need(old and raw.count(old) == 1, "ambiguous clamp activation source transition")
    return raw.replace(old, new, 1)

def predecessor(parent):
    need(sha(parent) == PARENT, "exact complete fixed858 input required")
    verify_inputs(REPOSITORY)
    source = base_module().project(parent)
    need(sha(source) == PREDECESSOR and len(bodies(source)) == 909, "exact complete909 source required")
    return source

def construct(parent):
    need(not sys.flags.optimize, "unoptimized Python is required")
    need(sha(parent) == PREDECESSOR, "exact complete909 predecessor required")
    verify_inputs(REPOSITORY)
    locked = contract()
    old = bodies(parent)
    need(len(old) == 909 and not old.keys() & ADDED, "unextended complete909 function inventory required")
    for name, digest in locked["native_dependencies"].items():
        need(name in old and sha(old[name]) == digest, "native dependency changed: " + name)
    for selector in (65538, 65539):
        need(('{"value":%d}' % selector).encode() not in parent, "extension selector already present")
    kernels = b"".join((HERE / name).read_bytes() for name in KERNELS)
    need(set(bodies(kernels)) == {"unary", "partial_apply_node"} | (ADDED - {
        "clamp_activation_previous_unary", "clamp_activation_previous_apply_node"}),
        "complete native kernel inventory required")
    changes = {
        "unary": replace(old["unary"], b"fn unary(", b"fn clamp_activation_previous_unary("),
        "partial_apply_node": replace(old["partial_apply_node"], b"fn partial_apply_node(",
                                      b"fn clamp_activation_previous_apply_node("),
    }
    hooks = (
        ("record_body", b"  v378:u64 = select(leaky_or_previous_save,v377,v363)\n",
         "v357", "leaky_or_previous_save",
         b"  v378:u64 = select(clamp_or_previous,v377,v363)\n"),
        ("gradient_direct", b"  direct_edge:bool = bool.or(v11,leaky_or_previous_edge)\n",
         "v6", "leaky_or_previous_edge",
         b"  direct_edge:bool = bool.or(v11,clamp_or_previous)\n"),
        ("to_original_incoming_describe",
         b"  owned_contribution:bool = bool.or(v352,leaky_or_previous_contribution)\n",
         "v311", "leaky_or_previous_contribution",
         b"  owned_contribution:bool = bool.or(v352,clamp_or_previous)\n"),
    )
    for name, anchor, operation, prior, ending in hooks:
        addition = (
            '  clamp_hard_graph:u64 = const() {"value":59}\n'
            '  clamp_relu_graph:u64 = const() {"value":60}\n'
            f'  clamp_hard:bool = compare.eq({operation},clamp_hard_graph)\n'
            f'  clamp_relu:bool = compare.eq({operation},clamp_relu_graph)\n'
            '  clamp_selected:bool = bool.or(clamp_hard,clamp_relu)\n'
            f'  clamp_or_previous:bool = bool.or({prior},clamp_selected)\n'
        ).encode() + ending
        changes[name] = replace(old[name], anchor, addition)
    source = parent
    for name, value in changes.items():
        source = replace(source, old[name], value)
    source += kernels
    new = bodies(source)
    need(len(new) == FUNCTIONS and new.keys() == old.keys() | ADDED,
         "complete919 function inventory required")
    need({name for name in old if old[name] != new[name]} == CHANGED,
         "unrelated predecessor function changed")
    inverse = source[:-len(kernels)]
    for name, value in changes.items():
        inverse = replace(inverse, value, old[name])
    need(inverse == parent, "whole-source919-to909 inverse failed")
    return source

def apply_extension(parent):
    source = construct(parent)
    need(sha(source) == contract()["candidate_sha256"], "complete clamp candidate identity changed")
    return source

def project(parent):
    return apply_extension(predecessor(parent))

def verify(parent, candidate):
    base = predecessor(parent)
    need(candidate == apply_extension(base), "complete clamp source differs")
    return {"schema": "heptatorch.clamp-activations-f32-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "parent_sha256": sha(parent),
            "predecessor_sha256": sha(base), "source_sha256": sha(candidate),
            "functions": FUNCTIONS, "unchanged_predecessor_functions": 909 - len(CHANGED),
            "changed_functions": sorted(CHANGED), "added_functions": sorted(ADDED),
            "whole_source_inverse_verified": True, "dtype": "F32", "rank": [0, 4],
            "operations": contract()["operations"], "derivative_order": 1,
            "kernel_sha256": contract()["kernel_files"],
            "source_contract_sha256": sha((HERE / "source-contract.json").read_bytes()),
            "native_execution_performed": False, "canonical_credit": False,
            "full_pytorch_rewrite_complete": False}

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
               "functions": 909, "native_execution_performed": False}
              if args.predecessor else verify(parent, source))
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    (args.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-f32-clamp-activations",
               "--prefix", "clampactivations", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(report, sort_keys=True))

if __name__ == "__main__":
    main()
