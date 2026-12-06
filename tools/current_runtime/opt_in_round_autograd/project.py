#!/usr/bin/env python3
"""Add an owned F32 round reverse edge to the exact nearest-even parent."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "9385ff8bc9b62d11a5ffee6c27dd1f90b024cac53142fc5204a51384231096e6"
GRAPH_OPERATION = 52
CHANGED = {"opt_in_round_rne", "partial_apply_node", "gradient_direct",
           "to_original_incoming_describe"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def body(raw, name):
    matches = list(re.finditer(rb"(?m)^fn " + name.encode() + rb"\(", raw))
    if len(matches) != 1:
        raise ValueError("ambiguous native function: " + name)
    start = matches[0].start()
    end = raw.index(b"\nend\n", start) + 5
    return raw[start:end]


def replace_once(raw, before, after):
    if raw.count(before) != 1:
        raise ValueError("native transition anchor differs: " + before[:90].decode())
    return raw.replace(before, after, 1)


def project(parent):
    if sha(parent) != PARENT:
        raise ValueError("the exact 851-function round parent is required")
    replacements = {}
    target = body(parent, "opt_in_round_rne")
    target = replace_once(target,
        b"  branch grad_ok geometry(sd,xd,p,dd) no_ad(sd)\n",
        b"  f32_grad:bool = compare.eq(dd,zerod)\n"
        b"  admitted_grad:bool = bool.or(grad_ok,f32_grad)\n"
        b"  branch admitted_grad geometry(sd,xd,p,dd) no_ad(sd)\n")
    target = replace_once(target,
        b'  leaf:u64 = const() {"value":1}\n'
        b'  y:u64 = call(sa,ranka,shape,zeroa,leaf,da) {"function":"typed_descriptor"}\n',
        b'  onea:u64 = const() {"value":1}\n'
        b'  grad_offset:u64 = const() {"value":32}\n'
        b'  grad_address:u64 = int.add.wrap(pa,grad_offset)\n'
        b'  output_grad:u64 = call(sa,grad_address) {"function":"getw"}\n'
        b'  y:u64 = call(sa,ranka,shape,output_grad,onea,da) {"function":"typed_descriptor"}\n')
    target = replace_once(target, b"done(yl)\n", b"done(sl,xl,yl)\n")
    target = replace_once(target, b"block done(yd:u64)\n  ret(yd)\n",
        b"block done(sd2:mutbuf,xd2:u64,yd2:u64)\n"
        b'  pd2:u64 = call(sd2,yd2) {"function":"dptr"}\n'
        b'  gd2_offset:u64 = const() {"value":32}\n'
        b"  gd2_address:u64 = int.add.wrap(pd2,gd2_offset)\n"
        b'  gd2:u64 = call(sd2,gd2_address) {"function":"getw"}\n'
        b'  zd2:u64 = const() {"value":0}\n'
        b"  no_grad2:bool = compare.eq(gd2,zd2)\n"
        b"  branch no_grad2 plain(yd2) record_round(sd2,xd2,yd2,zd2)\n"
        b"block plain(yp:u64)\n  ret(yp)\n"
        b"block record_round(sr:mutbuf,xr:u64,yr:u64,zr:u64)\n"
        b'  round_graph_op:u64 = const() {"value":52}\n'
        b'  recorded:u64 = call(sr,yr,round_graph_op,xr,zr) {"function":"record"}\n'
        b"  ret(recorded)\n")
    replacements["opt_in_round_rne"] = target

    target = body(parent, "partial_apply_node")
    target = replace_once(target,
        b"  branch is_square square_backward(v0,v1) previous(v0,v1,v5,v7)\n",
        b'  round_graph_op:u64 = const() {"value":52}\n'
        b"  is_round:bool = compare.eq(v5,round_graph_op)\n"
        b"  branch is_round round_backward(v0,v1) square_select(v0,v1,v5,v7,is_square)\n"
        b"block round_backward(sr:mutbuf,yr:u64)\n"
        b'  rr:u64 = call(sr,yr) {"function":"opt_in_round_f32_backward"}\n'
        b"  ret(rr)\n"
        b"block square_select(sp2:mutbuf,yp2:u64,op2:u64,view2:bool,square2:bool)\n"
        b"  branch square2 square_backward(sp2,yp2) previous(sp2,yp2,op2,view2)\n")
    replacements["partial_apply_node"] = target

    target = body(parent, "gradient_direct")
    target = replace_once(target, b"  direct_edge:bool = bool.or(v11,square_edge)\n",
        b'  round_graph_op:u64 = const() {"value":52}\n'
        b"  round_edge:bool = compare.eq(v6,round_graph_op)\n"
        b"  native_unary_edge:bool = bool.or(square_edge,round_edge)\n"
        b"  direct_edge:bool = bool.or(v11,native_unary_edge)\n")
    replacements["gradient_direct"] = target

    target = body(parent, "to_original_incoming_describe")
    target = replace_once(target, b"  owned_contribution:bool = bool.or(v352,square_contribution)\n",
        b'  round_graph_op:u64 = const() {"value":52}\n'
        b"  round_contribution:bool = compare.eq(v311,round_graph_op)\n"
        b"  native_unary_contribution:bool = bool.or(square_contribution,round_contribution)\n"
        b"  owned_contribution:bool = bool.or(v352,native_unary_contribution)\n")
    replacements["to_original_incoming_describe"] = target
    kernel = (HERE / "backward.hepta").read_bytes()
    if b"fn opt_in_round_f32_backward(" in parent:
        raise ValueError("round reverse edge already present")
    result = parent
    for name, replacement in replacements.items():
        result = replace_once(result, body(parent, name), replacement)
    result += kernel
    inverse = result[:-len(kernel)]
    for name, replacement in replacements.items():
        inverse = replace_once(inverse, replacement, body(parent, name))
    if inverse != parent:
        raise ValueError("undeclared bytes changed in native reverse-edge projection")
    return result


def verify(parent, candidate):
    if project(parent) != candidate:
        raise ValueError("candidate is not this exact native round derivative")
    return {"schema": "heptatorch.round-f32-autograd-source.v1",
            "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "native_executed": False,
            "parent_sha256": sha(parent), "source_sha256": sha(candidate),
            "projector_sha256": sha(Path(__file__).read_bytes()),
            "backward_sha256": sha((HERE / "backward.hepta").read_bytes()),
            "graph_operation": GRAPH_OPERATION, "changed_functions": sorted(CHANGED),
            "exact_inverse_verified": True, "dtype": "F32", "derivative_order": 1,
            "input_value_not_saved": True, "seed_value_not_multiplied": True,
            "round_word_helpers_unchanged": all(body(parent, name) == body(candidate, name)
                for name in ("opt_in_round_rne_word", "opt_in_round_rne_binary")),
            "full_pytorch_rewrite_complete": False, "canonical_credit": False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parent-source", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--expected-build", type=Path)
    a = p.parse_args()
    assert not sys.flags.optimize
    parent = a.parent_source.read_bytes()
    candidate = project(parent)
    a.output.mkdir(parents=True, exist_ok=False)
    aggregate = a.output / "aggregate.hepta"
    aggregate.write_bytes(candidate)
    (a.output / "projection.json").write_text(json.dumps(verify(parent, candidate), indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "round-f32-autograd",
               "--prefix", "roundad", "--output", str(a.output / "source")]
    if a.expected_build:
        command += ["--expected-build", str(a.expected_build)]
    subprocess.run(command, check=True)


if __name__ == "__main__":
    main()
