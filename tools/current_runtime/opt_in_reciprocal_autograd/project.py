#!/usr/bin/env python3
"""Add native F32 reciprocal reverse edges and stride-aware forward traversal."""
import argparse
from functools import lru_cache
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "6df4945741e60f7d750b9884b47e2a67fd95d681cbd49fe76e3e94ce4df43ebd"
CHANGED = {"opt_in_reciprocal_f32", "record_body", "partial_apply_node",
           "gradient_direct", "to_original_incoming_describe"}
ADDED = {"opt_in_reciprocal_f32_gradient_word", "opt_in_reciprocal_f32_backward"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@lru_cache(maxsize=4)
def bodies(raw):
    result = {}
    for match in re.finditer(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", raw):
        name = match.group(1).decode()
        if name in result:
            raise ValueError("ambiguous native function: " + name)
        start = match.start()
        result[name] = raw[start:raw.index(b"\nend\n", start) + 5]
    return result


def body(raw, name):
    return bodies(raw)[name]


def replace(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("ambiguous reciprocal source transition: " + old[:90].decode())
    return raw.replace(old, new, 1)


def unary():
    path = HERE.parent / "opt_in_unary_strided/project.py"
    spec = importlib.util.spec_from_file_location("reciprocal_unary_parent", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def gradient_layout():
    path = HERE.parent / "native_gradient_layout/project.py"
    spec = importlib.util.spec_from_file_location("reciprocal_gradient_layout", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def apply_extension(parent):
    """Admit pinned predecessor functions while preserving independent additions."""
    parent = gradient_layout().apply_extension(parent)
    contract = json.loads((HERE / "source-contract.json").read_bytes())
    if set(contract["parent_function_sha256"]) != CHANGED:
        raise ValueError("unexpected reciprocal function contract")
    for name in CHANGED:
        if sha(body(parent, name)) not in contract["parent_function_sha256"][name]:
            raise ValueError("reciprocal predecessor function changed: " + name)
    for name, digest in contract["kernel_sha256"].items():
        if sha((HERE / name).read_bytes()) != digest:
            raise ValueError("reciprocal native kernel changed: " + name)
    if ADDED & set(bodies(parent)):
        raise ValueError("reciprocal derivative already exists")
    changes = {"opt_in_reciprocal_f32": (HERE / "forward.hepta").read_bytes()}
    old = body(parent, "record_body")
    changes["record_body"] = replace(old,
        b"  v402:u64 = select(v401,v377,v365)\n",
        b'  reciprocal_graph_op:u64 = const() {"value":57}\n'
        b"  reciprocal_saves_output:bool = compare.eq(v357,reciprocal_graph_op)\n"
        b"  save_output:bool = bool.or(v401,reciprocal_saves_output)\n"
        b"  v402:u64 = select(save_output,v377,v365)\n")
    old = body(parent, "partial_apply_node")
    entry = b"effects(read,write,trap) entry(b0)\n"
    replacement = (
        b"effects(read,write,trap) entry(reciprocal_entry)\n"
        b"block reciprocal_entry(rcps:mutbuf,rcpy:u64)\n"
        b'  rcpp:u64 = call(rcps,rcpy) {"function":"dptr"}\n'
        b'  rcpoff:u64 = const() {"value":40}\n'
        b"  rcpaddr:u64 = int.add.wrap(rcpp,rcpoff)\n"
        b'  rcpop:u64 = call(rcps,rcpaddr) {"function":"getw"}\n'
        b'  rcpcode:u64 = const() {"value":57}\n'
        b"  reciprocal:bool = compare.eq(rcpop,rcpcode)\n"
        b"  branch reciprocal reciprocal_backward(rcps,rcpy) b0(rcps,rcpy)\n"
        b"block reciprocal_backward(rcpbs:mutbuf,rcpby:u64)\n"
        b'  rcpbr:u64 = call(rcpbs,rcpby) {"function":"opt_in_reciprocal_f32_backward"}\n'
        b"  ret(rcpbr)\n")
    changes["partial_apply_node"] = replace(replace(old, entry, replacement),
        b"fn partial_apply_node(v0:mutbuf,v1:u64)",
        b"fn partial_apply_node(rcps:mutbuf,rcpy:u64)")
    old = body(parent, "gradient_direct")
    changes["gradient_direct"] = replace(old,
        b"  direct_edge:bool = bool.or(v11,abs_native_edge)\n",
        b'  reciprocal_graph_op:u64 = const() {"value":57}\n'
        b"  reciprocal_edge:bool = compare.eq(v6,reciprocal_graph_op)\n"
        b"  reciprocal_native_edge:bool = bool.or(abs_native_edge,reciprocal_edge)\n"
        b"  direct_edge:bool = bool.or(v11,reciprocal_native_edge)\n")
    old = body(parent, "to_original_incoming_describe")
    changes["to_original_incoming_describe"] = replace(old,
        b"  owned_contribution:bool = bool.or(v352,abs_native_contribution)\n",
        b'  reciprocal_graph_op:u64 = const() {"value":57}\n'
        b"  reciprocal_contribution:bool = compare.eq(v311,reciprocal_graph_op)\n"
        b"  reciprocal_native_contribution:bool = bool.or(abs_native_contribution,reciprocal_contribution)\n"
        b"  owned_contribution:bool = bool.or(v352,reciprocal_native_contribution)\n")
    kernels = (HERE / "backward.hepta").read_bytes()
    if set(bodies(kernels)) != ADDED or set(changes) != CHANGED:
        raise ValueError("unexpected reciprocal native function inventory")
    candidate = parent
    for name, new in changes.items():
        candidate = replace(candidate, body(parent, name), new)
    candidate += kernels
    inverse = candidate[:-len(kernels)]
    for name, new in changes.items():
        inverse = replace(inverse, new, body(parent, name))
    if inverse != parent:
        raise ValueError("reciprocal complete-source inverse failed")
    if set(bodies(candidate)) != set(bodies(parent)) | ADDED:
        raise ValueError("reciprocal complete function inventory differs")
    return candidate


def project(parent):
    if sha(parent) != PARENT:
        raise ValueError("the exact fixed858 parent is required")
    return apply_extension(unary().project(parent))


def verify(parent, candidate):
    previous = gradient_layout().apply_extension(unary().project(parent))
    if candidate != apply_extension(previous):
        raise ValueError("candidate differs from the complete reciprocal composition")
    unchanged = set(bodies(previous)) - CHANGED
    if any(body(previous, name) != body(candidate, name) for name in unchanged):
        raise ValueError("unrelated native function changed")
    return {"schema": "heptatorch.reciprocal-f32-autograd-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "native_executed": False,
            "parent_sha256": sha(parent), "unary_parent_sha256": sha(previous),
            "source_sha256": sha(candidate), "functions": len(bodies(candidate)),
            "changed_functions": sorted(CHANGED), "added_functions": sorted(ADDED),
            "native_gradient_layout_functions": sorted(name for name in bodies(candidate)
                                                         if name.startswith("native_gradient_")),
            "unchanged_functions": len(unchanged), "whole_source_inverse_verified": True,
            "wire_operation": 17, "graph_operation": 57, "dtype": "F32", "rank": [0, 4],
            "derivative_order": 1, "input_value_saved": False, "output_value_saved": True,
            "direct_owned_contribution": True, "strided_inputs": True,
            "canonical_credit": False, "full_pytorch_rewrite_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    parent = args.parent_source.read_bytes()
    source = project(parent)
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    (args.output / "projection.json").write_text(json.dumps(verify(parent, source), indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "native-f32-reciprocal-autograd",
               "--prefix", "reciprocalad", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
