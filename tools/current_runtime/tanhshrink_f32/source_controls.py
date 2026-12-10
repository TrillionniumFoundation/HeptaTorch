#!/usr/bin/env python3
"""Reject altered native math, graph hooks and incomplete full source inverses."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "fixed858-source", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize):
        raise ValueError("isolated unoptimized source controls")
    path = HERE / "project.py"
    spec = importlib.util.spec_from_file_location("tanhshrink_source_controls", path)
    p = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), p.__dict__)
    watched = p.verify_inputs()
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    fixed = p.read(args.fixed858_source.resolve(strict=True), p.FIXED858)
    candidate = p.apply_extension(parent)
    proof = p.verify_complete(fixed, candidate)
    p.need(p.recover_parent(candidate) == parent, "complete1027 byte inverse")
    rows = p.bodies(candidate)
    variants = [
        ("truncated-source", candidate[:-1]),
        ("extra-source-byte", candidate + b"\n"),
        ("changed-envelope", candidate.replace(b"heptatorch_runtime", b"invalid_runtime", 1)),
        ("wrong-wire", candidate.replace(b'{"value":65552}', b'{"value":65553}', 1)),
        ("wrong-graph", candidate.replace(b'  tanhshrink_graph:u64 = const() {"value":73}',
                                         b'  tanhshrink_graph:u64 = const() {"value":74}', 1)),
        ("wrong-forward-operation", candidate.replace(b'call(word,tanh_value) {"function":"subf"}',
                                                     b'call(word,tanh_value) {"function":"addf"}', 1)),
        ("wrong-backward-operation", candidate.replace(b'call(negative,derivative) {"function":"mulf"}',
                                                      b'call(negative,derivative) {"function":"addf"}', 1)),
        ("omit-second-parent-edge", candidate.replace(b'call(sr,yr,graph_operation,xr,xr) {"function":"record"}',
                                                      b'call(sr,yr,graph_operation,xr,zr) {"function":"record"}', 1)),
        ("merge-two-contributions-into-first-edge", candidate.replace(
            b'call(se,xe,ie,through_tanh) {"function":"incoming_gadd_second"}',
            b'call(se,xe,ie,through_tanh) {"function":"incoming_gadd_first"}', 1)),
        ("wrong-gradient-target-node", candidate.replace(
            b'jump loop(s,input,gradient,count,saved,zero)',
            b'jump loop(s,y,gradient,count,saved,zero)', 1)),
        ("save-input-instead-of-tanh", candidate.replace(b'call(ss,ts) {"function":"save_public"}',
                                                        b'call(ss,xs) {"function":"save_public"}', 1)),
        ("bind-hidden-saved-to-wrong-slot", candidate.replace(
            b'  saved_offset:u64 = const() {"value":280}',
            b'  saved_offset:u64 = const() {"value":288}', 1)),
        ("wrong-binary-output-layout", candidate.replace(b'call(so,yo,xo,to) {"function":"pointwise_layout"}',
                                                        b'call(so,yo,xo,xo) {"function":"pointwise_layout"}', 1)),
        ("wrong-merge-operation-selector", candidate.replace(
            b'  tanh_operation:u64 = const() {"value":73}',
            b'  tanh_operation:u64 = const() {"value":74}', 1)),
        ("mismatched-native-entry-parameter", candidate.replace(
            b'fn incoming_merge_edge(gs:mutbuf,gparent:u64,gtarget:u64,gedge:u64,gwords:u64)',
            b'fn incoming_merge_edge(wrong:mutbuf,gparent:u64,gtarget:u64,gedge:u64,gwords:u64)', 1)),
        ("wrong-merge-edge-selector", candidate.replace(
            b'  second_edge:u64 = const() {"value":1}',
            b'  second_edge:u64 = const() {"value":0}', 1)),
        ("omit-physical-merge-construction", candidate.replace(
            b'  tanh_constructed:u64 = call(tcs,tct) {"function":"incoming_construct"}',
            b'  tanh_constructed:u64 = const() {"value":1}', 1)),
        ("swap-merge-operand-precedence", candidate.replace(
            b'call(gens,genp,genold,gennew) {"function":"native_gradient_mul_axis_order"}',
            b'call(gens,genp,gennew,genold) {"function":"native_gradient_mul_axis_order"}', 1)),
    ]
    for name in sorted(p.ADDED):
        variants.append(("missing-" + name, candidate.replace(rows[name], b"", 1)))
    for name, before, operation, ending in p.HOOKS:
        variants.append(("removed-" + name, candidate.replace(p.addition(operation, ending), before, 1)))
    for name, before, after in p.EXTRA_HOOKS:
        variants.append(("removed-layout-" + name, candidate.replace(after, before, 1)))
    results = []
    for name, damaged in variants:
        p.need(damaged != candidate, "actual source corruption: " + name)
        rejected = 0
        for reader in (lambda: p.recover_parent(damaged), lambda: p.verify_parent(parent, damaged)):
            try:
                reader()
            except (ValueError, KeyError):
                rejected += 1
            else:
                raise AssertionError("corrupted source admitted: " + name)
        results.append(dict(name=name, rejected_by_production_readers=rejected, sha256=p.sha(damaged)))
    p.need(len(results) == 32 and all(row["rejected_by_production_readers"] == 2 for row in results),
           "all32 corruptions and64 actual production refusals")
    p.need(all(p.read(path) == raw for path, raw in watched.items()), "all source inputs unchanged")
    report = dict(schema="heptatorch.tanhshrink-f32.source-controls.v1", status="PASS_SOURCE_CONTROLS_ONLY",
        functions=p.FUNCTIONS, source_proof=proof, corrupted_candidates=32, production_refusals=64,
        controls=results, all_inputs_unchanged=True, native_runtime_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(dict(status=report["status"], functions=p.FUNCTIONS, controls=len(results))), flush=True)

if __name__ == "__main__":
    main()
