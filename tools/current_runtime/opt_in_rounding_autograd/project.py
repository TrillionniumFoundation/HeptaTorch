#!/usr/bin/env python3
"""Add F32 trunc/floor/ceil zero reverse edges to a pinned round-AD parent."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
GRAPH_OPERATION = 53
CHANGED = {"opt_in_round_f32", "partial_apply_node", "gradient_direct",
           "to_original_incoming_describe"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def body(raw, name):
    matches = list(re.finditer(rb"(?m)^fn " + name.encode() + rb"\(", raw))
    if len(matches) != 1:
        raise ValueError("ambiguous native function: " + name)
    start = matches[0].start()
    return raw[start:raw.index(b"\nend\n", start) + 5]


def replace_once(raw, before, after):
    if raw.count(before) != 1:
        raise ValueError("native transition anchor differs: " + before[:90].decode())
    return raw.replace(before, after, 1)


def contract():
    pins = json.loads((HERE / "source-contract.json").read_bytes())
    if pins["schema"] != "heptatorch.rounding-autograd-source.v1":
        raise ValueError("unexpected rounding AD contract")
    if set(pins["parent_function_sha256"]) != CHANGED or pins["graph_operation"] != 53:
        raise ValueError("unexpected rounding AD function or operation inventory")
    return pins


def project(parent):
    """Function-pinned projection; unrelated independently added operators survive."""
    pins = contract()
    for name, digest in pins["parent_function_sha256"].items():
        if sha(body(parent, name)) != digest:
            raise ValueError("unexpected rounding AD predecessor function: " + name)
    if sha(body(parent, "opt_in_round_f32_backward")) != pins["parent_round_backward_sha256"]:
        raise ValueError("parent round zero contribution changed")
    if b"fn opt_in_rounding_f32_backward(" in parent:
        raise ValueError("rounding zero reverse edge already present")
    replacements = {}
    target = body(parent, "opt_in_round_f32")
    target = replace_once(target, b"  branch grad_ok geometry(s,x,p,op) no_ad(s)\n",
        b'  trunc_code:u64 = const() {"value":19}\n'
        b'  ceil_code:u64 = const() {"value":21}\n'
        b"  rounding_lower:bool = compare.ge(op,trunc_code)\n"
        b"  rounding_upper:bool = compare.le(op,ceil_code)\n"
        b"  rounding_grad:bool = bool.and(rounding_lower,rounding_upper)\n"
        b"  admitted_grad:bool = bool.or(grad_ok,rounding_grad)\n"
        b"  branch admitted_grad geometry(s,x,p,op) no_ad(s)\n")
    target = replace_once(target,
        b'  y:u64 = call(sa,rank,shape,zeroa) {"function":"tnew"}\n',
        b'  grad_offset:u64 = const() {"value":32}\n'
        b"  grad_address:u64 = int.add.wrap(pa,grad_offset)\n"
        b'  output_grad:u64 = call(sa,grad_address) {"function":"getw"}\n'
        b'  y:u64 = call(sa,rank,shape,output_grad) {"function":"tnew"}\n')
    target = replace_once(target, b"done(yl)\n", b"done(sl,xl,yl)\n")
    target = replace_once(target, b"block done(yd:u64)\n  ret(yd)\n",
        b"block done(sd:mutbuf,xd:u64,yd:u64)\n"
        b'  pd:u64 = call(sd,yd) {"function":"dptr"}\n'
        b'  grad_offset_d:u64 = const() {"value":32}\n'
        b"  grad_address_d:u64 = int.add.wrap(pd,grad_offset_d)\n"
        b'  grad_d:u64 = call(sd,grad_address_d) {"function":"getw"}\n'
        b'  zero_d:u64 = const() {"value":0}\n'
        b"  plain_d:bool = compare.eq(grad_d,zero_d)\n"
        b"  branch plain_d plain(yd) record_rounding(sd,xd,yd,zero_d)\n"
        b"block plain(yp:u64)\n  ret(yp)\n"
        b"block record_rounding(sr:mutbuf,xr:u64,yr:u64,zr:u64)\n"
        b'  rounding_graph_op:u64 = const() {"value":53}\n'
        b'  recorded:u64 = call(sr,yr,rounding_graph_op,xr,zr) {"function":"record"}\n'
        b"  ret(recorded)\n")
    replacements["opt_in_round_f32"] = target

    target = body(parent, "partial_apply_node")
    target = replace_once(target,
        b"  branch is_round round_backward(v0,v1) square_select(v0,v1,v5,v7,is_square)\n",
        b'  rounding_graph_op:u64 = const() {"value":53}\n'
        b"  is_rounding:bool = compare.eq(v5,rounding_graph_op)\n"
        b"  branch is_rounding rounding_backward(v0,v1) rounding_select(v0,v1,v5,v7,is_square,is_round)\n"
        b"block rounding_backward(szb:mutbuf,yzb:u64)\n"
        b'  rzb:u64 = call(szb,yzb) {"function":"opt_in_rounding_f32_backward"}\n'
        b"  ret(rzb)\n"
        b"block rounding_select(szs:mutbuf,yzs:u64,ozs:u64,vzs:bool,qzs:bool,rzs:bool)\n"
        b"  branch rzs round_backward(szs,yzs) square_select(szs,yzs,ozs,vzs,qzs)\n")
    replacements["partial_apply_node"] = target

    target = body(parent, "gradient_direct")
    target = replace_once(target, b"  branch direct_edge b1(v0) b2(v0,v1,v2)\n",
        b'  rounding_graph_op:u64 = const() {"value":53}\n'
        b"  rounding_edge:bool = compare.eq(v6,rounding_graph_op)\n"
        b"  admitted_direct:bool = bool.or(direct_edge,rounding_edge)\n"
        b"  branch admitted_direct b1(v0) b2(v0,v1,v2)\n")
    replacements["gradient_direct"] = target

    target = body(parent, "to_original_incoming_describe")
    target = replace_once(target, b"  branch owned_contribution b30(v306) b31(v306)\n",
        b'  rounding_graph_op:u64 = const() {"value":53}\n'
        b"  rounding_contribution:bool = compare.eq(v311,rounding_graph_op)\n"
        b"  admitted_owned:bool = bool.or(owned_contribution,rounding_contribution)\n"
        b"  branch admitted_owned b30(v306) b31(v306)\n")
    replacements["to_original_incoming_describe"] = target

    kernel = (HERE / "backward.hepta").read_bytes()
    expected_kernel = body(parent, "opt_in_round_f32_backward").replace(
        b"opt_in_round_f32_backward", b"opt_in_rounding_f32_backward")
    if kernel != expected_kernel:
        raise ValueError("rounding derivative differs from the pinned native zero contribution")
    result = parent
    for name, replacement in replacements.items():
        result = replace_once(result, body(parent, name), replacement)
    result += kernel
    inverse = result[:-len(kernel)]
    for name, replacement in replacements.items():
        inverse = replace_once(inverse, replacement, body(parent, name))
    if inverse != parent:
        raise ValueError("undeclared bytes changed in rounding zero-edge projection")
    return result


def verify(parent, candidate):
    if project(parent) != candidate:
        raise ValueError("candidate is not this exact rounding derivative projection")
    return {"schema": "heptatorch.rounding-f32-autograd-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "native_executed": False,
            "parent_sha256": sha(parent), "source_sha256": sha(candidate),
            "projector_sha256": sha(Path(__file__).read_bytes()),
            "contract_sha256": sha((HERE / "source-contract.json").read_bytes()),
            "backward_sha256": sha((HERE / "backward.hepta").read_bytes()),
            "graph_operation": GRAPH_OPERATION, "changed_functions": sorted(CHANGED),
            "exact_inverse_verified": True, "dtype": "F32", "derivative_order": 1,
            "operations": contract()["operations"], "input_value_not_saved": True,
            "seed_value_not_multiplied": True, "full_pytorch_rewrite_complete": False,
            "canonical_credit": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expected-build", type=Path)
    a = p.parse_args()
    if sys.flags.optimize:
        raise ValueError("assertions must remain enabled")
    parent = a.parent_source.read_bytes()
    candidate = project(parent)
    a.output.mkdir(parents=True, exist_ok=False)
    aggregate = a.output / "aggregate.hepta"
    aggregate.write_bytes(candidate)
    (a.output / "projection.json").write_text(json.dumps(verify(parent, candidate), indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "rounding-f32-autograd",
               "--prefix", "roundingad", "--output", str(a.output / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
