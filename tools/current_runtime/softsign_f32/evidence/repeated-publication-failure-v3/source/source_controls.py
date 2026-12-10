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
    spec = importlib.util.spec_from_file_location("softsign_source_controls", path)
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
        ("wrong-wire", candidate.replace(b'{"value":65551}', b'{"value":65552}', 1)),
        ("wrong-graph", candidate.replace(b'  softsign_graph:u64 = const() {"value":72}',
                                         b'  softsign_graph:u64 = const() {"value":73}', 1)),
        ("wrong-forward-operation", candidate.replace(b'call(input,denominator) {"function":"divf"}',
                                                     b'call(input,denominator) {"function":"mulf"}', 1)),
        ("wrong-backward-operation", candidate.replace(b'call(denominator_gradient,sign) {"function":"mulf"}',
                                                      b'call(denominator_gradient,sign) {"function":"addf"}', 1)),
        ("wrong-nan-sign-rule", candidate.replace(b'not_nan:bool = compare.le(absolute,infinity)',
                                                b'not_nan:bool = compare.gt(absolute,infinity)', 1)),
    ]
    variants.extend([
        ("missing-second-parent-edge", candidate.replace(
            b'call(sr,yr2,graph_operation,xr,xr) {"function":"record"}',
            b'call(sr,yr2,graph_operation,xr,zr) {"function":"record"}', 1)),
        ("second-contribution-to-wrong-edge", candidate.replace(
            b'call(se,xe,ie,absolute_contribution) {"function":"incoming_gadd_second"}',
            b'call(se,xe,ie,absolute_contribution) {"function":"incoming_gadd_first"}', 1)),
        ("wrong-denominator-empty-layout", candidate.replace(
            b'propagate_empty:u64 = select(reversed,scalar_zero,scalar_one)',
            b'propagate_empty:u64 = select(reversed,scalar_one,scalar_zero)', 1)),
        ("wrong-binary-layout-input-order", candidate.replace(
            b'branch denominator_failed failure() b0(ss,ys,xs,ys)',
            b'branch denominator_failed failure() b0(ss,ys,ys,xs)', 1)),
    ])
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
    p.need(len(results) == 24 and all(row["rejected_by_production_readers"] == 2 for row in results),
           "all24 corruptions and48 actual production refusals")
    p.need(all(p.read(path) == raw for path, raw in watched.items()), "all source inputs unchanged")
    report = dict(schema="heptatorch.softsign-f32.source-controls.v1", status="PASS_SOURCE_CONTROLS_ONLY",
        functions=p.FUNCTIONS, source_proof=proof, corrupted_candidates=24, production_refusals=48,
        controls=results, all_inputs_unchanged=True, native_runtime_executed=False,
        numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, sort_keys=True)
        stream.write("\n")
    print(json.dumps(dict(status=report["status"], functions=p.FUNCTIONS, controls=len(results))), flush=True)

if __name__ == "__main__":
    main()
