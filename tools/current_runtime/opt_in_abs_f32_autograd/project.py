#!/usr/bin/env python3
"""Add input-version-aware F32 abs reverse edges to the exact common854 image."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "87e459f0db0b18aa3e1f3b0fb752dc16c51e97b1a606f9a7fcba45bcbcc580e7"
GRAPH_OPERATION = 54
CHANGED = {"unary", "record_body", "partial_apply_node", "gradient_direct",
           "to_original_incoming_describe"}
ADDED = {"opt_in_abs_f32", "opt_in_abs_f32_gradient_word", "opt_in_abs_f32_backward"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def body(raw, name):
    sites = list(re.finditer(rb"(?m)^fn " + name.encode() + rb"\(", raw))
    if len(sites) != 1:
        raise ValueError("ambiguous HIA function: " + name)
    start = sites[0].start()
    return raw[start:raw.index(b"\nend\n", start) + 5]


def replace(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("ambiguous source transition: " + old[:100].decode())
    return raw.replace(old, new, 1)


def project(parent):
    if sha(parent) != PARENT:
        raise ValueError("the exact combined854 source is required")
    changes = {}
    old = body(parent, "unary")
    changes["unary"] = replace(old,
        b'  absc_y32:u64 = call(absc_s32,absc_x32,absc_o32) {"function":"opt_in_round_f32"}',
        b'  absc_y32:u64 = call(absc_s32,absc_x32,absc_o32) {"function":"opt_in_abs_f32"}')

    old = body(parent, "record_body")
    changes["record_body"] = replace(old,
        b"  save_input:bool = bool.or(v376,square_saves_input)\n",
        b'  abs_graph_op:u64 = const() {"value":54}\n'
        b"  abs_saves_input:bool = compare.eq(v357,abs_graph_op)\n"
        b"  unary_saves_input:bool = bool.or(square_saves_input,abs_saves_input)\n"
        b"  save_input:bool = bool.or(v376,unary_saves_input)\n")

    old = body(parent, "partial_apply_node")
    changes["partial_apply_node"] = replace(old,
        b"  branch is_round round_backward(v0,v1) square_select(v0,v1,v5,v7,is_square)\n",
        b'  abs_graph_op:u64 = const() {"value":54}\n'
        b"  is_abs:bool = compare.eq(v5,abs_graph_op)\n"
        b"  branch is_abs abs_backward(v0,v1) abs_previous(v0,v1,v5,v7,is_square,is_round)\n"
        b"block abs_backward(sa:mutbuf,ya:u64)\n"
        b'  ra:u64 = call(sa,ya) {"function":"opt_in_abs_f32_backward"}\n'
        b"  ret(ra)\n"
        b"block abs_previous(absp:mutbuf,abyp:u64,abop:u64,abvp:bool,absqp:bool,abrp:bool)\n"
        b"  branch abrp round_backward(absp,abyp) square_select(absp,abyp,abop,abvp,absqp)\n")

    old = body(parent, "gradient_direct")
    changes["gradient_direct"] = replace(old,
        b"  direct_edge:bool = bool.or(v11,native_unary_edge)\n",
        b'  abs_graph_op:u64 = const() {"value":54}\n'
        b"  abs_edge:bool = compare.eq(v6,abs_graph_op)\n"
        b"  abs_native_edge:bool = bool.or(native_unary_edge,abs_edge)\n"
        b"  direct_edge:bool = bool.or(v11,abs_native_edge)\n")

    old = body(parent, "to_original_incoming_describe")
    changes["to_original_incoming_describe"] = replace(old,
        b"  owned_contribution:bool = bool.or(v352,native_unary_contribution)\n",
        b'  abs_graph_op:u64 = const() {"value":54}\n'
        b"  abs_contribution:bool = compare.eq(v311,abs_graph_op)\n"
        b"  abs_native_contribution:bool = bool.or(native_unary_contribution,abs_contribution)\n"
        b"  owned_contribution:bool = bool.or(v352,abs_native_contribution)\n")

    kernels = (HERE / "abs.hepta").read_bytes() + (HERE / "backward.hepta").read_bytes()
    names = set(x.decode() for x in re.findall(rb"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", kernels))
    if names != ADDED or any(b"fn " + name.encode() + b"(" in parent for name in ADDED):
        raise ValueError("unexpected abs native function inventory")
    candidate = parent
    for name, new in changes.items():
        candidate = replace(candidate, body(parent, name), new)
    candidate += kernels
    inverse = candidate[:-len(kernels)]
    for name, new in changes.items():
        inverse = replace(inverse, new, body(parent, name))
    if inverse != parent or set(changes) != CHANGED:
        raise ValueError("abs source inverse failed")
    return candidate


def verify(parent, candidate):
    if candidate != project(parent):
        raise ValueError("candidate differs from the exact abs derivative source")
    return {"schema": "heptatorch.abs-f32-autograd-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "native_executed": False,
            "parent_sha256": sha(parent), "source_sha256": sha(candidate),
            "graph_operation": GRAPH_OPERATION, "wire_operation": 26,
            "changed_functions": sorted(CHANGED), "added_functions": sorted(ADDED),
            "exact_inverse_verified": True, "dtype": "F32", "derivative_order": 1,
            "input_value_saved": True, "output_value_not_saved": True,
            "direct_owned_contribution": True,
            "unchanged_existing_numerical_kernels": all(body(parent, name) == body(candidate, name)
                for name in ("mulf", "addf", "opt_in_word_abs_f32", "opt_in_round_f32",
                             "opt_in_round_f64", "opt_in_square_f32_gradient_word")),
            "canonical_credit": False, "full_pytorch_rewrite_complete": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    a = parser.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    parent = a.parent_source.read_bytes()
    source = project(parent)
    a.output.mkdir(parents=True, exist_ok=False)
    path = a.output / "aggregate.hepta"
    path.write_bytes(source)
    (a.output / "projection.json").write_text(json.dumps(verify(parent, source), indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(path), "--name", "native-abs-f32-autograd",
               "--prefix", "absad", "--output", str(a.output / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
