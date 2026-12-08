#!/usr/bin/env python3
"""Add native F32 LeakyReLU and its first reverse derivative to exact view898."""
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
REPOSITORY = HERE.parents[2]
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
VIEW898 = "bfee021ec49bd3032845f04cf5d89176160e9c7b38904bb9520b1b2fbaedbc23"
CHANGED = {"unary", "partial_apply_node", "record_body", "gradient_direct",
           "to_original_incoming_describe", "dview_output_value"}
ADDED = {"leaky_relu_previous_unary", "leaky_relu_previous_apply_node",
         "native_f32_leaky_relu", "native_f32_leaky_relu_word",
         "native_f32_leaky_relu_backward", "native_leaky_relu_vector_lane",
         "native_previous_dview_output_value", "native_nonoverlap_view_index"}
KERNELS = ("unary.hepta", "forward.hepta", "backward.hepta", "vector_lane.hepta",
           "nonoverlap_index.hepta", "output_value.hepta")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise ValueError(message)


def contract():
    value = json.loads((HERE / "source-contract.json").read_bytes())
    need(value["schema"] == "heptatorch.leaky-relu-f32-source-contract.v1", "wrong LeakyReLU contract schema")
    need(value["parent_sha256"] == PARENT and value["predecessor_sha256"] == VIEW898,
         "wrong complete LeakyReLU source lineage")
    need(value["candidate_functions"] == 906 and value["predecessor_functions"] == 898,
         "wrong LeakyReLU function counts")
    need(value["wire_command"] == 3 and value["wire_operation_low32"] == 65537 and value["graph_operation"] == 58,
         "wrong LeakyReLU wire or graph assignment")
    return value


def bodies(raw):
    result = {}
    for match in re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw):
        name = match[1].decode()
        need(name not in result, "duplicate native function: " + name)
        end = raw.find(b"\nend\n", match.start())
        need(end >= 0, "unterminated native function: " + name)
        result[name] = raw[match.start():end + 5]
    return result


def pinned_file(root, relative, digest):
    name = Path(relative)
    need(not name.is_absolute() and name.parts and ".." not in name.parts and
         relative == name.as_posix(), "canonical relative input required: " + relative)
    path = root
    need(path.is_dir() and not path.is_symlink(), "regular input root required")
    for part in name.parts:
        path = path / part
        need(not path.is_symlink(), "symlink input path refused: " + relative)
    need(path.is_file(), "regular input file required: " + relative)
    raw = path.read_bytes()
    need(sha(raw) == digest, "LeakyReLU source input changed: " + relative)
    return path, raw


def verify_inputs(repository):
    locked = contract()
    result = {}
    for root, group in ((repository / "tools/current_runtime", "inputs"),
                        (repository, "repository_inputs")):
        for relative, digest in locked[group].items():
            path, raw = pinned_file(root, relative, digest)
            result[path] = raw
    return result


def replace(raw, old, new):
    need(raw.count(old) == 1, "ambiguous LeakyReLU source transition: " + old[:80].decode())
    return raw.replace(old, new, 1)


def predecessor(parent):
    need(not sys.flags.optimize, "unoptimized Python is required")
    need(sha(parent) == PARENT, "exact fixed858 source is required")
    verify_inputs(REPOSITORY)
    path = RUNTIME / "native_view_integration/project.py"
    spec = importlib.util.spec_from_file_location("leaky_relu_view898_parent", path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
    value = module.project(parent)
    need(sha(value) == VIEW898, "complete view898 source changed")
    return value


def apply_extension(parent):
    need(not sys.flags.optimize, "unoptimized Python is required")
    need(sha(parent) == VIEW898, "exact complete view898 source is required")
    before = bodies(parent)
    need(len(before) == 898 and not (before.keys() & ADDED), "unextended view898 function inventory required")
    locked = contract()
    for name, digest in locked["native_dependencies"].items():
        need(name in before and sha(before[name]) == digest, "native LeakyReLU dependency changed: " + name)
    need(set(locked["kernel_files"]) == set(KERNELS), "complete LeakyReLU kernel pins are required")
    for name in KERNELS:
        path = HERE / name
        need(path.is_file() and not path.is_symlink() and sha(path.read_bytes()) == locked["kernel_files"][name],
             "native LeakyReLU kernel changed: " + name)
    # Reserve a separate wire extension namespace. In particular, opcode27 is
    # the existing round operation and must keep its original dispatch chain.
    need(b'{"value":65537}' not in parent, "LeakyReLU extension selector is already present")
    kernels = b"".join((HERE / name).read_bytes() for name in KERNELS)
    need(set(bodies(kernels)) == {"unary", "partial_apply_node", "dview_output_value"} | (ADDED - {
        "leaky_relu_previous_unary", "leaky_relu_previous_apply_node", "native_previous_dview_output_value"}),
        "unexpected native LeakyReLU kernel inventory")
    changes = {
        "unary": before["unary"].replace(b"fn unary(", b"fn leaky_relu_previous_unary(", 1),
        "partial_apply_node": before["partial_apply_node"].replace(
            b"fn partial_apply_node(", b"fn leaky_relu_previous_apply_node(", 1),
        "dview_output_value": before["dview_output_value"].replace(
            b"fn dview_output_value(", b"fn native_previous_dview_output_value(", 1),
    }
    changes["record_body"] = replace(before["record_body"],
        b"  v378:u64 = select(save_input,v377,v363)\n",
        b'  leaky_graph_op:u64 = const() {"value":58}\n'
        b"  leaky_saves_input:bool = compare.eq(v357,leaky_graph_op)\n"
        b"  leaky_or_previous_save:bool = bool.or(save_input,leaky_saves_input)\n"
        b"  v378:u64 = select(leaky_or_previous_save,v377,v363)\n")
    changes["gradient_direct"] = replace(before["gradient_direct"],
        b"  direct_edge:bool = bool.or(v11,reciprocal_native_edge)\n",
        b'  leaky_graph_op:u64 = const() {"value":58}\n'
        b"  leaky_edge:bool = compare.eq(v6,leaky_graph_op)\n"
        b"  leaky_or_previous_edge:bool = bool.or(reciprocal_native_edge,leaky_edge)\n"
        b"  direct_edge:bool = bool.or(v11,leaky_or_previous_edge)\n")
    changes["to_original_incoming_describe"] = replace(before["to_original_incoming_describe"],
        b"  owned_contribution:bool = bool.or(v352,reciprocal_native_contribution)\n",
        b'  leaky_graph_op:u64 = const() {"value":58}\n'
        b"  leaky_contribution:bool = compare.eq(v311,leaky_graph_op)\n"
        b"  leaky_or_previous_contribution:bool = bool.or(reciprocal_native_contribution,leaky_contribution)\n"
        b"  owned_contribution:bool = bool.or(v352,leaky_or_previous_contribution)\n")
    source = parent
    for name, replacement in changes.items():
        source = replace(source, before[name], replacement)
    source += kernels
    after = bodies(source)
    need(len(after) == 906 and after.keys() == before.keys() | ADDED,
         "complete LeakyReLU function inventory changed")
    need({name for name in before if before[name] != after[name]} == CHANGED,
         "unrelated native function changed")
    inverse = source[:-len(kernels)]
    for name, replacement in changes.items():
        inverse = replace(inverse, replacement, before[name])
    need(inverse == parent, "complete LeakyReLU source inverse failed")
    need(sha(source) == locked["candidate_sha256"], "complete LeakyReLU candidate identity changed")
    return source


def project(parent):
    return apply_extension(predecessor(parent))


def verify(parent, candidate):
    old = predecessor(parent)
    need(candidate == apply_extension(old), "complete native LeakyReLU source differs")
    return {"schema": "heptatorch.leaky-relu-f32-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "parent_sha256": sha(parent),
            "predecessor_sha256": sha(old), "source_sha256": sha(candidate),
            "functions": 906, "unchanged_predecessor_functions": 892,
            "changed_functions": sorted(CHANGED), "added_functions": sorted(ADDED),
            "kernel_sha256": {name: sha((HERE / name).read_bytes()) for name in KERNELS},
            "source_contract_sha256": sha((HERE / "source-contract.json").read_bytes()),
            "whole_source_inverse_verified": True, "wire_command": 3,
            "wire_operation_low32": 65537, "wire_operation_high32": "finite F32 negative_slope bits",
            "graph_operation": 58, "dtype": "F32", "rank": [0, 4],
            "derivative_order": 1, "native_execution_performed": False,
            "nonoverlap_view_backward_index": True, "overlap_backward_fallback_preserved": True,
            "canonical_credit": False, "full_pytorch_rewrite_complete": False}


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
               "functions": 898, "native_execution_performed": False}
              if args.predecessor else verify(parent, source))
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    (args.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(RUNTIME / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-f32-leaky-relu",
               "--prefix", "leakyrelu", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
