#!/usr/bin/env python3
"""Attach F32 floor/ceil/trunc to the native zero-derivative graph edge."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PARENT = "f5ef75009dc6d83b5af5166315e6bebdf6badd9ab902eb9cfc3bc8ed55090a52"
OPERATIONS = {19: "trunc", 20: "floor", 21: "ceil"}
GRAPH_OPERATION = 52
CHANGED = {"opt_in_round_f32"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def body(raw, name):
    matches = list(re.finditer(rb"(?m)^fn " + name.encode() + rb"\(", raw))
    if len(matches) != 1:
        raise ValueError("ambiguous native function: " + name)
    start = matches[0].start()
    return raw[start:raw.index(b"\nend\n", start) + 5]


def once(raw, old, new):
    if raw.count(old) != 1:
        raise ValueError("native source anchor changed: " + old[:90].decode())
    return raw.replace(old, new, 1)


def project(parent):
    if sha(parent) != PARENT:
        raise ValueError("the exact common854 parent is required")
    old = body(parent, "opt_in_round_f32")
    changed = once(old,
        b"  branch grad_ok geometry(s,x,p,op) no_ad(s)\n",
        b'  first_zero_grad_op:u64 = const() {"value":19}\n'
        b'  last_zero_grad_op:u64 = const() {"value":21}\n'
        b"  at_least_trunc:bool = compare.ge(op,first_zero_grad_op)\n"
        b"  at_most_ceil:bool = compare.le(op,last_zero_grad_op)\n"
        b"  zero_derivative:bool = bool.and(at_least_trunc,at_most_ceil)\n"
        b"  grad_admitted:bool = bool.or(grad_ok,zero_derivative)\n"
        b"  branch grad_admitted geometry(s,x,p,op) no_ad(s)\n")
    changed = once(changed,
        b'  y:u64 = call(sa,rank,shape,zeroa) {"function":"tnew"}\n',
        b'  grad_offset:u64 = const() {"value":32}\n'
        b"  grad_address:u64 = int.add.wrap(pa,grad_offset)\n"
        b'  output_grad:u64 = call(sa,grad_address) {"function":"getw"}\n'
        b'  y:u64 = call(sa,rank,shape,output_grad) {"function":"tnew"}\n')
    changed = once(changed, b" done(yl)\n", b" done(sl,xl,yl)\n")
    changed = once(changed,
        b"block done(yd:u64)\n  ret(yd)\n",
        b"block done(sd:mutbuf,xd:u64,yd:u64)\n"
        b'  pd:u64 = call(sd,yd) {"function":"dptr"}\n'
        b'  gd_offset:u64 = const() {"value":32}\n'
        b"  gd_address:u64 = int.add.wrap(pd,gd_offset)\n"
        b'  gd:u64 = call(sd,gd_address) {"function":"getw"}\n'
        b'  zd:u64 = const() {"value":0}\n'
        b"  ordinary:bool = compare.eq(gd,zd)\n"
        b"  branch ordinary plain(yd) record_zero(sd,xd,yd,zd)\n"
        b"block plain(yp:u64)\n  ret(yp)\n"
        b"block record_zero(sr:mutbuf,xr:u64,yr:u64,zr:u64)\n"
        b'  zero_graph_op:u64 = const() {"value":52}\n'
        b'  recorded:u64 = call(sr,yr,zero_graph_op,xr,zr) {"function":"record"}\n'
        b"  ret(recorded)\n")
    result = once(parent, old, changed)
    if once(result, changed, old) != parent:
        raise ValueError("inverse failed to recover every common854 byte")
    return result


def verify(parent, candidate):
    if project(parent) != candidate:
        raise ValueError("candidate is not the exact native rounding derivative")
    untouched = ("opt_in_round_f32_word", "opt_in_round_f64", "opt_in_round_f64_word",
                 "opt_in_round_or_frac_f32_word", "opt_in_round_or_frac_f64_word",
                 "opt_in_round_rne", "partial_apply_node", "gradient_direct",
                 "to_original_incoming_describe", "opt_in_round_f32_backward")
    if not all(body(parent, name) == body(candidate, name) for name in untouched):
        raise ValueError("a numerical kernel or reverse-graph helper changed")
    return {
        "schema": "heptatorch.rounding-f32-gradients-source.v1",
        "status": "SOURCE_CHECKED_NATIVE_NOT_RUN", "native_executed": False,
        "parent_sha256": PARENT, "source_sha256": sha(candidate),
        "projector_sha256": sha(Path(__file__).read_bytes()),
        "changed_functions": sorted(CHANGED), "added_functions": [],
        "functions": 854, "operations": OPERATIONS, "graph_operation": GRAPH_OPERATION,
        "exact_inverse_verified": True, "shared_zero_derivative_kernel_unchanged": True,
        "all_word_kernels_unchanged": True, "input_value_not_saved": True,
        "incoming_gradient_not_read_or_multiplied": True,
        "canonical_credit": False, "full_pytorch_rewrite_complete": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parent-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--expected-build", type=Path)
    args = parser.parse_args()
    assert not sys.flags.optimize
    parent = args.parent_source.read_bytes()
    source = project(parent)
    report = verify(parent, source)
    args.output.mkdir(parents=True, exist_ok=False)
    aggregate = args.output / "aggregate.hepta"
    aggregate.write_bytes(source)
    (args.output / "projection.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    command = [sys.executable, "-I", "-S", "-B", str(HERE.parent / "partition.py"),
               "--runtime", str(aggregate), "--name", "rounding-f32-gradients854",
               "--prefix", "roundgrad", "--output", str(args.output / "source")]
    if args.expected_build:
        command += ["--expected-build", str(args.expected_build)]
    subprocess.run(command, check=True)
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
