#!/usr/bin/env python3
"""Reject complete corrupted SiLU layout sources; no native or Torch execution."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent-source", "fixed858-source", "output"):
        parser.add_argument("--"+name, type=Path, required=True)
    args = parser.parse_args()
    if not (sys.flags.isolated and sys.flags.no_site and not sys.flags.optimize):
        raise ValueError("isolated stdlib-only complete-source controls")
    path = HERE/"project.py"
    spec = importlib.util.spec_from_file_location("silu_layout_controls_projection", path)
    p = importlib.util.module_from_spec(spec)
    exec(compile(path.read_bytes(), str(path), "exec", dont_inherit=True, optimize=0), p.__dict__)
    watched = p.verify_inputs()
    parent = p.read(args.parent_source.resolve(strict=True), p.PARENT)
    fixed = p.read(args.fixed858_source.resolve(strict=True), p.FIXED858)
    candidate = p.apply_extension(parent)
    proof = p.verify_complete(fixed, candidate)
    rows = p.bodies(candidate)
    variants = [
        ("truncated", candidate[:-1]), ("extra-byte", candidate+b"\n"),
        ("changed-envelope", candidate.replace(b"heptatorch_runtime",b"heptatorch_runtime_changed",1)),
        ("old-source-without-fix", parent),
        ("wrong-layout-graph", candidate.replace(b'silu_layout_graph:u64 = const() {"value":69}',
                                                 b'silu_layout_graph:u64 = const() {"value":70}',1)),
        ("wrong-reserve-graph", candidate.replace(b'silu_preserve_graph:u64 = const() {"value":69}',
                                                  b'silu_preserve_graph:u64 = const() {"value":70}',1)),
        ("wrong-layout-predicate", candidate.replace(
            b'bool.or(elu_graph_match,silu_layout_match)', b'bool.and(elu_graph_match,silu_layout_match)',1)),
        ("wrong-reserve-predicate", candidate.replace(
            b'bool.or(silu_preserve_previous,silu_preserve_selected)',
            b'bool.and(silu_preserve_previous,silu_preserve_selected)',1)),
        ("missing-existing-private-helper", candidate.replace(rows[p.HELPER],b"",1)),
        ("changed-existing-private-helper", candidate.replace(
            rows[p.HELPER],rows[p.HELPER].replace(b'{"value":496}',b'{"value":497}',1),1)),
        ("changed-silu-forward", candidate.replace(
            rows["native_f32_silu_word"],rows["native_f32_silu_word"].replace(
                b'{"function":"divf"}',b'{"function":"mulf"}',1),1)),
        ("changed-silu-backward", candidate.replace(
            rows["native_f32_silu_backward_word"],rows["native_f32_silu_backward_word"].replace(
                b'call(incoming,sigmoid)',b'call(sigmoid,incoming)',1),1)),
        ("changed-old-wire", candidate.replace(b'{"value":65548}',b'{"value":65549}',1)),
        ("missing-old-wrapper", candidate.replace(rows["silu_previous_unary"],b"",1)),
    ]
    for name,before,after in p.SITES:
        variants.append(("removed-"+name,candidate.replace(after,before,1)))
    rejected = []
    for name, damaged in variants:
        p.need(damaged != candidate, "every control changes complete source: "+name)
        try:
            p.recover_parent(damaged)
        except (ValueError,KeyError):
            rejected.append(dict(control=name,candidate_sha256=p.sha(damaged),rejected=True))
        else:
            raise AssertionError("corrupt complete source accepted: "+name)
    p.need(len(rejected) == 16, "all16 independent damaged complete candidates")
    p.need(all(p.read(path) == raw for path,raw in watched.items()), "all complete source inputs unchanged")
    result = dict(schema="heptatorch.silu-layout-f32.source-controls.v1",
        status="PASS_SOURCE_CONTROLS_ONLY",source_proof=proof,rejected=rejected,
        corrupted_candidates_rejected=len(rejected),complete_failing1015_inverse=True,
        all_inputs_unchanged=True,native_runtime_executed=False,Torch_executed=False,
        original_failed_matrix_reclassified=False,numerical_qualification_transferred=False)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result,stream,sort_keys=True,indent=2);stream.write("\n")
    print(json.dumps(dict(status=result["status"],functions=p.FUNCTIONS,rejected=len(rejected))),flush=True)


if __name__ == "__main__":
    main()
